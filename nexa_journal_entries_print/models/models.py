# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ResCompany(models.Model):
    _inherit = 'res.company'

    allow_print_all_entries = fields.Boolean(string="Allow Printing All Entries", default=False)


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    allow_print_all_entries = fields.Boolean(related='company_id.allow_print_all_entries',
                                             string="Allow Printing All Entries", readonly=False)


class AccountMove(models.Model):
    _inherit = "account.move"

    def _get_report_journal_entries(self):
        for move in self:
            if not move.company_id.allow_print_all_entries:
                if move.is_invoice():
                    raise UserError(_("Only Journal Entries could be printed."))
        return 'Journal Entry - %s' % self.name
