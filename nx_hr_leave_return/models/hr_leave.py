from odoo import models, fields, api, _


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    leave_return_id = fields.Many2one(comodel_name='hr.leave.return',string='Leave Return',readonly=True,copy=False)
    leave_return_count = fields.Integer(compute='_compute_leave_return_count')

    @api.depends('leave_return_id')
    def _compute_leave_return_count(self):
        for leave in self:
            leave.leave_return_count = 1 if leave.leave_return_id else 0

    # Create leave return record when leave is approved
    def action_validate(self, check_state=True):
        res = super().action_validate(check_state=check_state)
        # Create return leave
        for leave in self.filtered(lambda l: l.holiday_status_id.require_return and not l.leave_return_id):
            leave_return = self.env['hr.leave.return'].create({
                'employee_id': leave.employee_id.id,
                'leave_id': leave.id,
                'leave_type_id': leave.holiday_status_id.id,
                'leave_duration': leave.number_of_days,
                'planned_return_date': leave.date_to.date(),
                'actual_return_date': leave.date_to.date(),
            })
            leave.leave_return_id = leave_return.id

        return res

    # Skip notifications
    def action_refuse(self):
        if self.env.context.get('from_leave_return'):
            self.write({'state': 'refuse'})
            return True
        return super().action_refuse()


    # Open related leave return
    def action_view_leave_return(self):
        self.ensure_one()
        return {
            'name': _('Leave Return'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.leave.return',
            'view_mode': 'form',
            'res_id': self.leave_return_id.id,
        }
