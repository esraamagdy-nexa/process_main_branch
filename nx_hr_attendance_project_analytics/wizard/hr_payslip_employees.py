# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.osv import expression

class HrPayslipEmployees(models.TransientModel):
    _inherit = 'hr.payslip.employees'

    project_ids = fields.Many2many(comodel_name='project.project', string='Projects')

    def get_employees_domain(self):
        domain = super().get_employees_domain()

        if self.project_ids:
            domain = expression.AND([
                domain,
                [('project_id', 'in', self.project_ids.ids)]
            ])

        return domain

    @api.depends('structure_id', 'department_id', 'structure_type_id', 'job_id', 'project_ids')
    def _compute_employee_ids(self):
        return super()._compute_employee_ids()
