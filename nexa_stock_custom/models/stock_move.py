from odoo import _, fields, models, api


class StockMove(models.Model):
    _inherit = 'stock.move'

    # analytic_distribution = fields.Json(string='Analytic Distribution')
    # analytic_precision = fields.Integer(store=False, default=lambda self: self.env['decimal.precision'].precision_get("Percentage Analytic"))

    # Set analytic distribution from project when product selected
    @api.onchange('product_id')
    def _onchange_product_id_analytic_distribution(self):
        if (self.product_id and self.picking_id and self.picking_id.project_id and self.picking_id.project_id.account_id and not self.analytic_distribution):
            self.analytic_distribution = {str(self.picking_id.project_id.account_id.id): 100.0}

    def _get_dest_account(self, accounts_data):
        account_id = super(StockMove, self)._get_dest_account(accounts_data)
        if self.picking_id and self.picking_id.is_gl and accounts_data['stock_gl']:
            account_id = self.picking_id.gl_account_id.id or accounts_data['stock_gl'].id
        return account_id

    def _get_src_account(self, accounts_data):
        account_id = super(StockMove, self)._get_src_account(accounts_data)
        if self.picking_id and self.picking_id.is_gl and accounts_data['stock_gl']:
            account_id = self.picking_id.gl_account_id.id or accounts_data['stock_gl'].id
        return account_id
