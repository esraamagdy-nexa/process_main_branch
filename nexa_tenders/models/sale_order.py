from odoo import models, fields, api, _
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    tender_id = fields.Many2one('tender', string='Related Tender', readonly=True, copy=False)

    def action_view_tender(self):
        """Open the related tender"""
        self.ensure_one()
        if not self.tender_id:
            raise UserError(_('No tender is linked to this quotation.'))
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Tender',
            'res_model': 'tender',
            'res_id': self.tender_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

