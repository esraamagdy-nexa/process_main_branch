from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ClearancePlan(models.Model):
    _name = 'hr.clearance.plan'
    _description = 'Employee Clearance Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Plan Name', required=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(default=True)
    item_ids = fields.One2many(comodel_name='hr.clearance.item', inverse_name='plan_id', string='Clearance Items')
    company_id = fields.Many2one(comodel_name='res.company', string='Company', default=lambda self: self.env.company,
                                 required=True, readonly=True)


class ClearanceItem(models.Model):
    _name = 'hr.clearance.item'
    _description = 'Clearance Item'

    name = fields.Char(string='Item Name', required=True)
    notes = fields.Text(string='Notes')
    plan_id = fields.Many2one(comodel_name='hr.clearance.plan', string='Clearance Plan', required=True)
    department_id = fields.Many2one(comodel_name='hr.department', string='Responsible Department')
    user_ids = fields.Many2many(comodel_name='res.users', string='Responsible Users', required=True)
    item_type = fields.Selection(selection=[
        ('asset_return', 'Asset Return'),
        ('document', 'Document Submission'),
        ('approval', 'General Approval'),
    ], string='Item Type', required=True, default='approval')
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
