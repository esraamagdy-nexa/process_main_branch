from odoo import fields, models, _, api, Command
from odoo.exceptions import UserError, ValidationError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    is_gl = fields.Boolean('Use GL Account?')
    gl_account_id = fields.Many2one('account.account', string='GL Account')
    hide_is_gl = fields.Boolean('Hide GL Account?', compute='get_hide_is_gl', precompute=True)

    fixed_asset_id = fields.Many2one('account.asset', string='Fixed Asset', tracking=True)
    # equipment_id = fields.Many2one('maintenance.equipment', string='Equipment', tracking=True)
    is_spare_parts = fields.Boolean('Is Spare Parts?', compute='get_is_spare_parts', precompute=True)
    project_id = fields.Many2one(
        comodel_name='project.project',
        string='Project',
        domain="['|', ('company_id', '=', False), ('company_id', '=?', company_id)]",
        tracking=True
    )

    # Update analytic distribution on all lines when project changes
    @api.onchange('project_id')
    def _onchange_project_id_analytic_distribution(self):
        if self.project_id and self.project_id.account_id:
            # Create analytic distribution with 100% allocation to project's analytic account
            analytic_distribution = {str(self.project_id.account_id.id): 100.0}
            # Apply to all existing move lines
            for move in self.move_ids_without_package:
                if hasattr(move, 'analytic_distribution'):
                    move.analytic_distribution = analytic_distribution
        elif not self.project_id:
            # Clear when no project selected
            for move in self.move_ids_without_package:
                if hasattr(move, 'analytic_distribution'):
                    move.analytic_distribution = {}

    @api.onchange('picking_type_id')
    def _onchange_picking_type_id_is_gl(self):
        if self.picking_type_id and self.picking_type_id.is_gl:
            self.is_gl = True
        elif self.picking_type_id and not self.picking_type_id.is_gl:
            self.is_gl = False

    @api.depends('picking_type_code', 'purchase_id', 'sale_id')
    def get_hide_is_gl(self):
        for rec in self:
            res = False
            if rec.picking_type_code == 'internal' or rec.purchase_id or rec.sale_id:
                res = True
                rec.is_gl = False
            rec.hide_is_gl = res
            return res

    @api.depends('picking_type_id', 'picking_type_id.is_spare_parts')
    def get_is_spare_parts(self):
        for rec in self:
            res = False
            if rec.picking_type_id and rec.picking_type_id.is_spare_parts:
                res = True
            rec.is_spare_parts = res
            return res

    def button_validate(self):
        result = super().button_validate()

        # Update journal entries with analytic distribution from stock move
        for stock_move in self.move_ids:
            if hasattr(stock_move, 'analytic_distribution') and stock_move.analytic_distribution:
                account_moves = self.env['account.move'].search([('stock_move_id', '=', stock_move.id)])

                for move in account_moves:
                    for line in move.line_ids:
                        if not line.analytic_distribution:
                            line.write({'analytic_distribution': stock_move.analytic_distribution})

        return result
