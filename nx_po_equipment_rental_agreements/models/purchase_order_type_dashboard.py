from odoo import api, fields, models


class PurchaseOrderType(models.Model):
    _inherit = "purchase.order.type"

    invoice_status_rental_po_count = fields.Integer(string="Rental", compute="_compute_po_counts")

    @api.depends("purchase_order_ids", "purchase_order_ids.state", "purchase_order_ids.invoice_status", "purchase_order_ids.is_lease_agreement", )
    def _compute_po_counts(self):
        super()._compute_po_counts()

        po_states = ("purchase", "done")
        PurchaseOrder = self.env["purchase.order"]
        fetch_data = PurchaseOrder.read_group(
            [("order_type", "in", self.ids)],
            ["order_type", "state", "invoice_status"],
            ["order_type", "state", "invoice_status"],
            lazy=False,
        )
        result = [
            [
                data["order_type"][0],
                data["state"],
                data["invoice_status"],
                data["__count"],
            ]
            for data in fetch_data
        ]

        for order in self:
            order.invoice_status_rental_po_count = sum(
                r[3] for r in result if r[0] == order.id and r[1] in po_states and r[2] == "rental"
            )
