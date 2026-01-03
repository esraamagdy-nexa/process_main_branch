from odoo import models, fields, api


class ProjectProject(models.Model):
    _inherit = 'project.project'

    purchase_request_count = fields.Integer(string='Purchase Requests', compute='_compute_purchase_request_count')
    purchase_order_count = fields.Integer(string='RFQs/Purchase Orders', compute='_compute_purchase_order_count')
    stock_picking_count = fields.Integer(string='Stock Pickings', compute='_compute_stock_picking_count')

    @api.depends()
    def _compute_purchase_request_count(self):
        for project in self:
            project.purchase_request_count = self.env['purchase.request'].search_count(
                [('project_id', '=', project.id)])

    @api.depends()
    def _compute_purchase_order_count(self):
        for project in self:
            project.purchase_order_count = self.env['purchase.order'].search_count([('project_id', '=', project.id)])

    @api.depends()
    def _compute_stock_picking_count(self):
        for project in self:
            project.stock_picking_count = self.env['stock.picking'].search_count([('project_id', '=', project.id)])

    def action_view_purchase_requests(self):
        return {
            'name': 'Purchase Requests',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.request',
            'view_mode': 'list,form',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id}
        }

    def action_view_purchase_orders(self):
        return {
            'name': 'RFQs/Purchase Orders',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.order',
            'view_mode': 'list,form',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id}
        }

    def action_view_stock_pickings(self):
        return {
            'name': 'Stock Pickings',
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'view_mode': 'list,form',
            'domain': [('project_id', '=', self.id)],
            'context': {'default_project_id': self.id}
        }