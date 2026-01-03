# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ProjectProject(models.Model):
    _inherit = 'project.project'

    # One2many field to relate employees to projects (inverse of hr.employee.project_id)
    employee_ids = fields.One2many(
        'hr.employee',
        'project_id',
        string='Assigned Employees',
        help='Employees assigned to this project'
    )

