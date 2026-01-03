# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrPayslipWorkedDays(models.Model):
    _inherit = 'hr.payslip.worked_days'

    project_id = fields.Many2one(comodel_name='project.project', string='Project')
    company_id = fields.Many2one(comodel_name='res.company', string='Company', related='payslip_id.company_id')
    analytic_distribution = fields.Json(string='Analytic Distribution')
    analytic_precision = fields.Integer(store=False, default=lambda self: self.env['decimal.precision'].precision_get(
        "Percentage Analytic"))
