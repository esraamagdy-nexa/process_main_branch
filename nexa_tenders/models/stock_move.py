# -*- coding: utf-8 -*-

from odoo import models, fields, api


class StockMove(models.Model):
    _inherit = 'stock.move'

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set analytic distribution when moves are created for tender-related pickings"""
        moves = super().create(vals_list)
        # Update analytic distribution for moves that belong to pickings from tender quotations
        for move in moves:
            if move.picking_id and move.picking_id.sale_id and move.picking_id.sale_id.tender_id:
                if move.picking_id.project_id:
                    # Use project._get_analytic_distribution() to get the correct distribution
                    analytic_distribution = move.picking_id.project_id._get_analytic_distribution()
                    if analytic_distribution and hasattr(move, 'analytic_distribution'):
                        move.analytic_distribution = analytic_distribution
        return moves

    def write(self, vals):
        """Override write to update analytic distribution when picking_id is set for tender-related moves"""
        result = super().write(vals)
        # Update if picking_id is set and it's from a tender quotation
        if 'picking_id' in vals:
            for move in self:
                if move.picking_id and move.picking_id.sale_id and move.picking_id.sale_id.tender_id:
                    if move.picking_id.project_id:
                        analytic_distribution = move.picking_id.project_id._get_analytic_distribution()
                        if analytic_distribution and hasattr(move, 'analytic_distribution'):
                            move.analytic_distribution = analytic_distribution
        return result

