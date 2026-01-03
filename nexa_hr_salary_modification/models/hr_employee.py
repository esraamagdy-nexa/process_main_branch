from odoo import models, fields, api


class HrEmployee(models.Model):
    _inherit = 'hr.employee'
    
    # Keep the simple allowances field as fallback
    allowances = fields.Monetary(string='Allowances (Legacy)', currency_field='currency_id', 
                                tracking=True, help='Monthly allowances amount (legacy field)')
    currency_id = fields.Many2one('res.currency', string='Currency', 
                                  default=lambda self: self.env.company.currency_id)
    
    # Add a computed field for total compensation
    total_compensation = fields.Monetary(string='Total Compensation', currency_field='currency_id',
                                        compute='_compute_total_compensation', store=True)
    
    @api.depends('allowances', 'contract_id.wage', 'contract_id.total_allowances')
    def _compute_total_compensation(self):
        for employee in self:
            # Get salary value from contract
            salary = 0.0
            if employee.contract_id and hasattr(employee.contract_id, 'wage'):
                salary = employee.contract_id.wage or 0.0
            
            # Get allowances from contract first, then fallback to employee field
            allowances = 0.0
            if employee.contract_id and hasattr(employee.contract_id, 'total_allowances'):
                allowances = employee.contract_id.total_allowances or 0.0
            else:
                allowances = employee.allowances or 0.0
            
            employee.total_compensation = salary + allowances
