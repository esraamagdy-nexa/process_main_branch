# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, tools, _

class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    def action_payslip_payments(self):
        return {
            'name': 'Journal Entries',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'list,form',
            'domain': ['|', ('narration', '=', self.name), ('line_ids.name', '=', self.number)],
        }

    def payslip_payment_wizard(self):
        return {
            'name': "Payment Payslip",
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'payslip.payment.wizard',
            'view_id': self.env.ref('bi_payslip_payment.view_payslip_payment_form').id,
            'target': 'new',
        }