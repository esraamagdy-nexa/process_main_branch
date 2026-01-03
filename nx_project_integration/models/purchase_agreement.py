# -*- coding: utf-8 -*-

from odoo import models, fields, api


class PurchaseRequisition(models.Model):
    _inherit = 'purchase.requisition'

    project_id = fields.Many2one(
        'project.project',
        string='Project',
        help="Project associated with this purchase agreement"
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Set default project and analytic distribution.
        
        Pre-processes vals to set analytic_distribution on agreement lines before creation.
        """
        for vals in vals_list:
            if vals.get('project_id') and vals.get('line_ids'):
                project = self.env['project.project'].browse(vals['project_id'])
                if project.account_id:
                    analytic_distribution = {str(project.account_id.id): 100.0}
                    for line_cmd in vals['line_ids']:
                        # Command format: (0, 0, vals_dict) for create
                        if isinstance(line_cmd, (list, tuple)) and len(line_cmd) >= 3 and line_cmd[0] == 0:
                            line_vals = line_cmd[2]
                            if isinstance(line_vals, dict) and not line_vals.get('analytic_distribution'):
                                line_vals['analytic_distribution'] = analytic_distribution
        return super().create(vals_list)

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
            # Set on agreement lines only (purchase.requisition doesn't have analytic_distribution field)
            for line in self.line_ids:
                if not line.analytic_distribution:
                    line.analytic_distribution = analytic_distribution

