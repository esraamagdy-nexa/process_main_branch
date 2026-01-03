# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    project_id = fields.Many2one(
        'project.project',
        string='Project',
        help="Project associated with this invoice"
    )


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
            # Set on move lines (account.move doesn't have analytic_distribution field)
            # For invoices, use invoice_line_ids; for journal entries, use line_ids
            lines = self.invoice_line_ids if self.move_type in ['out_invoice', 'out_refund', 'in_invoice', 'in_refund'] else self.line_ids
            for line in lines:
                if not line.analytic_distribution:
                    line.analytic_distribution = analytic_distribution

    @api.onchange('partner_id', 'move_type')
    def _onchange_partner_id(self):
        """Set project from related sale order for customer invoices or purchase order for vendor bills"""
        super()._onchange_partner_id()
        if self.move_type in ['out_invoice', 'out_refund'] and self.invoice_origin:
            # Try to get project from related sale order
            sale_orders = self.env['sale.order'].search([
                ('name', '=', self.invoice_origin)
            ])
            if sale_orders and sale_orders[0].project_id:
                self.project_id = sale_orders[0].project_id
                self._set_default_analytic_distribution()
        elif self.move_type in ['in_invoice', 'in_refund'] and self.invoice_origin:
            # Try to get project from related purchase order for vendor bills
            purchase_orders = self.env['purchase.order'].search([
                ('name', '=', self.invoice_origin)
            ])
            if purchase_orders and purchase_orders[0].project_id:
                self.project_id = purchase_orders[0].project_id
                self._set_default_analytic_distribution()
