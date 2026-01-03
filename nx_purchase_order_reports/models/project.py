from odoo import models, fields


class Project(models.Model):
    _inherit = 'project.project'

    phone = fields.Char(string='Project Phone', copy=False)
