from odoo import fields, models, _, api, Command
from odoo.exceptions import UserError, ValidationError


class ProductCategory(models.Model):
    _inherit = "product.category"


    property_stock_account_gl_categ_id = fields.Many2one('account.account', string='Stock GL Account', company_dependent=True, check_company=True)
