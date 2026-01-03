from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ClearanceLine(models.Model):
    _name = 'hr.clearance.line'
    _description = 'Clearance Line'

    name = fields.Char(string='Item Name', required=True)
    request_id = fields.Many2one(comodel_name='hr.clearance.request', string='Clearance Request', required=True)
    item_id = fields.Many2one(comodel_name='hr.clearance.item', string='Clearance Item')
    department_id = fields.Many2one(comodel_name='hr.department', string='Responsible Department')
    user_ids = fields.Many2many(comodel_name='res.users', string='Responsible Users', required=True)
    item_type = fields.Selection(selection=[
        ('asset_return', 'Asset Return'),
        ('document', 'Document Submission'),
        ('approval', 'General Approval'),
    ], string='Item Type', required=True)
    state = fields.Selection(selection=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], string='Status', default='pending', tracking=True)
    approved_by = fields.Many2one(comodel_name='res.users', string='Approved By', readonly=True)
    approved_date = fields.Datetime(string='Approved Date', readonly=True)
    rejection_reason = fields.Text(string='Rejection Reason')
    notes = fields.Text(string='Notes')
    request_state = fields.Selection(related='request_id.state', string='Request State', store=True)
    company_id = fields.Many2one(comodel_name='res.company', string='Company', default=lambda self: self.env.company,
                                 required=True, readonly=True)

    # Auto Use responsible user with department manager
    @api.onchange('department_id')
    def _onchange_department_id(self):
        if self.department_id and self.department_id.manager_id:
            # Find user linked to department manager
            manager_user = self.env['res.users'].search([
                ('employee_id', '=', self.department_id.manager_id.id)
            ], limit=1)
            if manager_user:
                # Add manager to the list of responsible users
                self.user_ids = [(6, 0, [manager_user.id])]
            else:
                self.user_ids = [(5, 0, 0)]
        else:
            self.user_ids = [(5, 0, 0)]

    @api.constrains('user_ids')
    def _check_user_ids(self):
        for record in self:
            if not record.user_ids:
                raise ValidationError(_('At least one responsible user must be assigned.'))

    # Prevent creating lines when request is not in draft
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'request_id' in vals:
                request = self.env['hr.clearance.request'].browse(vals['request_id'])
                if request.state != 'draft':
                    raise ValidationError(_('You cannot add lines when the request is not in draft state.'))
        return super(ClearanceLine, self).create(vals_list)

    # Prevent delete lines when request is not in draft
    def unlink(self):
        for line in self:
            if line.request_id and line.request_id.state != 'draft':
                raise ValidationError(_('You cannot delete lines when the request is not in draft state.'))
        return super(ClearanceLine, self).unlink()

    def action_approve(self):
        current_user = self.env.user
        if current_user not in self.user_ids:
            raise ValidationError(_('Only assigned users can approve.'))
        self.write({
            'state': 'approved',
            'approved_by': self.env.user.id,
            'approved_date': fields.Datetime.now(),
        })
        if self.item_type == 'asset_return':
            self._unassign_employee_assets()
        self._close_clearance_activity()

    def action_reject(self):
        current_user = self.env.user
        if current_user not in self.user_ids:
            raise ValidationError(_('Only assigned users can reject.'))
        if not self.rejection_reason:
            raise ValidationError(_('Rejection reason is required.'))
        self.write({'state': 'rejected'})
        self._close_clearance_activity()

    # Close activities related to this clearance line
    def _close_clearance_activity(self):
        activities = self.env['mail.activity'].search([
            ('res_model', '=', 'hr.clearance.request'),
            ('res_id', '=', self.request_id.id),
            ('user_id', 'in', self.user_ids.ids),
            ('summary', 'ilike', f'Clearance Item: {self.name}'),
            ('state', '!=', 'done')
        ])
        if activities:
            activities.action_done()

    # Unassign all assets from the departing employee and create transfer records
    def _unassign_employee_assets(self):
        # Find all assets assigned to the employee
        employee_assets = self.env['account.asset'].search([
            ('employee_id', '=', self.request_id.employee_id.id),
            ('state', '!=', 'model'),
        ])

        for asset in employee_assets:
            # Create transfer record
            transfer_vals = {
                'asset_id': asset.id,
                'from_employee_id': asset.employee_id.id,
                'from_type': 'employee',
                'to_type': 'unassigned',
                'transfer_date': fields.Date.today(),
                'reason': f'Employee clearance: {self.request_id.name}',
                'notes': f'Asset returned during employee clearance process',
            }
            self.env['nexa.asset.transfer'].create(transfer_vals)

            # Update asset to unassigned
            asset.write({
                'assigned_to_type': 'unassigned',
                'employee_id': False,
                'assigned_date': fields.Date.today(),
            })
