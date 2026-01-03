from odoo import models, fields


class PurchaseOrderType(models.Model):
    _inherit = 'purchase.order.type'

    is_lease_agreement = fields.Boolean(string='Is Lease Agreement', default=False)
