from odoo import models, fields, api


class EmployeeSponsor(models.Model):
    _name = 'employee.sponsor'
    _description = 'Employee Sponsor'
    _rec_name = 'name'
    _order = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Sponsor Name', required=True, 
                       help='Full name of the employee sponsor',
                       tracking=True)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 help='Company or organization that sponsors the employee',
                                 tracking=True, default=lambda self: self.env.company,
                                 domain=lambda self: [('id', 'in', self.env.user.company_ids.ids)])
    sponsor_file_no = fields.Char(string='Sponsor File No.', required=True,
                                  help='Official file number or reference number for the sponsor',
                                  tracking=True)
    
    # Computed fields for smart button
    employee_count = fields.Integer(string='Linked Employees', compute='_compute_employee_count', store=False,
                                   help='Number of employees linked to this sponsor')

    @api.depends('name')
    def _compute_employee_count(self):
        """Compute the number of employees linked to this sponsor"""
        for sponsor in self:
            sponsor.employee_count = self.env['hr.employee'].search_count([('selected_sponsor_id', '=', sponsor.id)])

    def action_view_linked_employees(self):
        """Action to view employees linked to this sponsor"""
        self.ensure_one()
        
        # Get all employees linked to this sponsor
        employees = self.env['hr.employee'].search([('selected_sponsor_id', '=', self.id)])
        
        if not employees:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'No Linked Employees',
                    'message': f'No employees are currently linked to sponsor "{self.name}"',
                    'type': 'info',
                }
            }
        
        # If only one employee, open their form view
        if len(employees) == 1:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'hr.employee',
                'res_id': employees.id,
                'view_mode': 'form',
                'target': 'current',
                'context': {'default_selected_sponsor_id': self.id}
            }
        
        # If multiple employees, open the list view
        return {
            'type': 'ir.actions.act_window',
            'name': f'Employees - {self.name}',
            'res_model': 'hr.employee',
            'view_mode': 'list,form',
            'domain': [('selected_sponsor_id', '=', self.id)],
            'context': {'default_selected_sponsor_id': self.id},
            'target': 'current',
        }
