from odoo import models, fields, api, _


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    def action_create_invoice(self):
        result = super().action_create_invoice()

        # Handle single invoice
        if result.get('res_id'):
            move = self.env['account.move'].browse(result['res_id'])
            self._copy_attachments_to_invoice(move)

        # Handle multiple invoices
        elif result.get('domain'):
            moves = self.env['account.move'].search(result['domain'])
            for move in moves:
                self._copy_attachments_to_invoice(move)

        return result

    # Copy attachments from purchase order to invoice
    def _copy_attachments_to_invoice(self, move):
        purchase_orders = move.line_ids.purchase_line_id.order_id

        for order in purchase_orders:
            attachments = self.env['ir.attachment'].search([
                ('res_model', '=', 'purchase.order'),
                ('res_id', '=', order.id)
            ])
            if attachments:
                for attachment in attachments:
                    attachment.copy({
                        'res_model': 'account.move',
                        'res_id': move.id
                    })
                move.message_post(body=f'Attachments from Purchase Order: {order.name}', attachment_ids=attachments.ids)
