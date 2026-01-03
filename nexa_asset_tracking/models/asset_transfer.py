from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime


class AssetTransfer(models.Model):
    _name = 'nexa.asset.transfer'
    _description = 'Asset Transfer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'transfer_date desc'

    name = fields.Char(string='Transfer Reference', required=True, copy=False, 
                      readonly=True, default=lambda self: _('New'))
    asset_id = fields.Many2one('account.asset', string='Asset', required=True, tracking=True)
    
    # From Assignment
    from_employee_id = fields.Many2one('hr.employee', string='From Employee', tracking=True)
    from_department_id = fields.Many2one('hr.department', string='From Department', tracking=True)
    from_type = fields.Selection([
        ('employee', 'Employee'),
        ('department', 'Department'),
        ('unassigned', 'Unassigned')
    ], string='From Type', tracking=True)
    
    # To Assignment
    to_employee_id = fields.Many2one('hr.employee', string='To Employee', tracking=True)
    to_department_id = fields.Many2one('hr.department', string='To Department', tracking=True)
    to_type = fields.Selection([
        ('employee', 'Employee'),
        ('department', 'Department'),
        ('unassigned', 'Unassigned')
    ], string='To Type', tracking=True)
    
    # Transfer Details
    transfer_date = fields.Date(string='Transfer Date', required=True, default=fields.Date.today, tracking=True)
    reason = fields.Text(string='Transfer Reason', tracking=True)
    notes = fields.Text(string='Notes')
    
    # User tracking
    transferred_by = fields.Many2one('res.users', string='Transferred By', 
                                   default=lambda self: self.env.user, readonly=True, tracking=True)
    
    # Company
    company_id = fields.Many2one('res.company', string='Company', 
                               default=lambda self: self.env.company, required=True)

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('nexa.asset.transfer') or _('New')
        return super().create(vals)

    def name_get(self):
        result = []
        for transfer in self:
            name = f"{transfer.asset_id.name} - {transfer.transfer_date}"
            if transfer.to_employee_id:
                name += f" → {transfer.to_employee_id.name}"
            elif transfer.to_department_id:
                name += f" → {transfer.to_department_id.name}"
            result.append((transfer.id, name))
        return result


class AssetTransferWizard(models.TransientModel):
    _name = 'nexa.asset.transfer.wizard'
    _description = 'Asset Transfer Wizard'

    asset_id = fields.Many2one('account.asset', string='Asset', required=True)
    
    # Current assignment (readonly)
    current_assignee = fields.Char(string='Current Assignee', readonly=True)
    current_type = fields.Selection([
        ('employee', 'Employee'),
        ('department', 'Department'),
        ('unassigned', 'Unassigned')
    ], string='Current Type', readonly=True)
    old_assigned_date = fields.Date(string='Old Assign Date', readonly=True)
    
    # New assignment
    assign_to_type = fields.Selection([
        ('employee', 'Employee'),
        ('department', 'Department'),
        ('unassigned', 'Unassigned')
    ], string='Assign To', required=True)
    
    employee_id = fields.Many2one('hr.employee', string='Employee')
    department_id = fields.Many2one('hr.department', string='Department')
    
    # Transfer details
    transfer_date = fields.Date(string='Transfer Date', required=True, default=fields.Date.today)
    reason = fields.Text(string='Transfer Reason')
    notes = fields.Text(string='Notes')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get('default_asset_id'):
            asset = self.env['account.asset'].browse(self.env.context['default_asset_id'])
            res.update({
                'current_assignee': asset.current_assignee,
                'current_type': asset.assigned_to_type,
                'old_assigned_date': asset.assigned_date,
            })
        return res

    @api.onchange('assign_to_type')
    def _onchange_assign_to_type(self):
        if self.assign_to_type != 'employee':
            self.employee_id = False
        if self.assign_to_type != 'department':
            self.department_id = False

    def action_transfer(self):
        self.ensure_one()
        
        # Validate assignment
        if self.assign_to_type == 'employee' and not self.employee_id:
            raise ValidationError(_('Please select an employee.'))
        elif self.assign_to_type == 'department' and not self.department_id:
            raise ValidationError(_('Please select a department.'))
        
        # Validate transfer date is greater than old assigned date
        if self.old_assigned_date and self.transfer_date and self.transfer_date <= self.old_assigned_date:
            raise ValidationError(_(
                'Assigned Date must be greater than the previous Assigned Date (%s).'
            ) % (self.old_assigned_date,))
        
        # Create transfer record
        transfer_vals = {
            'asset_id': self.asset_id.id,
            'from_employee_id': self.asset_id.employee_id.id if self.asset_id.assigned_to_type == 'employee' else False,
            'from_department_id': self.asset_id.department_id.id if self.asset_id.assigned_to_type == 'department' else False,
            'from_type': self.asset_id.assigned_to_type,
            'to_employee_id': self.employee_id.id if self.assign_to_type == 'employee' else False,
            'to_department_id': self.department_id.id if self.assign_to_type == 'department' else False,
            'to_type': self.assign_to_type,
            'transfer_date': self.transfer_date,
            'reason': self.reason,
            'notes': self.notes,
        }
        
        transfer = self.env['nexa.asset.transfer'].create(transfer_vals)
        
        # Update asset assignment
        asset_vals = {
            'assigned_to_type': self.assign_to_type,
            'employee_id': self.employee_id.id if self.assign_to_type == 'employee' else False,
            'department_id': self.department_id.id if self.assign_to_type == 'department' else False,
            'assigned_date': self.transfer_date,
        }
        self.asset_id.write(asset_vals)
        
        # Return client action to display notification and close wizard
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Success'),
                'message': _('Asset transferred successfully.'),
                'type': 'success',
                'sticky': False,
                'next': {
                    'type': 'ir.actions.act_window_close',
                }
            }
        } 