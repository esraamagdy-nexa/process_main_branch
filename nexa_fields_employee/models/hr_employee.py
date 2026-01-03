from odoo import models, fields, api


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # Employee Name English field
    name_english = fields.Char(string='Employee Name English', help='Employee name in English', tracking=True)

    # Project and Analytic Account fields
    project_id = fields.Many2one('project.project', string='Project',
                                 domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
                                 help='Project assigned to this employee', tracking=True)
    analytic_account_id = fields.Many2one('account.analytic.account', string='Analytic Account',
                                          domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
                                          compute='_compute_analytic_account_id', store=True,
                                          help='Default analytic account for this employee', tracking=True)

    # Selected Employee Sponsor
    selected_sponsor_id = fields.Many2one('employee.sponsor', string='Employee Sponsor',
                                         domain="[('company_id', '=', company_id)]",
                                         help='Select an employee sponsor from the configuration', tracking=True)
    
    # Selected Profession - Work Permit
    selected_profession_id = fields.Many2one('profession.work.permit', string='Profession - Work Permit',
                                             domain="[('company_id', '=', company_id)]",
                                             help='Select a profession from the configuration', tracking=True)
    
    # Passport Expiration Date field
    passport_expiration_date = fields.Date(
        string='Passport Expiration Date',
        help='Date when the employee\'s passport expires',
        tracking=True
    )

    @api.depends('project_id')
    def _compute_analytic_account_id(self):
        """Compute analytic account from the selected project"""
        for employee in self:
            if employee.project_id and employee.project_id.account_id:
                employee.analytic_account_id = employee.project_id.account_id
            else:
                employee.analytic_account_id = False

    @api.onchange('project_id')
    def _onchange_project_id(self):
        """Automatically populate analytic account when project is selected"""
        if self.project_id and self.project_id.account_id:
            self.analytic_account_id = self.project_id.account_id
        else:
            # Clear analytic account if no project selected
            self.analytic_account_id = False


    def write(self, vals):
        """Override write to update existing contracts when analytic account or project change"""
        result = super().write(vals)

        # Check if project or analytic account is being updated
        if 'project_id' in vals or 'analytic_account_id' in vals:
            contracts = self.env['hr.contract'].search([('employee_id', 'in', self.ids)])
            for contract in contracts:
                if contract.employee_id.analytic_account_id:
                    contract.analytic_account_id = contract.employee_id.analytic_account_id
                else:
                    contract.analytic_account_id = False

        return result

    # Search by employee name, English name, or Badge ID.
    @api.model
    def name_search(self, name='', args=None, operator='ilike', limit=100):
        args = list(args or [])

        if not name:
            return super().name_search(name=name, args=args, operator=operator, limit=limit)

        domain = [
            '|', '|',
            ('name', 'ilike', name),
            ('name_english', 'ilike', name),
            ('barcode', 'ilike', name)
        ]
        # Use sudo() for search because barcode field is restricted to HR admins
        employee_ids = self.sudo().search(domain + args, limit=limit).ids
        # Browse with normal access to respect record-level security
        employees = self.browse(employee_ids)

        return [(emp.id, emp.display_name) for emp in employees]