from odoo import fields, models


class ProductCategory(models.Model):
    _inherit = "product.category"

    category_ref = fields.Char(string='Category Reference')
