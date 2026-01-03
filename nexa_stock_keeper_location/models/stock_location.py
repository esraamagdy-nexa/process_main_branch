from odoo import fields, models


class StockLocation(models.Model):
    _inherit = "stock.location"

    stock_keeper_ids = fields.Many2many(
        'res.users',
        string='Stock Keepers',
        help='Users who are authorized to validate Internal Transfers to this location'
    ) 