from odoo import fields, models, _, api, Command
from odoo.exceptions import UserError, ValidationError


class ProductTemplate(models.Model):
    _inherit = "product.template"


    def _get_product_accounts(self):
        accounts = super(ProductTemplate, self)._get_product_accounts()
        accounts.update({
            'stock_gl': self.categ_id.property_stock_account_gl_categ_id,
        })
        return accounts
