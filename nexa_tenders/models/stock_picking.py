# -*- coding: utf-8 -*-

from odoo import models, fields, api


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def _is_from_tender_quotation(self):
        """Check if this picking is from a sale order created from a tender"""
        return bool(self.sale_id and self.sale_id.tender_id)

    def _update_moves_analytic_distribution_from_project(self):
        """Update analytic distribution on all stock moves based on project"""
        if self.project_id and self._is_from_tender_quotation():
            # Use project._get_analytic_distribution() to get the correct distribution
            # This ensures compatibility with multiple analytic plans and gets the same
            # distribution that project_stock_account module uses
            analytic_distribution = self.project_id._get_analytic_distribution()
            if analytic_distribution:
                # Apply to all existing move lines
                for move in self.move_ids_without_package:
                    if hasattr(move, 'analytic_distribution'):
                        move.analytic_distribution = analytic_distribution

    def write(self, vals):
        """Override write to update analytic distribution when project_id or sale_id is set for tender-related pickings"""
        result = super().write(vals)
        # Update if project_id is set or if sale_id is set (which might link to a tender)
        if ('project_id' in vals or 'sale_id' in vals) and self._is_from_tender_quotation():
            self._update_moves_analytic_distribution_from_project()
        return result

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set analytic distribution on moves when picking is created with project from tender"""
        pickings = super().create(vals_list)
        # Update analytic distribution for pickings that are from tender quotations
        # We need to check after creation because sale_id might be set during creation
        for picking in pickings:
            if picking._is_from_tender_quotation() and picking.project_id:
                picking._update_moves_analytic_distribution_from_project()
        return pickings

