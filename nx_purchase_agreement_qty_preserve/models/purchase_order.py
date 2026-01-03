# -*- coding: utf-8 -*-

from odoo import models, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    @api.onchange('requisition_id')
    def _onchange_requisition_id(self):
        """Override to preserve quantities from purchase agreement."""
        res = super(PurchaseOrder, self)._onchange_requisition_id()
        
        if self.requisition_id:
            # Get the agreement lines
            requisition_lines = self.requisition_id.line_ids
            
            # Update order lines with quantities from agreement
            for line in self.order_line:
                # Find matching requisition line
                matching_req_line = requisition_lines.filtered(
                    lambda l: l.product_id == line.product_id
                )
                
                if matching_req_line:
                    # Preserve quantity from agreement
                    line.product_qty = matching_req_line[0].product_qty
                    line.product_uom_qty = matching_req_line[0].product_qty
        
        return res


# class PurchaseOrderLine(models.Model):
#     _inherit = 'purchase.order.line'

#     @api.model
#     def create(self, vals):
#         """Override create to preserve quantity from requisition line."""
#         line = super(PurchaseOrderLine, self).create(vals)
        
#         # If line is created from a requisition and has requisition_line_ids
#         if line.order_id.requisition_id and hasattr(line, 'requisition_line_ids'):
#             for req_line in line.requisition_line_ids:
#                 if req_line.product_qty and line.product_qty == 0:
#                     line.product_qty = req_line.product_qty
#                     line.product_uom_qty = req_line.product_qty
#                     break
        
#         return line

