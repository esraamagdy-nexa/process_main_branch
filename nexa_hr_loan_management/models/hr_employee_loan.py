from odoo import models, fields, api, _
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError, ValidationError
from odoo import tools


class HrEmployeeLoan(models.Model):
    _name = 'hr.employee.loan'
    _description = 'Employee Loan'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(default='', readonly=True, copy=False)
    transaction_date = fields.Datetime(string='Transaction Date', default=fields.Datetime.now, readonly=True,
                                       copy=False)
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True,
                                  domain="[('active', '=', True), ('contract_ids.state', '=', 'open')]",
                                  default=lambda self: self.env['hr.employee'].search([
                                      ('user_id', '=', self.env.uid),
                                      ('contract_ids.state', '=', 'open')
                                  ], limit=1))
    department_id = fields.Many2one(comodel_name='hr.department', string='Department',
                                    related='employee_id.department_id',
                                    store=True, readonly=True, copy=False)
    job_id = fields.Many2one(comodel_name='hr.job', string='Job Position', related='employee_id.job_id', store=True,
                             readonly=True, copy=False)
    loan_amount = fields.Float(string='Loan Amount', required=True)
    reason = fields.Text(string='Reason')

    loan_type_id = fields.Many2one(comodel_name='hr.loan.type', string='Loan Type', required=True)
    # deduction_type = fields.Selection(selection=[('amount', 'Amount'), ('percentage', 'Percentage')],
    #                                   string='Deduction Type', default='amount', required=True)
    deduction_type = fields.Selection(selection=[('amount', 'Amount')],
                                      string='Deduction Type', default='amount', required=True)
    # deduction_amount = fields.Float(string='Deduction Amount/Percentage')
    deduction_amount = fields.Float(string='Deduction Amount')
    installment_count = fields.Integer(string='Number of Installments', compute='_compute_installment_count',
                                       store=True)
    journal_id = fields.Many2one(comodel_name='account.journal', string='Journal', copy=False)
    status = fields.Selection(selection=[
        ('draft', 'Draft'),
        ('submit', 'Submit'),
        ('first_approve', 'First Approve'),
        ('second_approve', 'Second Approve'),
        ('approved', 'Approved'),
        ('cancel', 'Canceled')
    ], string='Status', default='draft', copy=False)

    deduction_start_date = fields.Date(string='Deduction Start Date', required=True)
    installment_ids = fields.One2many(comodel_name='hr.loan.installment', inverse_name='loan_id', string='Installments',
                                      copy=False)
    company_id = fields.Many2one(comodel_name='res.company', string='Company', required=True,
                                 default=lambda self: self.env.company, readonly=True)
    payment_move_id = fields.Many2one(comodel_name='account.move', string='Payment Journal Entry', readonly=True,
                                      copy=False)
    move_id = fields.Many2one(comodel_name='account.move', string='Journal Entry', readonly=True, copy=False)
    move_count = fields.Integer(string='Journal Entry Count', compute='_compute_move_count', store=False)
    payment_registered = fields.Boolean(string='Payment Registered', default=False, readonly=True, copy=False)
    total_unpaid_amount = fields.Float(string='Total Unpaid Amount', compute='_compute_total_unpaid_amount',
                                       store=False, copy=False)
    unpaid_amount = fields.Float(string='Unpaid Amount', compute='_compute_unpaid_amount', store=False, copy=False)
    project_id = fields.Many2one(comodel_name='project.project', string='Project', tracking=True)
    analytic_distribution = fields.Json(string='Analytic Distribution')
    analytic_precision = fields.Integer(store=False, default=lambda self: self.env['decimal.precision'].precision_get(
        "Percentage Analytic"))
    postpone_count = fields.Integer(string='Postponement Count', default=0, readonly=True, copy=False)
    cancel_reason = fields.Text(string='Cancellation Reason', readonly=True, copy=False, tracking=True)
    canceled_by = fields.Many2one(comodel_name='res.users', string='Canceled By', readonly=True, copy=False,
                                  tracking=True)
    canceled_date = fields.Datetime(string='Cancellation Date', readonly=True, copy=False, tracking=True)
    payment_journal_id = fields.Many2one(comodel_name='account.journal', string='Payment Journal',
                                         domain="[('type', 'in', ['bank', 'cash'])]", )

    @api.constrains('deduction_amount', 'deduction_type')
    def _check_deduction_amount(self):
        for rec in self:
            if rec.deduction_amount <= 0:
                raise ValidationError(_("Deduction Amount/Percentage must be greater than 0."))
            # if rec.deduction_type == 'percentage' and rec.deduction_amount > 100:
            #     raise ValidationError(_("Deduction percentage cannot be greater than 100."))

    @api.constrains('loan_amount', 'loan_type_id', 'employee_id')
    def _check_loan_amount_limit(self):
        for rec in self:
            if not rec.loan_amount or not rec.loan_type_id or not rec.employee_id:
                continue

            # Get employee salary from active contract
            contract = self.env['hr.contract'].search([
                ('employee_id', '=', rec.employee_id.id),
                ('state', '=', 'open')], limit=1)

            if not contract:
                raise ValidationError(_("Employee '%s' does not have an active contract.") % rec.employee_id.name)

            salary = contract.wage
            max_allowed = salary * rec.loan_type_id.salary_percentage_limit

            if rec.loan_amount > max_allowed:
                raise ValidationError(_(
                    "Loan amount (%.2f) exceeds the maximum allowed limit of %.0f%% of salary.\n"
                    "Salary Amount: %.2f\n"
                    "Maximum Allowed Amount: %.2f"
                ) % (rec.loan_amount, rec.loan_type_id.salary_percentage_limit * 100, salary, max_allowed))

    @api.constrains('installment_ids', 'employee_id')
    def _check_contract_end_date(self):
        for loan in self:
            if not loan.employee_id or not loan.installment_ids:
                continue

            contract = self.env['hr.contract'].search([
                ('employee_id', '=', loan.employee_id.id),
                ('state', '=', 'open')
            ], limit=1)

            if contract and contract.date_end:
                last_installment = max(loan.installment_ids.mapped('due_date'))
                if last_installment > contract.date_end:
                    raise ValidationError(_(
                        "Last installment (%s) is after contract end date (%s)."
                    ) % (last_installment, contract.date_end))

    # Generate sequence number for new loan records
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hr.loan')
        return super().create(vals_list)

    # Set analytic distribution from project when project is selected
    @api.onchange('project_id')
    def _onchange_project_id_analytic_distribution(self):
        if self.project_id and self.project_id.account_id:
            self.analytic_distribution = {self.project_id.account_id.id: 100}
        else:
            self.analytic_distribution = False

    # Journal entry count
    @api.depends('move_id', 'payment_move_id')
    def _compute_move_count(self):
        for record in self:
            count = 0
            if record.move_id and record.move_id.id:
                count += 1
            if record.payment_move_id and record.payment_move_id.id:
                count += 1
            record.move_count = count

    # Calculate number of installments based on loan amount and deduction amount
    # @api.depends('loan_amount', 'deduction_type', 'deduction_amount')
    # def _compute_installment_count(self):
    #     for record in self:
    #         if record.loan_amount and record.deduction_amount and record.deduction_type:
    #             if record.deduction_type == 'amount':
    #                 # total loan amount / installment amount
    #                 record.installment_count = int(
    #                     record.loan_amount / record.deduction_amount) if record.deduction_amount else 0
    #             elif record.deduction_type == 'percentage':
    #                 # total loan amount * Percentage
    #                 monthly_deduction = record.loan_amount * (record.deduction_amount / 100)
    #                 record.installment_count = -int(
    #                     -record.loan_amount // monthly_deduction) if monthly_deduction else 0
    #         else:
    #             record.installment_count = 0

    @api.depends('loan_amount', 'deduction_amount')
    def _compute_installment_count(self):
        for record in self:
            if record.loan_amount and record.deduction_amount:
                record.installment_count = int(
                    record.loan_amount / record.deduction_amount) if record.deduction_amount else 0
            else:
                record.installment_count = 0

    @api.depends('employee_id')
    def _compute_total_unpaid_amount(self):
        for rec in self:
            if rec.employee_id:
                unpaid_installments = self.env['hr.loan.installment'].search([
                    ('loan_id.employee_id', '=', rec.employee_id.id),
                    ('loan_id.status', '=', 'approved'),
                    ('cleared', '=', False)])
                rec.total_unpaid_amount = sum(unpaid_installments.mapped('amount'))
            else:
                rec.total_unpaid_amount = 0.0

    @api.depends('installment_ids.cleared', 'installment_ids.amount')
    def _compute_unpaid_amount(self):
        for rec in self:
            if rec.installment_ids:
                unpaid_installments = rec.installment_ids.filtered(lambda x: not x.cleared)
                rec.unpaid_amount = sum(unpaid_installments.mapped('amount'))
            else:
                rec.unpaid_amount = 0.0

    # @api.onchange('deduction_type')
    # def _onchange_deduction_type(self):
    #     self.deduction_amount = 0
    #     self.installment_ids = [(5, 0, 0)]

    # Auto generate installment schedule when deduction change
    # @api.onchange('deduction_amount', 'deduction_start_date')
    # def _create_installments(self):
    #     if self.deduction_type and self.deduction_amount and self.deduction_start_date and self.loan_amount:
    #         # Clear existing
    #         self.installment_ids = [(5, 0, 0)]
    #         installments = []
    #         current_date = self.deduction_start_date
    #         remaining_amount = self.loan_amount
    #
    #         if self.deduction_type == 'amount':
    #             monthly_deduction = self.deduction_amount
    #         # percentage
    #         else:
    #             monthly_deduction = self.loan_amount * (self.deduction_amount / 100)
    #
    #         installment_number = 1
    #         while remaining_amount > 0:
    #             amount = min(monthly_deduction, remaining_amount)
    #             installments.append((0, 0, {
    #                 'installment_number': installment_number,
    #                 'due_date': current_date,
    #                 'amount': amount,
    #                 'cleared': False}))
    #             remaining_amount -= amount
    #             current_date = current_date + relativedelta(months=1)
    #             installment_number += 1
    #
    #         self.installment_ids = installments
    #     else:
    #         self.installment_ids = [(5, 0, 0)]

    @api.onchange('deduction_amount', 'deduction_start_date')
    def _create_installments(self):
        if self.deduction_amount and self.deduction_start_date and self.loan_amount:
            self.installment_ids = [(5, 0, 0)]
            installments = []
            current_date = self.deduction_start_date
            remaining_amount = self.loan_amount
            monthly_deduction = self.deduction_amount

            installment_number = 1
            while remaining_amount > 0:
                amount = min(monthly_deduction, remaining_amount)
                installments.append((0, 0, {
                    'installment_number': installment_number,
                    'due_date': current_date,
                    'amount': amount,
                    'cleared': False}))
                remaining_amount -= amount
                current_date = current_date + relativedelta(months=1)
                installment_number += 1

            self.installment_ids = installments
        else:
            self.installment_ids = [(5, 0, 0)]

    # Send complete notification: system message, email, and optional activity
    def _send_loan_notification(self, subject, body_html, schedule_activity=False, activity_summary=None,
                                target_user=None, send_email=False, send_system_notification=False):
        self.ensure_one()

        # Determine target user
        recipient_user = target_user or self.employee_id.user_id
        partner = recipient_user.partner_id if recipient_user else None

        # Send system notification to partner
        if send_system_notification and partner:
            plain_body = tools.html2plaintext(body_html)
            self.message_post(subject=subject, body=plain_body, message_type='notification',
                              subtype_xmlid='mail.mt_note', partner_ids=[partner.id])

        # Send email notification
        if send_email:
            company_email = self.env.company.email or self.env.user.email
            to_email = recipient_user.email if recipient_user else self.employee_id.work_email
            if to_email:
                mail = self.env['mail.mail'].create({
                    'email_from': company_email,
                    'email_to': to_email,
                    'subject': subject,
                    'body_html': body_html})
                mail.send()

        # Create activity if requested
        if schedule_activity and activity_summary and recipient_user:
            activity_type = self.env.ref('mail.mail_activity_data_todo')
            model = self.env['ir.model']._get(self._name)
            self.env['mail.activity'].create({
                'res_model_id': model.id,
                'res_model': model.model,
                'res_id': self.id,
                'activity_type_id': activity_type.id,
                'summary': activity_summary,
                'user_id': recipient_user.id,
                'date_deadline': fields.Date.context_today(self),
                'note': activity_summary, })

    # Submit loan for first approval and notify employee
    def action_submit(self):
        for loan in self:
            if not loan.installment_ids:
                raise UserError(_("Cannot submit loan without installment lines."))

            loan.write({'status': 'first_approve'})

            #  Notify first approver users group
            first_approve_group = self.env.ref('nexa_hr_loan_management.group_loan_first_approve')
            first_approvers = first_approve_group.users

            if first_approvers:
                subject = _("Loan Approval Required: %(name)s", name=loan.name)
                body = (f"<p>Loan <strong>{loan.name}</strong> from {loan.employee_id.name} requires your approval.</p>"
                        f"<p>Amount: <strong>{loan.loan_amount}</strong></p>")

                # Send notification to all first approvers
                for approver in first_approvers:
                    loan._send_loan_notification(
                        subject, body,
                        schedule_activity=True,
                        activity_summary=_("Review submitted loan %s") % loan.name,
                        target_user=approver,
                        send_system_notification=True,
                        send_email=False
                    )

    # First approval direct approve for installments and second approval for loans
    def action_first_approve(self):
        if not self.env.user.has_group('nexa_hr_loan_management.group_loan_first_approve'):
            raise UserError(_("You do not have permission to approve at this stage."))

        for loan in self:
            activities = self.env['mail.activity'].search([
                ('res_model', '=', self._name),
                ('res_id', '=', loan.id)
            ])
            if activities:
                activities.action_done()

            if loan.loan_type_id.type == 'installment':
                # Installment type: Approve directly
                loan.write({'status': 'approved'})

                installment_amount = loan.installment_ids[0].amount if loan.installment_ids else 0

                # Send email to employee
                subject = _("Your Loan %(name)s Is Approved", name=loan.name)
                body = (f"<p>Hi {loan.employee_id.name},</p>"
                        f"<p>Your loan <strong>{loan.name}</strong> has been approved.</p>"
                        f"<p>Amount: <strong>{loan.loan_amount}</strong></p>"
                        f"<p>Start Date: <strong>{loan.deduction_start_date}</strong></p>"
                        f"<p>First Installment Amount: <strong>{installment_amount:.2f}</strong></p>")
                loan._send_loan_notification(
                    subject, body,
                    target_user=loan.employee_id.user_id,
                    send_email=True
                )

            else:
                loan.write({'status': 'second_approve'})

                second_approve_group = self.env.ref('nexa_hr_loan_management.group_loan_second_approve')
                second_approvers = second_approve_group.users

                if second_approvers:
                    subject = _("Second Approval Required: %(name)s", name=loan.name)
                    body = (
                        f"<p>Loan <strong>{loan.name}</strong> for {loan.employee_id.name} requires your approval.</p>"
                        f"<p>Amount: <strong>{loan.loan_amount}</strong></p>")

                    # Send system notification to second approvers
                    for approver in second_approvers:
                        loan._send_loan_notification(
                            subject, body,
                            schedule_activity=True,
                            activity_summary=_("Proceed with second approval for %s") % loan.name,
                            target_user=approver,
                            send_system_notification=True,
                            send_email=False
                        )

    # Final approval with journal entry create and approve for request with loan type
    def action_second_approve(self):
        if not self.env.user.has_group('nexa_hr_loan_management.group_loan_second_approve'):
            raise UserError(_("You do not have permission to fully approve this loan."))
        for loan in self:
            if loan.loan_type_id.type == 'loan':
                # Create & post the journal entry
                if loan.journal_id:
                    partner_id = loan.employee_id.related_partner_id.id
                    move_vals = {
                        'journal_id': loan.journal_id.id,
                        'date': fields.Date.context_today(self),
                        'ref': loan.name,
                        'partner_id': partner_id,
                        'company_id': loan.company_id.id,
                        'line_ids': [
                            (0, 0, {
                                'account_id': loan.loan_type_id.account_id.id,
                                'name': loan.name,
                                'partner_id': partner_id,
                                'debit': loan.loan_amount,
                                'credit': 0.0,
                            }),
                            (0, 0, {
                                'account_id': loan.journal_id.default_account_id.id,
                                'name': loan.name,
                                'partner_id': partner_id,
                                'debit': 0.0,
                                'credit': loan.loan_amount,
                            }),
                        ],
                    }
                    move = self.env['account.move'].with_company(loan.company_id).create(move_vals)
                    move.action_post()

                    loan.write({'move_id': move.id})

                loan.write({'status': 'approved'})

                installment_amount = loan.installment_ids[0].amount if loan.installment_ids else 0

                # Send email to employee
                subject = _("Your Loan %(name)s Is Fully Approved", name=loan.name)
                body = (f"<p>Hi {loan.employee_id.name},</p>"
                        f"<p>Your loan <strong>{loan.name}</strong> has been approved.</p>"
                        f"<p>Amount: <strong>{loan.loan_amount}</strong></p>"
                        f"<p>Start Date: <strong>{loan.deduction_start_date}</strong></p>"
                        f"<p>First Installment Amount: <strong>{installment_amount:.2f}</strong></p>")
                loan._send_loan_notification(subject, body, target_user=loan.employee_id.user_id, send_email=True)

                activities = self.env['mail.activity'].search(
                    [('res_model', '=', self._name), ('res_id', '=', loan.id)])
                if activities:
                    activities.action_done()

    def action_cancel(self):
        return {
            'name': _('Cancel Loan'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.loan.cancel.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_loan_id': self.id}
        }

    def action_set_draft(self):
        self.write({'status': 'draft'})

    def action_view_journal_entry(self):
        self.ensure_one()

        move_ids = []
        if self.move_id:
            move_ids.append(self.move_id.id)
        if self.payment_move_id:
            move_ids.append(self.payment_move_id.id)

        if not move_ids:
            raise UserError(_("No journal entries found for this loan."))

        return {
            'name': _('Journal Entries'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'domain': [('id', 'in', move_ids)],
            'target': 'current',
        }

    def action_view_unpaid_installments(self):
        self.ensure_one()

        return {
            'name': _('Employee Loan Requests'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.employee.loan',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.employee_id.id)],
            'target': 'current',
        }

    # Add the register payment method:
    def action_register_payment(self):
        if not self.env.user.has_group('nexa_hr_loan_management.group_hr_loan_management'):
            raise UserError(_("You do not have permission to create payments."))
        for loan in self:
            unpaid_installments = loan.installment_ids.filtered(lambda x: not x.cleared)

            if not unpaid_installments:
                raise UserError(_("No unpaid installments found."))

            if not loan.payment_journal_id:
                raise UserError(_("Please set a Payment Journal before registering payment."))

            total_amount = sum(unpaid_installments.mapped('amount'))

            # Mark all as paid
            unpaid_installments.write({
                'cleared': True,
                'payment_date': fields.Date.today(),
                'payment_reference': f"Full payment for {loan.name}"})

            # Create journal entry for total amount
            if loan.journal_id:
                partner_id = loan.employee_id.related_partner_id.id
                move = self.env['account.move'].create({
                    'journal_id': loan.payment_journal_id.id,
                    'date': fields.Date.today(),
                    'ref': loan.name,
                    'partner_id': partner_id,
                    'line_ids': [
                        (0, 0, {
                            'account_id': loan.payment_journal_id.default_account_id.id,
                            'name': loan.name,
                            'partner_id': partner_id,
                            'debit': total_amount,
                            'credit': 0.0,
                        }),
                        (0, 0, {
                            'account_id': loan.loan_type_id.account_id.id,
                            'name': loan.name,
                            'partner_id': partner_id,
                            'debit': 0.0,
                            'credit': total_amount,
                        }),
                    ]
                })
                move.action_post()
                loan.write({'payment_move_id': move.id, 'payment_registered': True})

            subject = _("Full Payment - Loan %s") % loan.name
            body = (f"<p>Hi {loan.employee_id.name},</p>"
                    f"<p>Full payment received for loan <strong>{loan.name}</strong>.</p>"
                    f"<p>Total Amount Paid: {total_amount}</p>"
                    f"<p>All installments have been cleared.</p>"
                    f"<p>Thanks,<br/>{self.env.user.name}</p>")
            loan._send_loan_notification(subject, body)

    # Updated postponement method
    def action_postpone_next_payment(self):
        if not self.env.user.has_group('nexa_hr_loan_management.group_hr_loan_management'):
            raise UserError(_("You do not have permission to postpone payments."))

        for loan in self:
            if loan.status != 'approved':
                raise UserError(_("Can only postpone payments for approved loans."))

            unpaid_installments = loan.installment_ids.filtered(lambda x: not x.cleared).sorted('due_date')

            if not unpaid_installments:
                raise UserError(_("No unpaid installments found to postpone."))

            # Check contract end date before postponing
            contract = self.env['hr.contract'].search([
                ('employee_id', '=', loan.employee_id.id),
                ('state', '=', 'open')
            ], limit=1)

            if contract and contract.date_end:
                last_installment_date = max(unpaid_installments.mapped('due_date'))
                new_last_date = last_installment_date + relativedelta(months=1)

                if new_last_date > contract.date_end:
                    raise UserError(_(
                        "Cannot postpone: last installment would be on %s, which is after contract end date (%s)."
                    ) % (new_last_date.strftime('%Y-%m-%d'), contract.date_end.strftime('%Y-%m-%d')))

            # Postpone all unpaid installments by 1 month
            for installment in unpaid_installments:
                new_due_date = installment.due_date + relativedelta(months=1)
                installment.write({'due_date': new_due_date})

            # postpone count
            loan.write({'postpone_count': loan.postpone_count + 1})

            # Send notification
            first_installment = unpaid_installments[0]
            subject = _("Loan Payment Postponed - %s") % loan.name
            body = (f"<p>Loan <strong>{loan.name}</strong> postponed by 1 month.</p>"
                    f"<p>Next payment due: <strong>{first_installment.due_date.strftime('%Y-%m-%d')}</strong></p>"
                    f"<p>Total postponements: {loan.postpone_count}</p>")
            loan._send_loan_notification(subject, body)
