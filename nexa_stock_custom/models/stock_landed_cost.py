from odoo import _, api, fields, models
from odoo.addons.stock_landed_costs.models.stock_landed_cost import AdjustmentLines as AL


class StockLandedCost(models.Model):
    _inherit = "stock.landed.cost"

    project_id = fields.Many2one(comodel_name='project.project', string='Project',
                                 domain="['|', ('company_id', '=', False), ('company_id', '=?',  company_id)]",
                                 tracking=True)

    # Update analytic distribution on cost lines when project changes
    @api.onchange('project_id')
    def _onchange_project_id_analytic_distribution(self):
        if self.project_id and self.project_id.account_id:
            # Create analytic distribution with 100% allocation to project's analytic account
            analytic_distribution = {str(self.project_id.account_id.id): 100.0}
            # Apply to existing cost lines
            for line in self.cost_lines:
                if hasattr(line, 'analytic_distribution'):
                    line.analytic_distribution = analytic_distribution
        elif not self.project_id:
            # Clear when no project selected
            for line in self.cost_lines:
                if hasattr(line, 'analytic_distribution'):
                    line.analytic_distribution = {}

class StockLandedCostLines(models.Model):
    _inherit = 'stock.landed.cost.lines'

    analytic_distribution = fields.Json(string='Analytic Distribution')
    analytic_precision = fields.Integer(store=False, default=lambda self: self.env['decimal.precision'].precision_get("Percentage Analytic"))
    company_id = fields.Many2one(comodel_name='res.company', string='Company', related='cost_id.company_id', store=True, readonly=True)

    # Set analytic distribution from project when product selected
    @api.onchange('product_id')
    def _onchange_product_id_analytic_distribution(self):
        if (self.product_id and self.cost_id and self.cost_id.project_id and self.cost_id.project_id.account_id):
            self.analytic_distribution = {str(self.cost_id.project_id.account_id.id): 100.0}


class AdjustmentLines(models.Model):
    _inherit = 'stock.valuation.adjustment.lines'

    def _prepare_account_move_line_values(self):
        values = super()._prepare_account_move_line_values()

        # Add analytic distribution from the cost line if available
        if self.cost_line_id and self.cost_line_id.analytic_distribution:
            values['analytic_distribution'] = self.cost_line_id.analytic_distribution

        return values

    def _create_account_move_line(self, move, credit_account_id, debit_account_id, qty_out, already_out_account_id):
        """
        Generate the account.move.line values to track the landed cost.
        Afterwards, for the goods that are already out of stock, we should create the out moves
        """
        AccountMoveLine = []

        base_line = self._prepare_account_move_line_values()
        debit_line = dict(base_line, account_id=debit_account_id)
        credit_line = dict(base_line, account_id=credit_account_id)

        # Add analytic distribution to both debit and credit lines
        if self.cost_line_id and self.cost_line_id.analytic_distribution:
            debit_line['analytic_distribution'] = self.cost_line_id.analytic_distribution
            credit_line['analytic_distribution'] = self.cost_line_id.analytic_distribution

        diff = self.additional_landed_cost
        if diff > 0:
            debit_line['debit'] = diff
            credit_line['credit'] = diff
        else:
            # negative cost, reverse the entry
            debit_line['credit'] = -diff
            credit_line['debit'] = -diff
        AccountMoveLine.append([0, 0, debit_line])
        AccountMoveLine.append([0, 0, credit_line])

        # Create account move lines for quants already out of stock
        if qty_out > 0:
            name_text = _("%(product)s: %(quantity)s already out", product=self.name, quantity=qty_out)
            debit_line = dict(base_line,
                              name=name_text,
                              quantity=0,
                              account_id=already_out_account_id)
            credit_line = dict(base_line,
                               name=name_text,
                               quantity=0,
                               account_id=debit_account_id)

            # Add analytic distribution to out lines as well
            if self.cost_line_id and self.cost_line_id.analytic_distribution:
                debit_line['analytic_distribution'] = self.cost_line_id.analytic_distribution
                credit_line['analytic_distribution'] = self.cost_line_id.analytic_distribution

            diff = diff * qty_out / self.quantity
            if diff > 0:
                debit_line['debit'] = diff
                credit_line['credit'] = diff
            else:
                # negative cost, reverse the entry
                debit_line['credit'] = -diff
                credit_line['debit'] = -diff
            AccountMoveLine.append([0, 0, debit_line])
            AccountMoveLine.append([0, 0, credit_line])

            if self.env.company.anglo_saxon_accounting:
                expense_account_id = self.product_id.product_tmpl_id.get_product_accounts()['expense'].id
                debit_line = dict(base_line,
                                  name=name_text,
                                  quantity=0,
                                  account_id=expense_account_id)
                credit_line = dict(base_line,
                                   name=name_text,
                                   quantity=0,
                                   account_id=already_out_account_id)

                # Add analytic distribution to expense lines as well
                if self.cost_line_id and self.cost_line_id.analytic_distribution:
                    debit_line['analytic_distribution'] = self.cost_line_id.analytic_distribution
                    credit_line['analytic_distribution'] = self.cost_line_id.analytic_distribution

                if diff > 0:
                    debit_line['debit'] = diff
                    credit_line['credit'] = diff
                else:
                    # negative cost, reverse the entry
                    debit_line['credit'] = -diff
                    credit_line['debit'] = -diff
                AccountMoveLine.append([0, 0, debit_line])
                AccountMoveLine.append([0, 0, credit_line])

        return AccountMoveLine

    AL._create_account_move_line = _create_account_move_line
