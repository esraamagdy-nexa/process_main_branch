from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.addons.bi_payslip_payment.wizard.payslip_payment_wizard import PayslipPaymentWizard as PPW


class PayslipPaymentWizard(models.Model):
    _inherit = 'payslip.payment.wizard'

    journal_id = fields.Many2one(domain=[('type', 'in', ['bank', 'cash'])])

    @api.model
    def default_get(self, fields):
        selected_records = self.env['hr.payslip'].browse(self._context.get('active_ids'))

        for rec in selected_records:
            if rec.move_id and rec.move_id.state != 'posted':
                raise UserError(_('Payslip "%s" journal entry must be posted before creating payment.') % rec.number)

        slip_number = []
        move_ids = {}
        payslipToMoveLine = {}
        paySlipTonetWage = {}
        paySlipToTotalWage = {}
        payment_journals = self.env['account.journal'].search([('type', 'in', ['bank', 'cash'])])
        for rec in selected_records:
            slip_number = self.env['account.move.line'].sudo().search([('name', '=', rec.number), ('journal_id', 'not in', payment_journals.ids)])
            paySlipTonetWage[rec.id] = rec.net_wage
            payslipToMoveLine[rec.id] = slip_number

        # Calculate total paid from payment journals (bank/cash)
        paySlipToTotalPaid = {}
        for rec in selected_records:
            payment_move_lines = self.env['account.move.line'].sudo().search([
                ('name', '=', rec.number),
                ('journal_id', 'in', payment_journals.ids),
                ('move_id.state', '=', 'posted')
            ])

            total_paid = 0
            processed_moves = []
            for pml in payment_move_lines:
                if pml.move_id.id not in processed_moves:
                    total_paid += abs(pml.move_id.amount_total)
                    processed_moves.append(pml.move_id.id)

            paySlipToTotalPaid[rec.id] = total_paid

        for key in payslipToMoveLine:
            move_ids = []
            total_moveline_Amount = 0
            for value in payslipToMoveLine[key]:
                if value.move_id in move_ids:
                    continue
                else:
                    total_moveline_Amount = total_moveline_Amount + value.move_id.amount_total
                    move_ids.append(value.move_id)
            # Subtract already paid amount from net wage
            paySlipToTotalWage[key] = paySlipTonetWage[key] - paySlipToTotalPaid[key]

        data = {}
        pay_lst = []
        for rec in selected_records:
            due_amount = paySlipToTotalWage[rec.id]
            if due_amount > 0:
                pay_lst.append((0, 0, {
                    'employee_id': rec.employee_id and rec.employee_id.id or False,
                    'number': rec.number or False,
                    'name': rec.name or False,
                    'payslip_id': rec and rec.id or False,
                    'net_wage': rec.net_wage if not due_amount else due_amount,
                    'amount_to_pay': rec.net_wage if not due_amount else due_amount,
                }))
            data.update({
                'payslip_ids': pay_lst,
            })
        return data

    PPW.default_get = default_get


    def create_journal_entries(self):
        if not self.env.user.has_group('nx_bi_payslip_payment_extend.group_create_payslip_payment'):
            raise UserError(_('You not allowed to create payslip payments.'))
        for rec in self:
            move = []
            for line in rec.payslip_ids:
                if line.journal_id.type not in ['bank', 'cash']:
                    raise UserError(_('Invalid Payment Journal, you must use a Bank or Cash journal for payment.' ))
                line_items = []
                debit = line.amount_to_pay
                credit = line.amount_to_pay
                if line.amount_to_pay > line.net_wage:
                    raise UserError(_('Amount To Pay will not be greater than Net Wage'))

                net_salary_rule = self.env['hr.salary.rule'].search([('code', '=', 'NET')], limit=1)
                if not net_salary_rule:
                    raise UserError(_('NET salary rule not found.'))
                if not net_salary_rule.account_credit:
                    raise UserError(_('Credit Account not configured for NET rule.'))

                salary_rule_account = net_salary_rule.account_credit.id

                line_items.append((0, 0, {
                    'name': line.number,
                    'debit': debit,
                    'account_id': salary_rule_account,
                    'partner_id': line.employee_id.work_contact_id.id,
                }))
                line_items.append((0, 0, {
                    'name': line.number,
                    'credit': credit,
                    'account_id': line.journal_id.default_account_id.id,
                    'partner_id': line.employee_id.work_contact_id.id,
                }))
                move.append({
                    'name': '/',
                    'journal_id': line.journal_id.id,
                    'date': fields.Date.today(),
                    'ref': rec.name,
                    'state': 'draft',
                    'line_ids': line_items
                })
                if line.amount_to_pay == line.net_wage:
                    selected_records = self.env['hr.payslip'].browse(self._context.get('active_ids'))
                    selected_records.action_payslip_paid()


        move_id = rec.env['account.move'].create(move)
        move_id._post()
        return move_id

    PPW.create_journal_entries = create_journal_entries

class PayslipPaymentWizardLine(models.Model):
    _inherit = 'payslip.payment.wizard.line'

    net_wage = fields.Float(digits=(16, 4))
    amount_to_pay = fields.Float(digits=(16, 4))