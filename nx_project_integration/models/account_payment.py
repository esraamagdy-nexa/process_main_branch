# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    project_id = fields.Many2one(
        'project.project',
        string='Project',
        help="Project associated with this payment (Vendor Bill)"
    )


    @api.onchange('project_id')
    def _onchange_project_id(self):
        """Set analytic distribution when project changes"""
        if self.project_id:
            self._set_default_analytic_distribution()

    def _set_default_analytic_distribution(self):
        """Set default analytic distribution based on project"""
        # account.payment doesn't have analytic_distribution field, only set on journal entry lines
        # This is handled in _prepare_move_line_default_vals
        pass

    @api.onchange('partner_id', 'payment_type')
    def _onchange_partner_id(self):
        """Set project from related invoice for customer payments"""
        if self.payment_type == 'inbound' and self.invoice_ids:
            # Try to get project from related invoice
            for invoice in self.invoice_ids:
                if invoice.project_id:
                    self.project_id = invoice.project_id
                    self._set_default_analytic_distribution()
                    break

    def _prepare_move_line_default_vals(self, write_off_line_vals=None, force_balance=None):
        """Override to set analytic distribution on journal entry lines"""
        move_line_vals = super()._prepare_move_line_default_vals(write_off_line_vals, force_balance)
        
        if self.project_id and self.project_id.account_id:
            analytic_distribution = {
                str(self.project_id.account_id.id): 100.0
            }
            for line_vals in move_line_vals:
                if not line_vals.get('analytic_distribution'):
                    line_vals['analytic_distribution'] = analytic_distribution
        
        return move_line_vals
