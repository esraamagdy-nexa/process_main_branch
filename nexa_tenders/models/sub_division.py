from odoo import api, fields, models

class SubDivision(models.Model):
    _name = 'sub.division'
    _description = 'Sub Division'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    code = fields.Char(string='Code', required=True, tracking=True)
    name_ar = fields.Char(string='Name (Arabic)', required=True, tracking=True)
    name_en = fields.Char(string='Name (English)', required=True, tracking=True)
    description_ar = fields.Text(string='Description (Arabic)', tracking=True)
    description_en = fields.Text(string='Description (English)', tracking=True)
    master_division_id = fields.Many2one('master.division', string='Master Division', required=True, tracking=True)
    item_ids = fields.One2many('division.item', 'sub_division_id', string='Items')
    display_name = fields.Char(string='Display Name', compute='_compute_display_name', store=False)

    @api.depends('name_ar', 'name_en', 'code')
    def _compute_display_name(self):
        lang = self.env.user.lang or 'en_US'
        is_arabic = lang.startswith('ar_')
        for record in self:
            name = record.name_ar if is_arabic else record.name_en
            record.display_name = f"{name} ({record.code})"