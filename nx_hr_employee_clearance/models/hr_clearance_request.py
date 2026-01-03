from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ClearanceRequest(models.Model):
    _name = 'hr.clearance.request'
    _description = 'Employee Clearance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True, tracking=True)
    department_id = fields.Many2one(related='employee_id.department_id', string='Department', store=True, readonly=True)
    job_id = fields.Many2one(related='employee_id.job_id', string='Job Title', store=True, readonly=True)
    plan_id = fields.Many2one(comodel_name='hr.clearance.plan', string='Clearance Plan', required=True, tracking=True)
    request_date = fields.Date(string='Request Date', default=fields.Date.today, required=True, readonly=True,
                               copy=False)
    last_working_date = fields.Date(string='Last Working Date', tracking=True, required=True, copy=False)
    clearance_reason_id = fields.Many2one(comodel_name='hr.departure.reason', string='Clearance Reason', tracking=True,
                                          required=True, copy=False)
    clearance_reason = fields.Text(string='Reason Description', tracking=True, copy=False)
    confirmed_date = fields.Date(string='Confirmed Date', readonly=True)
    state = fields.Selection(selection=[
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)
    line_ids = fields.One2many(comodel_name='hr.clearance.line', inverse_name='request_id', string='Clearance Lines')

    total_items = fields.Integer(string='Total Items', compute='_compute_progress', store=True, readonly=True,
                                 copy=False)
    completed_items = fields.Integer(string='Completed Items', compute='_compute_progress', store=True, readonly=True,
                                     copy=False)
    progress = fields.Float(string='Progress (%)', compute='_compute_progress', store=True, readonly=True, copy=False)

    requested_by = fields.Many2one(comodel_name='res.users', string='Requested By', default=lambda self: self.env.user,
                                   readonly=True)
    attachment_ids = fields.Many2many(comodel_name='ir.attachment', string='Clearance Attachments')
    company_id = fields.Many2one(comodel_name='res.company', string='Company', default=lambda self: self.env.company,
                                 required=True, readonly=True)

    # Calculate clearance progress based on approved lines
    @api.depends('line_ids.state')
    def _compute_progress(self):
        for request in self:
            total = len(request.line_ids)
            completed = len(request.line_ids.filtered(lambda l: l.state == 'approved'))
            request.total_items = total
            request.completed_items = completed
            request.progress = (completed / total * 100) if total > 0 else 0

    # Validate that last working date is in the future
    @api.constrains('last_working_date')
    def _check_last_working_date(self):
        for request in self:
            if request.last_working_date and request.last_working_date < fields.Date.today():
                raise ValidationError(_('Last Working Date must be in the future.'))

    # Generate sequence
    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('hr.clearance.request') or _('New')
        return super().create(vals)

    # Generate clearance lines from selected plan
    @api.onchange('plan_id')
    def _onchange_plan_id(self):
        if self.plan_id:
            # Clear existing lines
            self.line_ids = [(5, 0, 0)]
            # Create new lines from plan items
            lines = []
            for item in self.plan_id.item_ids:
                lines.append((0, 0, {
                    'item_id': item.id,
                    'name': item.name,
                    'notes': item.notes,
                    'department_id': item.department_id.id,
                    'user_ids': [(6, 0, item.user_ids.ids)],
                    'item_type': item.item_type,
                    'company_id': item.company_id.id,
                }))
            self.line_ids = lines

    def action_start_clearance(self):
        self.write({'state': 'in_progress'})
        for line in self.line_ids:
            # Create activity for each responsible user
            for user in line.user_ids:
                self.activity_schedule(
                    'mail.mail_activity_data_todo',
                    user_id=user.id,
                    summary=_('Clearance Item: %s') % line.name,
                    note=f'Please review and approve clearance item for employee {self.employee_id.name}'
                )

    def action_complete_clearance(self):
        if self.line_ids.filtered(lambda l: l.state != 'approved'):
            raise ValidationError(_('All items must be approved before completion.'))
        self.write({
            'state': 'done',
            'confirmed_date': fields.Date.today()
        })
        self._update_employee_status()

    def action_cancel_clearance(self):
        self.write({'state': 'cancelled'})
        self._close_all_activities()

    def action_rest_to_draft_clearance(self):
        self.write({'state': 'draft'})
        self._close_all_activities()

    # Close all activities related to the clearance request
    def _close_all_activities(self):
        activities = self.env['mail.activity'].search([
            ('res_model', '=', 'hr.clearance.request'),
            ('res_id', '=', self.id),
            ('state', '!=', 'done')
        ])
        if activities:
            activities.action_done()

    # Update employee contract end date when clearance is completed
    def _update_employee_status(self):
        # Find employee current active contract
        current_contract = self.env['hr.contract'].search([
            ('employee_id', '=', self.employee_id.id),
            ('state', '=', 'open')
        ], limit=1)
        # Set contract end date to last working date
        if current_contract:
            current_contract.write({
                'date_end': self.last_working_date,
            })
