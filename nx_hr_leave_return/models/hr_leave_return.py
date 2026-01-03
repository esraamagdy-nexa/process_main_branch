from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class LeaveReturn(models.Model):
    _name = 'hr.leave.return'
    _description = 'Leave Return'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default='New')
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True, tracking=True)

    leave_id = fields.Many2one(comodel_name='hr.leave', string='Leave', readonly=True, store=True)
    leave_type_id = fields.Many2one(comodel_name='hr.leave.type', string='Leave Type', readonly=True)
    leave_duration = fields.Float(string='Leave Duration Days', readonly=True)
    planned_return_date = fields.Date(string='Planned Return Date', readonly=True)

    actual_return_date = fields.Date(string='Actual Return Date', required=True, tracking=True)
    early_return_days = fields.Integer(string='Early Return Days', compute='_compute_return_difference', store=True)
    # late_return_days = fields.Integer(string='Late Return Days', compute='_compute_return_difference', store=True)

    state = fields.Selection(selection=[
        ('draft', 'Draft'),
        ('hr_approval', 'Pending HR Approval'),
        ('manager_approve','Pending Manager Approve'),
        ('approved', 'Approved'),
        ('refused', 'Refused')
    ], string='Status', default='draft', tracking=True)

    notes = fields.Text(string='Notes')
    company_id = fields.Many2one(comodel_name='res.company', string='Company', default=lambda self: self.env.company)


    # Calculate days between planned and actual return dates
    @api.depends('actual_return_date', 'planned_return_date')
    def _compute_return_difference(self):
        for rec in self:
            if rec.actual_return_date and rec.planned_return_date:
                delta = (rec.planned_return_date - rec.actual_return_date).days
                rec.early_return_days = delta if delta > 0 else 0
                # rec.late_return_days = abs(delta) if delta < 0 else 0
            else:
                rec.early_return_days = 0
                # rec.late_return_days = 0

    # Validate return date is not before leave start date
    @api.constrains('actual_return_date', 'leave_id')
    def _check_return_date(self):
        for rec in self:
            if rec.actual_return_date and rec.leave_id:
                if rec.actual_return_date < rec.leave_id.date_from.date():
                    raise ValidationError(_('Actual return date cannot be before leave start date.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('hr.leave.return') or 'New'
        return super().create(vals_list)

    def action_submit(self):
        for rec in self:
            if not rec.leave_id:
                raise ValidationError(_('No active leave found for this employee.'))
            rec.state = 'hr_approval'

    def action_hr_approve(self):
        for rec in self:
            if not rec.leave_id:
                raise ValidationError(_('No active leave found for this employee.'))
            rec.state = 'manager_approve'


    def action_manager_approve(self):
        for rec in self:
            rec.state = 'approved'
            if rec.leave_id and rec.early_return_days > 0:
                rec._process_early_return()


    # Process Early Return
    def _process_early_return(self):
        self.ensure_one()
        if not self.leave_id or not self.actual_return_date:
            return

        leave = self.leave_id
        # Calculate new end date and combine time
        new_end_date = self.actual_return_date - timedelta(days=1)
        new_date_to = datetime.combine(new_end_date, leave.date_to.time())

        if new_date_to < leave.date_from:
            raise ValidationError(_('Return date would make leave end before it starts.'))
        # Cancel leave without notifications
        leave.with_context(from_leave_return=True).action_refuse()
        # Reset to draft without notifications
        leave.with_context(from_leave_return=True).action_reset_confirm()
        # Update leave dates while in draft
        leave.write({
            'date_to': new_date_to,
            'request_date_to': new_end_date,
        })
        # Approve leave
        leave.action_validate()
        # Add changes in chatter
        message = _('Leave Return %s: Employee returned early on %s (%s days early). Leave adjusted to %s.') % (
            self.name, self.actual_return_date, self.early_return_days, new_end_date)
        leave.message_post(body=message)

    def action_refuse(self):
        self.write({'state': 'refused'})

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})

    # Open related time off
    def action_view_time_off(self):
        self.ensure_one()
        return {
            'name': _('Time Off'),
            'type': 'ir.actions.act_window',
            'res_model': 'hr.leave',
            'view_mode': 'form',
            'res_id': self.leave_id.id,
            'target': 'current',
        }