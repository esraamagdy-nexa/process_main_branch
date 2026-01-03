from odoo import _, api, fields, models
from odoo.addons.purchase_request.models.purchase_request import PurchaseRequest as PR


class PurchaseRequest(models.Model):
    _inherit = "purchase.request"

    project_id = fields.Many2one(comodel_name='project.project', string='Project',
                                 domain="['|', ('company_id', '=', False), ('company_id', '=?',  company_id)]",
                                 tracking=True)

    buyer_id = fields.Many2one(comodel_name='res.users', string='Buyer', tracking=True, domain=lambda self: [
        ('groups_id', 'in', self.env.ref('purchase.group_purchase_user').ids)])
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee')
    partner_id = fields.Many2one(comodel_name="res.partner", string="Suggested Vendor", domain="[('supplier_rank', '>', 0)]",
                                 tracking=True)
    payment_term_id = fields.Many2one(comodel_name='account.payment.term', string='Payment Terms', domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")


    # Update analytic distribution on all lines when project changes
    @api.onchange("project_id")
    def _onchange_project_id(self):
        if self.project_id and self.project_id.account_id:
            # Create analytic distribution with 100% allocation to project's analytic account
            analytic_distribution = {str(self.project_id.account_id.id): 100.0}
            # Apply to all existing lines
            for line in self.line_ids:
                line.analytic_distribution = analytic_distribution
        elif not self.project_id:
            # Clear when no project selected
            for line in self.line_ids:
                line.analytic_distribution = {}

    def button_done(self):
        for request in self:
            if all(line.purchase_state for line in request.line_ids):
                return self.write({"state": "done"})
            else:
                return request.button_in_progress()

    PR.button_done = button_done

    @api.onchange('requested_by')
    def _onchange_requested_by(self):
        if self.requested_by:
            employee = self.env['hr.employee'].search([('user_id', '=', self.requested_by.id)], limit=1)
            if employee and employee.parent_id and employee.parent_id.user_id:
                manager_user = employee.parent_id.user_id
                manager_group = self.env.ref('purchase_request.group_purchase_request_manager')
                if manager_group in manager_user.groups_id:
                    self.assigned_to = manager_user
                else:
                    self.assigned_to = False
            else:
                self.assigned_to = False
