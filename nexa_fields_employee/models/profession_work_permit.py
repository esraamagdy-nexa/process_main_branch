from odoo import models, fields, api


class ProfessionWorkPermit(models.Model):
    _name = 'profession.work.permit'
    _description = 'Profession - Work Permit'
    _rec_name = 'name'
    _order = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Profession Name', required=True, 
                       help='Name of the profession or job title',
                       tracking=True)
    department = fields.Char(string='Department', required=True,
                             help='Department where this profession is practiced',
                             tracking=True)
    job_location = fields.Char(string='Job Location', required=True,
                               help='Location where the job is performed',
                               tracking=True)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 help='Company or organization associated with this profession',
                                 tracking=True, default=lambda self: self.env.company,
                                 domain=lambda self: [('id', 'in', self.env.user.company_ids.ids)])
    
    # Computed fields for smart button
    employee_count = fields.Integer(string='Linked Employees', compute='_compute_employee_count', store=False,
                                   help='Number of employees linked to this profession')

    @api.depends('name')
    def _compute_employee_count(self):
        """Compute the number of employees linked to this profession"""
        for profession in self:
            profession.employee_count = self.env['hr.employee'].search_count([('selected_profession_id', '=', profession.id)])

    def action_view_linked_employees(self):
        """Action to view employees linked to this profession"""
        self.ensure_one()
        
        # Get all employees linked to this profession
        employees = self.env['hr.employee'].search([('selected_profession_id', '=', self.id)])
        
        if not employees:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'No Linked Employees',
                    'message': f'No employees are currently linked to profession "{self.name}"',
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
                'context': {'default_selected_profession_id': self.id}
            }
        
        # If multiple employees, open the list view
        return {
            'type': 'ir.actions.act_window',
            'name': f'Employees - {self.name}',
            'res_model': 'hr.employee',
            'view_mode': 'list,form',
            'domain': [('selected_profession_id', '=', self.id)],
            'context': {'default_selected_profession_id': self.id},
            'target': 'current',
        }
