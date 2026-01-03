from odoo import models, api, _
from odoo.exceptions import AccessError


class StockReturnPicking(models.TransientModel):
    _inherit = 'stock.return.picking'

    @api.model
    def default_get(self, fields):
        if not self.env.user.has_group('nexa_stock_custom.group_stock_return_user'):
            raise AccessError(_('You are not allowed to return.'))

        return super(StockReturnPicking, self).default_get(fields)
