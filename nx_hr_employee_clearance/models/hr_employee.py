from odoo import models, fields, api, _


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    clearance_request_ids = fields.One2many(comodel_name='hr.clearance.request', inverse_name='employee_id',
                                            string='Clearance Requests')
    clearance_count = fields.Integer(string='Clearance Count', compute='_compute_clearance_count')

    # Calculate total number of clearance requests for employee
    @api.depends('clearance_request_ids')
    def _compute_clearance_count(self):
        for employee in self:
            employee.clearance_count = len(employee.clearance_request_ids)

    # View clearance requests for employee
    def action_view_clearances(self):
        self.ensure_one()
        return {
            'name': _('Clearance Requests for %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'hr.clearance.request',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }

    # Create new clearance request for employee
    def action_create_clearance(self):
        self.ensure_one()
        return {
            'name': _('Create Clearance Request'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.clearance.request',
            'view_mode': 'form',
            'context': {'default_employee_id': self.id},
            'target': 'current',
        }
