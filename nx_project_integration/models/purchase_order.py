# -*- coding: utf-8 -*-

from odoo import models, fields, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    @api.model_create_multi
    def create(self, vals_list):
        """Set default project and analytic distribution from purchase agreement.
        
        Pre-processes vals to set analytic_distribution on order lines before creation.
        """
        for vals in vals_list:
            if vals.get('project_id') and vals.get('order_line'):
                project = self.env['project.project'].browse(vals['project_id'])
                if project.account_id:
                    analytic_distribution = {str(project.account_id.id): 100.0}
                    for line_cmd in vals['order_line']:
                        # Command format: (0, 0, vals_dict) for create
                        if isinstance(line_cmd, (list, tuple)) and len(line_cmd) >= 3 and line_cmd[0] == 0:
                            line_vals = line_cmd[2]
                            if isinstance(line_vals, dict) and not line_vals.get('analytic_distribution'):
                                line_vals['analytic_distribution'] = analytic_distribution
        return super().create(vals_list)

    @api.onchange('requisition_id')
    def _onchange_requisition_id(self):
        """Set project from purchase requisition or purchase agreement"""
        res = super()._onchange_requisition_id()
        if self.requisition_id:
            # Check if it's a purchase.requisition with project_id
            if hasattr(self.requisition_id, 'project_id') and self.requisition_id.project_id:
                self.project_id = self.requisition_id.project_id
                self._set_default_analytic_distribution()
        return res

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
            # Also set on order lines
            for line in self.order_line:
                if not line.analytic_distribution:
                    line.analytic_distribution = analytic_distribution

    def _prepare_invoice(self):
        """Override to pass project to vendor bill"""
        invoice_vals = super()._prepare_invoice()
        if self.project_id:
            invoice_vals['project_id'] = self.project_id.id
        return invoice_vals

