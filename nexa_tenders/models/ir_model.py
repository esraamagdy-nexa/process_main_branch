from odoo import api, models, fields, _
from odoo.exceptions import ValidationError


class IrModel(models.Model):
    _inherit = 'ir.model'

    @api.model
    def _is_manual_name(self, name):
        """Allow custom model names to start with 'x_' or 'nx_'."""
        return name.startswith('x_') or name.startswith('nx_')