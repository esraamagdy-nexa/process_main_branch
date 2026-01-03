# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    # @api.model_create_multi
    # def create(self, vals_list):
    #     """Set default analytic distribution from move's project"""
    #     # Pre-process vals to set analytic_distribution before creation to avoid side effects
    #     for vals in vals_list:
    #         if not vals.get('analytic_distribution') and vals.get('move_id'):
    #             move = self.env['account.move'].browse(vals['move_id'])
    #             if move.project_id and move.project_id.account_id:
    #                 vals['analytic_distribution'] = {
    #                     str(move.project_id.account_id.id): 100.0
    #                 }
    #     return super().create(vals_list)
