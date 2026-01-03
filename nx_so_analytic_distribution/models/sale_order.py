from odoo import models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):
        res = super().action_confirm()

        for order in self:
            # Add analytic distribution from SO lines to stock moves
            for picking in order.picking_ids:
                for move in picking.move_ids_without_package:
                    # Find matching sale order line for this stock move
                    so_line = False
                    for line in order.order_line:
                        if (line.product_id == move.product_id and move.sale_line_id and move.sale_line_id == line):
                            so_line = line
                            break

                    # Transfer analytic distribution if SO line has it
                    if so_line and so_line.analytic_distribution:
                        move.analytic_distribution = so_line.analytic_distribution

        return res