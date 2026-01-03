from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class Project(models.Model):
    _inherit = 'project.project'

    code = fields.Char(
        string='Project Code',
        required=False,
        copy=False,
        default='',
        help='Unique code for the project. Leave empty for auto-generation.'
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Override create method to generate code using sequence"""
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code('project.project.code') or ''
        return super().create(vals_list)

    @api.constrains('code')
    def _check_code_unique(self):
        """Ensure code is unique across all projects"""
        for record in self:
            if record.code:
                duplicate = self.search([
                    ('code', '=', record.code),
                    ('id', '!=', record.id)
                ])
                if duplicate:
                    raise ValidationError(_('Project code must be unique. Code "%s" already exists.') % record.code)

    def write(self, vals):
        """Override write method to handle code changes"""
        if 'code' in vals and vals['code']:
            # Check if the new code is unique
            for record in self:
                new_code = vals['code']
                duplicate = self.search([
                    ('code', '=', new_code),
                    ('id', '!=', record.id)
                ])
                if duplicate:
                    raise ValidationError(_('Project code must be unique. Code "%s" already exists.') % new_code)
        return super().write(vals) 