from odoo import _, api, fields, models


class PurchaseRequestLine(models.Model):
    _inherit = "purchase.request.line"

    unit_estimated_cost = fields.Float(string="Unit Estimated Cost")

    estimated_cost = fields.Monetary(
        currency_field="currency_id",
        compute="_compute_estimated_cost",
        store=True,
        help="Estimated cost of Purchase Request Line, not propagated to PO.",
    )

    @api.depends('product_qty', 'unit_estimated_cost')
    def _compute_estimated_cost(self):
        for record in self:
            record.estimated_cost = record.product_qty * record.unit_estimated_cost

    # Set analytic distribution from project when product selected
    @api.onchange('product_id')
    def onchange_product_id(self):
        res = super().onchange_product_id()

        if self.product_id and self.request_id and self.request_id.project_id and self.request_id.project_id.account_id:
            self.analytic_distribution = {str(self.request_id.project_id.account_id.id): 100.0}

        return res
