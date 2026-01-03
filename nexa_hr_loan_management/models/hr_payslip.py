from odoo import models, api, _
from odoo import Command


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    @api.depends('employee_id', 'contract_id', 'struct_id', 'date_from', 'date_to', 'struct_id')
    def _compute_input_line_ids(self):

        super()._compute_input_line_ids()

        LoanInst = self.env['hr.loan.installment']
        InputType = self.env['hr.payslip.input.type'].search([('code', '=', 'LOAN_DED')], limit=1)

        if not InputType:
            return

        for slip in self:
            # Remove existing loan deduction input lines to avoid duplicates
            existing_loan_inputs = slip.input_line_ids.filtered(lambda x: x.input_type_id.code == 'LOAN_DED')
            slip.input_line_ids = slip.input_line_ids - existing_loan_inputs

            # Find all installments employee in the slip's date range
            dues = LoanInst.search([
                ('loan_id.employee_id', '=', slip.employee_id.id),
                ('loan_id.company_id', '=', slip.company_id.id),
                ('due_date', '>=', slip.date_from),
                ('due_date', '<=', slip.date_to),
                ('cleared', '=', False),
                ('loan_id.status', '=', 'approved'),
            ])

            # Create new input lines for each due installment
            new_input_lines = []
            for inst in dues:
                new_line_vals = {
                    'name': f"{inst.loan_id.name} — Installment #{inst.installment_number}",
                    'input_type_id': InputType.id,
                    'amount': inst.amount,
                }
                new_input_lines.append(Command.create(new_line_vals))

            if new_input_lines:
                slip.write({'input_line_ids': new_input_lines})

    def action_payslip_done(self):
        res = super().action_payslip_done()
        for slip in self:
            # Mark installments as cleared for this payslip period
            LoanInst = self.env['hr.loan.installment']
            dues = LoanInst.search([
                ('loan_id.employee_id', '=', slip.employee_id.id),
                ('loan_id.company_id', '=', slip.company_id.id),
                ('due_date', '>=', slip.date_from),
                ('due_date', '<=', slip.date_to),
                ('cleared', '=', False),
                ('loan_id.status', '=', 'approved'),
            ])
            dues.write({'cleared': True})

        return res
