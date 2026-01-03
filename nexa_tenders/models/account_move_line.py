from odoo import models, fields, api, _


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    previous_quantity = fields.Float(
        string='Previous Quantity',
        compute='_compute_tender_quantities',
        store=True,
        digits='Product Unit of Measure',
        help="Previously delivered quantity from the sale order line (delivered qty - current invoice qty)"
    )
    remaining_quantity = fields.Float(
        string='Remaining Quantity',
        compute='_compute_tender_quantities',
        store=True,
        digits='Product Unit of Measure',
        help="Remaining quantity to be delivered from the sale order line (total ordered - delivered qty)"
    )
    is_tender_invoice = fields.Boolean(
        string='Is Tender Invoice',
        compute='_compute_is_tender_invoice',
        store=True,
        help="True if this invoice line comes from a sale order created from a tender"
    )

    @api.depends('sale_line_ids.order_id.tender_id')
    def _compute_is_tender_invoice(self):
        """Check if invoice comes from a tender-based sale order"""
        for line in self:
            line.is_tender_invoice = bool(
                line.sale_line_ids and
                line.sale_line_ids.mapped('order_id.tender_id')
            )

    @api.depends('sale_line_ids', 'quantity', 'sale_line_ids.product_uom_qty', 'sale_line_ids.qty_delivered', 'move_id.state')
    def _compute_tender_quantities(self):
        """Compute previous and remaining quantities for tender invoices"""
        for line in self:
            if not line.is_tender_invoice or not line.sale_line_ids:
                line.previous_quantity = 0.0
                line.remaining_quantity = 0.0
                continue

            # Get the sale order line (should be one for invoice lines from sale orders)
            sale_line = line.sale_line_ids[0] if line.sale_line_ids else False
            
            if not sale_line:
                line.previous_quantity = 0.0
                line.remaining_quantity = 0.0
                continue

            # Get all invoice lines from this sale order line that are posted (excluding current line)
            posted_invoice_lines = sale_line.invoice_lines.filtered(
                lambda l: l.move_id.state == 'posted' and l.id != line.id
            )
            
            # Calculate previous quantity based on delivered quantity (qty_delivered from sale order line)
            # Previous quantity is the delivered quantity minus the current invoice quantity
            delivered_qty = sale_line.qty_delivered
            current_qty = line.quantity
            # Previous quantity = delivered quantity - current invoice quantity
            line.previous_quantity = max(0.0, delivered_qty - current_qty)

            # Calculate remaining quantity (total order quantity - delivered quantity)
            total_ordered = sale_line.product_uom_qty
            line.remaining_quantity = max(0.0, total_ordered - delivered_qty)

