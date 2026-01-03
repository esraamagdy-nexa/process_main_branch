from odoo import fields, models, _, api, Command
from odoo.exceptions import UserError, ValidationError


class StockPickingType(models.Model):
    _inherit = "stock.picking.type"


    is_spare_parts = fields.Boolean('Spare Parts?')
    is_gl = fields.Boolean('Use GL Account?')

