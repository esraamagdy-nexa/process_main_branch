# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrAttendance(models.Model):
    _inherit = 'hr.attendance'

    project_id = fields.Many2one(comodel_name='project.project', string='Project', tracking=True, required=True)
    analytic_distribution = fields.Json(string='Analytic Distribution', readonly=True)
    analytic_precision = fields.Integer(store=False, default=lambda self: self.env['decimal.precision'].precision_get(
        "Percentage Analytic"))

    state = fields.Selection(selection=[
        ('to_approve', 'Working Hours To Approve'),
        ('approved', 'Working Hours Approved'),
        ('refused', 'Working Hours Refused')
    ], string='Working Hours Status', default='to_approve', required=True, tracking=True)

    overtime_status = fields.Selection(selection=[('to_approve', "Overtime To Approve"),
                                                  ('approved', "Overtime Approved"),
                                                  ('refused', "Overtime Refused")])

    company_id = fields.Many2one(comodel_name='res.company', string='Company', related='employee_id.company_id',
                                 store=True, readonly=True)

    # Set project and analytic distribution from employee when employee is selected
    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if self.employee_id:
            if self.employee_id.project_id:
                self.project_id = self.employee_id.project_id
        else:
            self.project_id = False

    # Set analytic distribution from project when project is selected
    @api.onchange('project_id')
    def _onchange_project_id_analytic_distribution(self):
        if self.project_id and self.project_id.account_id:
            self.analytic_distribution = {self.project_id.account_id.id: 100}
        else:
            self.analytic_distribution = False

    def action_approve(self):
        self.write({'state': 'approved'})

    def action_refuse(self):
        self.write({'state': 'refused'})

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('employee_id'):
                employee = self.env['hr.employee'].browse(vals['employee_id'])

                if not vals.get('project_id') and employee.project_id:
                    vals['project_id'] = employee.project_id.id

            if vals.get('project_id') and not vals.get('analytic_distribution'):
                project = self.env['project.project'].browse(vals['project_id'])
                if project.account_id:
                    vals['analytic_distribution'] = {project.account_id.id: 100}

        records = super().create(vals_list)
        return records

    def write(self, vals):
        if 'project_id' in vals:
            project = self.env['project.project'].browse(vals['project_id'])
            if project.account_id:
                vals['analytic_distribution'] = {project.account_id.id: 100}
            else:
                vals['analytic_distribution'] = False

        result = super().write(vals)
        return result


