from odoo import models, fields

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    last_transfer_date = fields.Date('Last Transfer Date')
    transfer_ids = fields.One2many(comodel_name='employee.transfer', inverse_name='employee_id', string='Transfers')
    transfer_count = fields.Integer(string='Transfer Count', compute='_compute_transfer_count')

    def _compute_transfer_count(self):
        for record in self:
            record.transfer_count = len(record.transfer_ids)

    def action_view_transfers(self):
        return {
            'name': 'Transfers',
            'type': 'ir.actions.act_window',
            'res_model': 'employee.transfer',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id}
        }