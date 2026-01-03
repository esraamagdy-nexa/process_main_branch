from odoo import models, fields, api


class HrContract(models.Model):
    _inherit = 'hr.contract'

    # No additional fields needed - analytic_account_id already exists in base model

    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        """Automatically populate analytic account when employee is selected"""
        if self.employee_id and self.employee_id.analytic_account_id:
            self.analytic_account_id = self.employee_id.analytic_account_id
        else:
            self.analytic_account_id = False

    def write(self, vals):
        """Override write to update analytic account when employee changes"""
        result = super().write(vals)
        
        # If employee is being updated, also update analytic account
        if 'employee_id' in vals:
            for contract in self:
                if contract.employee_id and contract.employee_id.analytic_account_id:
                    contract.analytic_account_id = contract.employee_id.analytic_account_id
                else:
                    contract.analytic_account_id = False
        
        return result

    @api.model
    def create(self, vals):
        """Override create to set analytic account from employee"""
        # If employee is provided, get the analytic account
        if vals.get('employee_id'):
            employee = self.env['hr.employee'].browse(vals['employee_id'])
            if employee.analytic_account_id:
                vals['analytic_account_id'] = employee.analytic_account_id.id
        
        return super().create(vals)