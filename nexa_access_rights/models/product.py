# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import AccessError


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    @api.model
    def create(self, vals):
        # Check if user has permission to create products
        if not self.env.user.has_group('nexa_access_rights.group_nexa_product_creator'):
            raise AccessError(_("You don't have permission to create products. Please contact your administrator."))
        return super(ProductTemplate, self).create(vals)


class ProductCategory(models.Model):
    _inherit = 'product.category'

    @api.model
    def create(self, vals):
        # Check if user has permission to create product categories
        if not self.env.user.has_group('nexa_access_rights.group_nexa_product_category_creator'):
            raise AccessError(_("You don't have permission to create product categories. Please contact your administrator."))
        return super(ProductCategory, self).create(vals) 