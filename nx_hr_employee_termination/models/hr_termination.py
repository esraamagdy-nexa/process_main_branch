from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta


class HrTermination(models.Model):
    _name = 'hr.termination'
    _description = 'Employee Termination'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True, tracking=True,
                                  domain="[('contract_id', '!=', False), ('contract_id.state', '=', 'open')]")
    department_id = fields.Many2one(related='employee_id.department_id', string='Department', store=True, readonly=True)
    job_id = fields.Many2one(related='employee_id.job_id', string='Job Position', store=True, readonly=True)
    contract_id = fields.Many2one(comodel_name='hr.contract', string='Contract', compute='_compute_contract_id',
                                  store=True)
    request_date = fields.Date(string='Request Date', default=fields.Date.today, required=True, readonly=True,
                               copy=False)
    last_working_date = fields.Date(string='Last Working Date', tracking=True, required=True)
    termination_reason_id = fields.Many2one(comodel_name='hr.departure.reason', string='Departure Reason',
                                            required=True, tracking=True)
    termination_type_id = fields.Many2one(comodel_name='hr.termination.type', string='Termination Type',
                                          required=True, tracking=True)
    notes = fields.Text(string='Notes', tracking=True, copy=False)

    contract_start_date = fields.Date(string='Contract Start Date', compute='_compute_service_details', store=True)
    service_years = fields.Float(string='Service Years', compute='_compute_service_details', store=True)
    service_years_display = fields.Char(string='Service Period', compute='_compute_service_details', store=True)

    basic_salary = fields.Monetary(string='Total Monthly Wage', compute='_compute_basic_salary', store=True)
    eos_base_amount = fields.Monetary(string='Base Amount', compute='_compute_eos', store=True)
    eos_percentage = fields.Float(string='Percentage %', compute='_compute_eos', store=True)
    eos_amount = fields.Monetary(string='Final Amount', compute='_compute_eos', store=True)
    compensatory_bonus = fields.Monetary(string='Additional Bonus', compute='_compute_eos', store=True)

    base_wage = fields.Monetary(string='Base Wage', compute='_compute_base_wage', store=True)
    allowance_line_ids = fields.One2many(comodel_name='hr.termination.allowance.line', inverse_name='termination_id',
                                         string='Allowance Breakdown', compute='_compute_allowance_lines', store=True)
    last_month_salary = fields.Monetary(string='Last Month Salary', compute='_compute_settlement', store=True)
    unused_leave_amount = fields.Monetary(string='Unused Leave Payment', compute='_compute_settlement', store=True)
    other_allowances = fields.Monetary(string='Other Allowances')
    other_deductions = fields.Monetary(string='Deductions')
    total_settlement = fields.Monetary(string='Total Payment', compute='_compute_settlement', store=True)
    unused_leave_days = fields.Float(string='Unused Leave Days', compute='_compute_unused_leaves', store=True)
    rule_set_id = fields.Many2one(comodel_name='hr.eos.rule.set', string='Rules Configuration',
                                  compute='_compute_rule_set_id', store=True)
    clearance_request_id = fields.Many2one(comodel_name='hr.clearance.request', string='Clearance Request')
    state = fields.Selection(selection=[
        ('draft', 'Draft'),
        ('confirm', 'Confirmed'),
        ('done', 'Completed'),
        ('cancel', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)
    company_id = fields.Many2one(comodel_name='res.company', string='Company', default=lambda self: self.env.company,
                                 required=True, readonly=True)
    currency_id = fields.Many2one(related='company_id.currency_id')

    @api.constrains('employee_id', 'contract_id')
    def _check_running_contract(self):
        for rec in self:
            if rec.employee_id and not rec.contract_id:
                raise ValidationError(_('Employee %s does not have a running contract.') % rec.employee_id.name)

    # Validate that last working date is not before request date
    @api.constrains('request_date', 'last_working_date')
    def _check_dates(self):
        for rec in self:
            if rec.last_working_date and rec.request_date and rec.last_working_date < rec.request_date:
                raise ValidationError(_('Last Working Date cannot be before Request Date.'))

    # Add sequence number
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hr.termination') or _('New')
        return super().create(vals_list)

    # Check employee active contract at termination request date
    @api.depends('employee_id', 'request_date')
    def _compute_contract_id(self):
        for rec in self:
            if rec.employee_id and rec.request_date:
                rec.contract_id = self.env['hr.contract'].search([
                    ('employee_id', '=', rec.employee_id.id),
                    ('state', '=', 'open')], limit=1)
            else:
                rec.contract_id = False

    # Auto assign default EOS rule
    @api.depends('company_id')
    def _compute_rule_set_id(self):
        for rec in self:
            if rec.company_id:
                rule_set = self.env['hr.eos.rule.set'].search([
                    ('company_id', '=', rec.company_id.id),
                    ('is_default', '=', True),
                    ('active', '=', True)
                ], limit=1)
                rec.rule_set_id = rule_set if rule_set else False
            else:
                rec.rule_set_id = False

    # Calculate total service period from contract start to last working day
    @api.depends('contract_id', 'last_working_date')
    def _compute_service_details(self):
        for rec in self:
            if rec.contract_id and rec.last_working_date:
                start = rec.contract_id.date_start
                end = rec.last_working_date
                rec.contract_start_date = start

                delta = relativedelta(end, start)
                years, months, days = delta.years, delta.months, delta.days

                total_days = (end - start).days
                rec.service_years = total_days / 365.0
                rec.service_years_display = f"{years} years, {months} months, {days} days"
            else:
                rec.contract_start_date = False
                rec.service_years = 0.0
                rec.service_years_display = '0 years'

    # Get salary component
    def _get_salary_component(self, component_name):
        self.ensure_one()
        if not self.contract_id or not self.rule_set_id:
            return 0.0

        # Check if this allowance is configured
        allowance = self.rule_set_id.allowance_ids.filtered(lambda a: a.contract_field == component_name and a.active)
        if not allowance:
            return 0.0

        # Get value from contract
        if not hasattr(self.contract_id, component_name):
            return 0.0
        return getattr(self.contract_id, component_name) or 0.0

    # Get employee monthly Salary
    @api.depends('contract_id', 'rule_set_id.allowance_ids', 'rule_set_id.allowance_ids.active')
    def _compute_basic_salary(self):
        for rec in self:
            if not rec.contract_id:
                rec.basic_salary = 0.0
                continue

            total = rec.contract_id.wage
            # Add configured allowances
            for allowance in rec.rule_set_id.allowance_ids.filtered(lambda a: a.active):
                total += rec._get_salary_component(allowance.contract_field)

            rec.basic_salary = total

    # Compute base wage
    @api.depends('contract_id')
    def _compute_base_wage(self):
        for rec in self:
            rec.base_wage = rec.contract_id.wage if rec.contract_id else 0.0

    # Compute allowance lines
    @api.depends('contract_id', 'rule_set_id.allowance_ids', 'rule_set_id.allowance_ids.active')
    def _compute_allowance_lines(self):
        AllowanceLine = self.env['hr.termination.allowance.line']
        for rec in self:
            rec.allowance_line_ids.unlink()

            if not rec.contract_id or not rec.rule_set_id:
                continue

            # Create line for each configured allowance
            lines = []
            for allowance in rec.rule_set_id.allowance_ids.filtered(lambda a: a.active):
                amount = rec._get_salary_component(allowance.contract_field)
                if amount > 0:
                    lines.append((0, 0, {'name': allowance.name, 'amount': amount, }))

            rec.allowance_line_ids = lines

    # Calculate termination benefits
    @api.depends('basic_salary', 'service_years', 'termination_type_id', 'rule_set_id', 'employee_id.gender')
    def _compute_eos(self):
        for rec in self:
            # Reset values
            if not rec.basic_salary or not rec.service_years or not rec.rule_set_id:
                rec.eos_base_amount = rec.eos_percentage = rec.eos_amount = rec.compensatory_bonus = 0.0
                continue

            years = rec.service_years
            total_salary = rec.basic_salary

            # Calculate base amount using configured method
            base_amount = rec._calculate_base_benefit(total_salary, years)
            rec.eos_base_amount = base_amount
            rec.compensatory_bonus = 0.0

            # Find applicable rule
            applicable_rule = rec._find_applicable_rule()

            if applicable_rule:
                rec.eos_percentage = applicable_rule.eos_percentage
                rec.eos_amount = base_amount * (applicable_rule.eos_percentage / 100)

                # Apply bonus if configured
                if applicable_rule.apply_compensatory_bonus:
                    rec.compensatory_bonus = total_salary * applicable_rule.compensatory_bonus_rate * years
            else:
                # No rule found
                rec.eos_percentage = 0.0
                rec.eos_amount = 0.0

    # Calculate base benefit amount based on configured method
    def _calculate_base_benefit(self, monthly_salary, years):
        self.ensure_one()
        method = self.rule_set_id.calculation_method
        if method == 'simple':
            # Simple calculation
            return monthly_salary * self.rule_set_id.monthly_simple_rate * years
        elif method == 'tier':
            # Tier calculation
            total_amount = 0.0
            remaining_years = years
            for tier in self.rule_set_id.tier_ids.sorted(key=lambda t: t.year_from):
                tier_duration = tier.year_to - tier.year_from
                years_in_tier = min(tier_duration, remaining_years)

                if years_in_tier > 0:
                    total_amount += monthly_salary * tier.monthly_rate * years_in_tier
                    remaining_years -= years_in_tier

                if remaining_years <= 0:
                    break
            return total_amount
        return 0.0

    # Find applicable rule based on conditions
    def _find_applicable_rule(self):
        self.ensure_one()

        if not self.rule_set_id or not self.termination_type_id:
            return False

        # Filter rules by type and years
        applicable_rules = self.rule_set_id.rule_ids.filtered(
            lambda
                r: r.termination_type_id.id == self.termination_type_id.id and r.service_year_from <= self.service_years <= r.service_year_to)

        # Apply gender filter if configured
        if applicable_rules:
            gender_filtered = applicable_rules.filtered(
                lambda r: not r.apply_gender_filter or (r.gender == self.employee_id.gender))
            if gender_filtered:
                applicable_rules = gender_filtered

        return applicable_rules[0] if applicable_rules else False

    # Calculate unused vacation days balance
    @api.depends('employee_id', 'last_working_date')
    def _compute_unused_leaves(self):
        for rec in self:
            # Skip if missing employee or date
            if not rec.employee_id or not rec.last_working_date:
                rec.unused_leave_days = 0.0
                continue

            # Get all approved leave allocations
            allocations = self.env['hr.leave.allocation'].search([
                ('employee_id', '=', rec.employee_id.id),
                ('state', '=', 'validate'),
            ])

            # Get all approved leave taken
            leaves = self.env['hr.leave'].search([
                ('employee_id', '=', rec.employee_id.id),
                ('state', '=', 'validate'),
            ])

            # Calculate balance = Allocated - Used
            total_allocated = sum(allocations.mapped('number_of_days'))
            total_used = sum(leaves.mapped('number_of_days'))
            rec.unused_leave_days = total_allocated - total_used

    # Calculate final settlement
    @api.depends('basic_salary', 'last_working_date', 'eos_amount', 'unused_leave_days', 'other_allowances',
                 'other_deductions', 'compensatory_bonus')
    def _compute_settlement(self):
        for rec in self:
            # Skip if missing required data
            if not rec.last_working_date or not rec.basic_salary:
                rec.last_month_salary = rec.unused_leave_amount = rec.total_settlement = 0.0
                continue

            # Last month salary
            if rec.rule_set_id and rec.rule_set_id.include_last_month_salary:
                month_start = rec.last_working_date.replace(day=1)
                days_in_month = (month_start + relativedelta(months=1) - relativedelta(days=1)).day
                rec.last_month_salary = (rec.basic_salary / days_in_month) * rec.last_working_date.day
            else:
                rec.last_month_salary = 0.0

            # Unused vacation payment
            if rec.rule_set_id and rec.rule_set_id.include_unused_leave_payment:
                leave_days_divisor = rec.rule_set_id.leave_calculation_days
                rec.unused_leave_amount = (rec.basic_salary / leave_days_divisor) * rec.unused_leave_days
            else:
                rec.unused_leave_amount = 0.0

            # Total settlement Payments & Deductions
            rec.total_settlement = (
                    rec.last_month_salary + rec.eos_amount + rec.compensatory_bonus + rec.unused_leave_amount + rec.other_allowances - rec.other_deductions)

    def action_confirm(self):
        self.write({'state': 'confirm'})
        # Create clearance
        self._create_clearance_request()

    def action_complete_termination(self):
        if self.clearance_request_id and self.clearance_request_id.state != 'done':
            raise ValidationError(_('Employee clearance must be completed first.'))
        # Set contract end date
        self._finalize_termination()
        self.write({'state': 'done'})

    def action_cancel_termination(self):
        if self.state == 'done':
            raise ValidationError(_('Cannot cancel completed termination.'))
        self.write({'state': 'cancel'})

    def action_reset_to_draft(self):
        if self.state != 'cancel':
            raise ValidationError(_('Only cancelled terminations can be reset to draft.'))
        self.write({'state': 'draft'})

    def action_view_clearance(self):
        self.ensure_one()
        return {
            'name': _('Clearance Request'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.clearance.request',
            'res_id': self.clearance_request_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

    # Create clearance request for termination request
    def _create_clearance_request(self):
        self.ensure_one()

        # Check exist clearance for employee with same last working date
        existing_clearance = self.env['hr.clearance.request'].search([
            ('employee_id', '=', self.employee_id.id),
            ('last_working_date', '=', self.last_working_date),
            ('state', '!=', 'cancel')
        ], limit=1)

        if existing_clearance:
            # Link to existing clearance instead of creating new one
            self.clearance_request_id = existing_clearance.id
            return

        plan = self.env['hr.clearance.plan'].search([('active', '=', True)], limit=1)
        if not plan:
            raise ValidationError(_('No active clearance plan found.'))

        # Prepare clearance lines from plan items
        line_vals = []
        for item in plan.item_ids:
            line_vals.append((0, 0, {
                'item_id': item.id,
                'name': item.name,
                'notes': item.notes,
                'department_id': item.department_id.id,
                'user_ids': [(6, 0, item.user_ids.ids)],
                'item_type': item.item_type,
            }))

        # Create new clearance request with lines
        clearance = self.env['hr.clearance.request'].create({
            'employee_id': self.employee_id.id,
            'plan_id': plan.id,
            'last_working_date': self.last_working_date,
            'clearance_reason_id': self.termination_reason_id.id,
            'clearance_reason': self.notes,
            'line_ids': line_vals,
        })

        clearance.action_start_clearance()
        self.clearance_request_id = clearance.id

    # Update contract end date
    def _finalize_termination(self):
        self.ensure_one()
        current_contract = self.env['hr.contract'].search([
            ('employee_id', '=', self.employee_id.id),
            ('state', '=', 'open')], limit=1)
        # Update contract end date
        if current_contract:
            current_contract.write({'date_end': self.last_working_date})

    # Cron to archive employees on last working date
    @api.model
    def _cron_archive_terminated_employees(self):
        today = fields.Date.today()

        # Search completed terminations with last working date is today
        terminations = self.search([
            ('state', '=', 'done'),
            ('last_working_date', '<=', today),
            ('employee_id.active', '=', True)
        ])

        for termination in terminations:
            # Archive employee with departure details
            termination.employee_id.write({
                'active': False,
                'departure_reason_id': termination.termination_reason_id.id,
                'departure_date': termination.last_working_date,
                'departure_description': termination.notes or False,
            })

    ### Create JE ###
    employee_payable_account = fields.Many2one(comodel_name='account.account', string='Employee Payable Account',
                                               compute='_compute_employee_payable_account', store=True, readonly=False)
    journal_entry_count = fields.Integer(string='Journal Entry Count', compute='_compute_journal_entry_count')

    @api.depends('employee_id')
    def _compute_employee_payable_account(self):
        for rec in self:
            if rec.employee_id and rec.employee_id.related_partner_id:
                rec.employee_payable_account = rec.employee_id.related_partner_id.property_account_payable_id
            else:
                rec.employee_payable_account = False

    @api.depends('name')
    def _compute_journal_entry_count(self):
        for rec in self:
            if rec.name and rec.name != _('New'):
                rec.journal_entry_count = self.env['account.move'].search_count([('ref', '=', rec.name)])
            else:
                rec.journal_entry_count = 0

    # Create Journal entry
    def action_create_journal_entry(self):
        self.ensure_one()

        if not self.rule_set_id:
            raise ValidationError(_('Please configure termination rule set first.'))

        rule_set = self.rule_set_id

        # Validate required accounts
        required_accounts = []
        if self.eos_amount > 0 and not rule_set.eos_amount_account:
            required_accounts.append('EOS Amount Account')
        if self.last_month_salary > 0 and not rule_set.last_month_salary_account:
            required_accounts.append('Last Month Salary Account')
        if self.unused_leave_amount != 0 and not rule_set.unused_leave_amount_account:
            required_accounts.append('Unused Leave Account')
        if self.other_allowances > 0 and not rule_set.other_allowances_account:
            required_accounts.append('Other Allowances Account')
        if self.other_deductions > 0 and not rule_set.other_deductions_account:
            required_accounts.append('Other Deductions Account')
        if not self.employee_payable_account:
            required_accounts.append('Employee Payable Account')

        if required_accounts:
            raise ValidationError(_('Please configure the following accounts: %s') % ', '.join(required_accounts))

        partner_id = self.employee_id.related_partner_id.id

        # Prepare analytic distribution 100% of employee analytic account
        analytic_distribution = False
        if self.employee_id.analytic_account_id:
            analytic_distribution = {str(self.employee_id.analytic_account_id.id): 100}

        # Prepare journal entry lines
        line_ids = []

        # Debit lines
        if self.eos_amount > 0:
            line_ids.append((0, 0, {
                'name': f'EOS Amount - {self.employee_id.name}',
                'account_id': rule_set.eos_amount_account.id,
                'debit': self.eos_amount + self.compensatory_bonus,
                'credit': 0.0,
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))

        if self.last_month_salary > 0:
            line_ids.append((0, 0, {
                'name': f'Last Month Salary - {self.employee_id.name}',
                'account_id': rule_set.last_month_salary_account.id,
                'debit': self.last_month_salary,
                'credit': 0.0,
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))

        if self.unused_leave_amount > 0:
            line_ids.append((0, 0, {
                'name': f'Unused Leave - {self.employee_id.name}',
                'account_id': rule_set.unused_leave_amount_account.id,
                'debit': self.unused_leave_amount,
                'credit': 0.0,
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))
        elif self.unused_leave_amount < 0:
            line_ids.append((0, 0, {
                'name': f'Unused Leave - {self.employee_id.name}',
                'account_id': rule_set.unused_leave_amount_account.id,
                'debit': 0.0,
                'credit': abs(self.unused_leave_amount),
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))

        if self.other_allowances > 0:
            line_ids.append((0, 0, {
                'name': f'Other Allowances - {self.employee_id.name}',
                'account_id': rule_set.other_allowances_account.id,
                'debit': self.other_allowances,
                'credit': 0.0,
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))

        # Credit lines
        if self.other_deductions > 0:
            line_ids.append((0, 0, {
                'name': f'Other Deductions - {self.employee_id.name}',
                'account_id': rule_set.other_deductions_account.id,
                'debit': 0.0,
                'credit': self.other_deductions,
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))

        if self.total_settlement > 0:
            line_ids.append((0, 0, {
                'name': f'Termination Settlement - {self.employee_id.name}',
                'account_id': self.employee_payable_account.id,
                'debit': 0.0,
                'credit': self.total_settlement,
                'partner_id': partner_id,
                'analytic_distribution': analytic_distribution,
            }))

        if len(line_ids) < 2:
            raise ValidationError(_('Cannot create journal entry: No amounts to process.'))

        # Create journal entry
        move = self.env['account.move'].create({
            'move_type': 'entry',
            'date': self.last_working_date,
            'ref': self.name,
            'line_ids': line_ids,
        })

        return {
            'name': _('Journal Entry'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': move.id,
            'target': 'current',
        }

    def action_view_journal_entries(self):
        self.ensure_one()

        domain = [('ref', '=', self.name)]
        journal_entries = self.env['account.move'].search(domain)

        return {
            'name': _('Journal Entries'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'domain': domain,
            'context': {'create': False},
        }


class HrTerminationAllowanceLine(models.Model):
    _name = 'hr.termination.allowance.line'
    _description = 'Termination Allowance Line'

    termination_id = fields.Many2one(comodel_name='hr.termination', string='Termination',
                                     required=True, ondelete='cascade')
    name = fields.Char(string='Allowance', required=True)
    amount = fields.Monetary(string='Amount', currency_field='currency_id')
    currency_id = fields.Many2one(related='termination_id.currency_id')
