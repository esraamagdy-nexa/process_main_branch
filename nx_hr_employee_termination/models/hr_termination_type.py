from odoo import models, fields


class HrTerminationType(models.Model):
    _name = 'hr.termination.type'
    _description = 'Termination Type'

    name = fields.Char(string='Termination Type', required=True, translate=True)
    code = fields.Char(string='Code')
    active = fields.Boolean(default=True)
    description = fields.Text(string='Description')
