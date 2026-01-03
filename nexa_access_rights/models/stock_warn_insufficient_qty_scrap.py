# -*- coding: utf-8 -*-

from odoo import models


class StockWarnInsufficientQtyScrap(models.TransientModel):
    _inherit = 'stock.warn.insufficient.qty.scrap'

    def action_done(self):
        # On confirmation of the insufficient qty wizard, mark approval activities as done
        # for the related scrap, then proceed with the original behavior.
        self.ensure_one()
        scrap = self.scrap_id
        if scrap and hasattr(scrap, '_complete_scrap_approval_activities'):
            scrap._complete_scrap_approval_activities()
        return super(StockWarnInsufficientQtyScrap, self).action_done()
