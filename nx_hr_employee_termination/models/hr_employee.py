from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    termination_ids = fields.One2many(comodel_name='hr.termination', inverse_name='employee_id', string='Terminations')
    termination_count = fields.Integer(string='Termination Count', compute='_compute_termination_count')
    active_termination_id = fields.Many2one(comodel_name='hr.termination', string='Active Termination',
                                            compute='_compute_active_termination')

    # Total number of termination for employee
    @api.depends('termination_ids')
    def _compute_termination_count(self):
        for employee in self:
            employee.termination_count = len(employee.termination_ids)

    # Check if employee has an active termination
    @api.depends('termination_ids.state')
    def _compute_active_termination(self):
        for employee in self:
            active = employee.termination_ids.filtered(lambda t: t.state in ['draft', 'confirm', 'done'])
            employee.active_termination_id = active[0] if active else False

    # View termination requests for employee
    def action_view_terminations(self):
        self.ensure_one()
        return {
            'name': _('Terminations for %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'hr.termination',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }

    # Create new termination request for employee
    def action_create_termination(self):
        self.ensure_one()
        if self.active_termination_id:
            raise ValidationError(
                _('Employee already has an active termination request (%s).') % self.active_termination_id.name)
        return {
            'name': _('Create Termination Request'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.termination',
            'view_mode': 'form',
            'context': {'default_employee_id': self.id},
            'target': 'current',
        }
