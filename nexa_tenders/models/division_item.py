from odoo import api, fields, models

class DivisionItem(models.Model):
    _name = 'division.item'
    _description = 'Division Item'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    code = fields.Char(string='Code', required=True, tracking=True)
    name_ar = fields.Char(string='Name (Arabic)', required=True, tracking=True)
    name_en = fields.Char(string='Name (English)', required=True, tracking=True)
    description_ar = fields.Text(string='Description (Arabic)', tracking=True)
    description_en = fields.Text(string='Description (English)', tracking=True)
    summary_ar = fields.Text(string='Summary (Arabic)', tracking=True)
    summary_en = fields.Text(string='Summary (English)', tracking=True)
    product_id = fields.Many2one('product.product', string='Product', required=True, tracking=True)
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure', related='product_id.uom_id', readonly=True)
    sub_division_id = fields.Many2one('sub.division', string='Sub Division', required=True, tracking=True)
    analytical_account_ids = fields.Many2many('account.analytic.account', string='Analytical Accounts', tracking=True)
    display_name = fields.Char(string='Display Name', compute='_compute_display_name', store=False)

    @api.depends('name_ar', 'name_en', 'code')
    def _compute_display_name(self):
        lang = self.env.user.lang or 'en_US'
        is_arabic = lang.startswith('ar_')
        for record in self:
            name = record.name_ar if is_arabic else record.name_en
            record.display_name = f"{name} ({record.code})"