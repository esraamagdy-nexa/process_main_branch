from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    is_tender_invoice = fields.Boolean(
        string='Is Tender Invoice',
        compute='_compute_is_tender_invoice',
        store=True,
        help="True if this invoice comes from a sale order created from a tender"
    )

    @api.depends('invoice_line_ids.sale_line_ids.order_id.tender_id')
    def _compute_is_tender_invoice(self):
        """Check if invoice comes from a tender-based sale order"""
        for move in self:
            move.is_tender_invoice = bool(
                move.invoice_line_ids and
                move.invoice_line_ids.sale_line_ids and
                move.invoice_line_ids.sale_line_ids.mapped('order_id.tender_id')
            )

