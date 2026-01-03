from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class AccountAsset(models.Model):
    _inherit = 'account.asset'

    # Asset Tracking Fields
    barcode = fields.Char(string='Barcode', copy=False, readonly=True)
    serial_number = fields.Char(string='Serial Number', tracking=True)
    
    # Assignment Fields
    assigned_to_type = fields.Selection([
        ('employee', 'Employee'),
        ('department', 'Department'),
        ('unassigned', 'Unassigned')
    ], string='Assigned To Type', default='unassigned', tracking=True)
    
    employee_id = fields.Many2one('hr.employee', string='Assigned Employee', tracking=True)
    department_id = fields.Many2one('hr.department', string='Assigned Department', tracking=True)
    assigned_date = fields.Date(string='Assigned Date', tracking=True)
    
    # Transfer History
    transfer_ids = fields.One2many('nexa.asset.transfer', 'asset_id', string='Transfer History')
    
    # Computed Fields
    current_assignee = fields.Char(string='Current Assignee', compute='_compute_current_assignee', store=True)
    last_transfer_date = fields.Date(string='Last Transfer Date', compute='_compute_last_transfer_date', store=True)
    
    _sql_constraints = [
        ('unique_barcode', 'unique(barcode)', 'Barcode must be unique!'),
    ]

    @api.depends('assigned_to_type', 'employee_id', 'department_id')
    def _compute_current_assignee(self):
        for asset in self:
            if asset.assigned_to_type == 'employee' and asset.employee_id:
                asset.current_assignee = asset.employee_id.name
            elif asset.assigned_to_type == 'department' and asset.department_id:
                asset.current_assignee = asset.department_id.name
            else:
                asset.current_assignee = 'Unassigned'

    @api.depends('transfer_ids.transfer_date')
    def _compute_last_transfer_date(self):
        for asset in self:
            last_transfer = asset.transfer_ids.sorted('transfer_date', reverse=True)[:1]
            asset.last_transfer_date = last_transfer.transfer_date if last_transfer else False

    @api.model
    def create(self, vals):
        if not vals.get('barcode'):
            vals['barcode'] = self.env['ir.sequence'].next_by_code('nexa.asset.barcode')
        return super().create(vals)

    def action_transfer(self):
        return {
            'name': _('Transfer Asset'),
            'type': 'ir.actions.act_window',
            'res_model': 'nexa.asset.transfer.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_asset_id': self.id}
        }

    def action_print_label(self):
        return {
            'name': _('Print Asset Labels'),
            'type': 'ir.actions.act_window',
            'res_model': 'nexa.asset.label.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_asset_ids': [(6, 0, [self.id])]},
        }

    def action_print_label_direct(self):
        """Direct print label action similar to HR employee badge printing"""
        self.ensure_one()
        if not self.barcode:
            raise ValidationError(_('Asset must have a barcode to print label.'))
        return self.env.ref('nexa_asset_tracking.action_asset_label_report').report_action(self)

    def action_mass_print_labels(self):
        return {
            'name': _('Print Asset Labels'),
            'type': 'ir.actions.act_window',
            'res_model': 'nexa.asset.label.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_asset_ids': [(6, 0, self.ids)]},
        }

    def action_print_transfer_history(self):
        return self.env.ref('nexa_asset_tracking.action_asset_transfer_history_report').report_action(self)

    def action_generate_barcode(self):
        """Generate barcode for assets that don't have one"""
        for asset in self:
            if not asset.barcode:
                asset.barcode = self.env['ir.sequence'].next_by_code('nexa.asset.barcode')
        return True

    @api.constrains('assigned_to_type', 'employee_id', 'department_id')
    def _check_assignment(self):
        for asset in self:
            if asset.assigned_to_type == 'employee' and not asset.employee_id:
                raise ValidationError(_('Employee must be selected when assigned to employee.'))
            elif asset.assigned_to_type == 'department' and not asset.department_id:
                raise ValidationError(_('Department must be selected when assigned to department.'))
            elif asset.assigned_to_type == 'unassigned' and (asset.employee_id or asset.department_id):
                raise ValidationError(_('Employee/Department should not be selected when unassigned.'))

    def name_get(self):
        result = []
        for asset in self:
            name = asset.name
            if asset.serial_number:
                name += f" (SN: {asset.serial_number})"
            result.append((asset.id, name))
        return result 