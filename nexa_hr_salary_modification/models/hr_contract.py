from odoo import models, fields, api


class HrContract(models.Model):
    _inherit = 'hr.contract'

    salary_modification_count = fields.Integer(
        string='Salary Modifications Count',
        compute='_compute_salary_modification_count'
    )

    @api.depends('employee_id')
    def _compute_salary_modification_count(self):
        for contract in self:
            if contract.employee_id:
                contract.salary_modification_count = self.env['nexa.hr.salary.modification'].search_count([
                    ('employee_id', '=', contract.employee_id.id)
                ])
            else:
                contract.salary_modification_count = 0

    def action_view_salary_modifications(self):
        self.ensure_one()
        if not self.employee_id:
            return {'type': 'ir.actions.act_window_close'}
        
        action = self.env.ref('nexa_hr_salary_modification.action_nexa_hr_salary_modification').read()[0]
        action['domain'] = [('employee_id', '=', self.employee_id.id)]
        action['context'] = {
            'default_employee_id': self.employee_id.id,
            'default_contract_id': self.id,
        }
        return action
