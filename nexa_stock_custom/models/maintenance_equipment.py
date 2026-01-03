# from odoo import fields, models, _
#
#
# class MaintenanceEquipment(models.Model):
#     _inherit = "maintenance.equipment"
#
#
#     count_stock_picking = fields.Integer(compute='_compute_count_stock_picking', precompute=True)
#
#
#     def _compute_count_stock_picking(self):
#         for rec in self:
#             count = self.env['stock.picking'].search_count([('equipment_id', '=', rec.id), ('state', '=', 'done')])
#             rec.count_stock_picking = count
#
#     def action_open_stock_picking(self):
#         self.ensure_one()
#         return {
#             'type': 'ir.actions.act_window',
#             'name': 'Stock Pickings',
#             'res_model': 'stock.picking',
#             'view_mode': 'list,form',
#             'domain': [('equipment_id', '=', self.id), ('state', '=', 'done')]
#         }
