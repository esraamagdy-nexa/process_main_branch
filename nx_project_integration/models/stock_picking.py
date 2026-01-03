# -*- coding: utf-8 -*-

from odoo import models, fields, api


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    project_id = fields.Many2one(
        'project.project',
        string='Project',
        help="Project associated with this delivery"
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Set default project from related sale order.
        
        Pre-processes vals to set project_id from sale order before creation.
        Note: Analytic distribution on stock moves is handled separately when moves are created.
        """
        for vals in vals_list:
            if not vals.get('project_id') and vals.get('sale_id'):
                sale_order = self.env['sale.order'].browse(vals['sale_id'])
                if sale_order.project_id:
                    vals['project_id'] = sale_order.project_id.id
        return super().create(vals_list)

    @api.onchange('sale_id')
    def _onchange_sale_id(self):
        """Set project from related sale order"""
        if self.sale_id and self.sale_id.project_id:
            self.project_id = self.sale_id.project_id
            self._set_default_analytic_distribution()

    @api.onchange('project_id')
    def _onchange_project_id(self):
        """Set analytic distribution when project changes"""
        if self.project_id:
            self._set_default_analytic_distribution()

    def _set_default_analytic_distribution(self):
        """Set default analytic distribution based on project"""
        if self.project_id and self.project_id.account_id:
            analytic_distribution = {
                str(self.project_id.account_id.id): 100.0
            }
            # Apply to all existing move lines
            for move in self.move_ids_without_package:
                if hasattr(move, 'analytic_distribution') and not move.analytic_distribution:
                    move.analytic_distribution = analytic_distribution
