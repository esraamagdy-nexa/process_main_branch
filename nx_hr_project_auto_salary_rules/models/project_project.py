from odoo import api, fields, models
from odoo.exceptions import UserError

class ProjectProject(models.Model):
    _inherit = 'project.project'

    salary_rule_id = fields.Many2one(comodel_name='hr.salary.rule', string='Salary Rule', readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        projects = super().create(vals_list)
        for project in projects:
            project._create_salary_rule()
        return projects

    def write(self, vals):
        res = super().write(vals)
        if 'name' in vals:
            for project in self:
                if project.salary_rule_id:
                    project.salary_rule_id.write({
                        'name': f'Project {project.name}',
                        'code': f'PRJ_{project.id}'
                    })
        return res

    # Create salary rule for project
    def _create_salary_rule(self):
        self.ensure_one()
        if self.salary_rule_id:
            return

        # Get salary structure
        structure = self.env.ref('hr_payroll.default_structure', raise_if_not_found=False)
        if not structure:
            structure = self.env['hr.payroll.structure'].search([], limit=1)

        # Get category
        category = self.env.ref('hr_payroll.BASIC', raise_if_not_found=False)

        # Get Python code template
        python_code = self.env.company.project_salary_rule_code
        if not python_code:
            raise UserError('Please configure the Project Salary Rule Code template in Settings > Payroll > Project Salary Rules.')

        python_code = python_code.replace('{project_id}', str(self.id))

        # Create salary rule
        rule = self.env['hr.salary.rule'].create({
            'name': f'Project {self.name}',
            'code': f'PRJ_{self.id}',
            'sequence': 1,
            'category_id': category.id if category else False,
            'struct_id': structure.id if structure else False,
            'active': True,
            'appears_on_payslip': True,
            'condition_select': 'none',
            'amount_select': 'code',
            'amount_python_compute': python_code,
        })

        self.salary_rule_id = rule.id
