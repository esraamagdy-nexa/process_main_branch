from odoo import models, fields, api


class ResCompany(models.Model):
    _inherit = 'res.company'

    project_salary_rule_code = fields.Text(string='Project Salary Rule Code', default='''total_days = sum(line.number_of_days for line in payslip.worked_days_line_ids if line.work_entry_type_id.code in ['WORK100'] and line.project_id.id == {project_id})
result = contract.wage / 26 * total_days''')


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    project_salary_rule_code = fields.Text(related='company_id.project_salary_rule_code', readonly=False)
