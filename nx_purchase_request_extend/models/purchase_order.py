from odoo import models, fields, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    # Add project_id when creating stock pickings from purchase orders
    def _prepare_picking(self):
        res = super()._prepare_picking()
        if self.project_id:
            res['project_id'] = self.project_id.id
        return res

    # Add project and analytic distribution from PO lines to stock moves when confirming
    def button_confirm(self):
        res = super().button_confirm()

        for order in self:
            if order.project_id:
                pickings = order.picking_ids.filtered(lambda p: not p.project_id)
                if pickings:
                    pickings.write({'project_id': order.project_id.id})

            # Add analytic distribution from PO lines to stock moves
            for picking in order.picking_ids:
                for move in picking.move_ids_without_package:
                    # Find matching purchase order line for this stock move
                    po_line = False
                    for line in order.order_line:
                        if (line.product_id == move.product_id and
                                move.purchase_line_id and move.purchase_line_id == line):
                            po_line = line
                            break

                    # Transfer analytic distribution if PO line actually has it
                    if po_line and po_line.analytic_distribution: move.analytic_distribution = po_line.analytic_distribution

        return res

    purchase_request_count = fields.Integer(string="Purchase Request Count", compute="_compute_purchase_request_count")
    purchase_request_line_count = fields.Integer(string="Purchase Request Line Count",
                                                 compute="_compute_purchase_request_line_count")

    @api.depends('name')
    def _compute_purchase_request_count(self):
        for po in self:
            purchase_requests = po.order_line.purchase_request_lines.request_id
            po.purchase_request_count = len(purchase_requests)

    @api.depends('name')
    def _compute_purchase_request_line_count(self):
        for po in self:
            purchase_request_lines = po.order_line.purchase_request_lines
            po.purchase_request_line_count = len(purchase_request_lines)

    # Smart button for purchase requests
    def action_view_purchase_requests(self):
        self.ensure_one()
        purchase_requests = self.order_line.purchase_request_lines.request_id
        return {
            'type': 'ir.actions.act_window',
            'name': 'Related Purchase Requests',
            'res_model': 'purchase.request',
            'view_mode': 'list,form',
            'domain': [('id', 'in', purchase_requests.ids)],
            'context': {'default_company_id': self.company_id.id},
            'target': 'current',
        }

    # Smart button for purchase request lines
    def action_view_purchase_request_lines(self):
        self.ensure_one()
        purchase_request_lines = self.order_line.purchase_request_lines
        return {
            'type': 'ir.actions.act_window',
            'name': 'Related Purchase Request Lines',
            'res_model': 'purchase.request.line',
            'view_mode': 'list,form',
            'domain': [('id', 'in', purchase_request_lines.ids)],
            'context': {'default_company_id': self.company_id.id},
            'target': 'current',
        }
