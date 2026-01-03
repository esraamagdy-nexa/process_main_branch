# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class LoanType(models.Model):
    _name = 'hr.loan.type'
    _description = 'Loan Type'

    name = fields.Char(string='Loan Type Name', required=True)
    type = fields.Selection(selection=[
        ('loan', 'Loan'),
        ('installment', 'Installment')
    ], string='Type', required=True)
    active = fields.Boolean(string='Active', default=True)
    account_id = fields.Many2one(comodel_name='account.account', string=_('Ledger Name'), domain=[('deprecated', '=', False)], required=True)
    company_id = fields.Many2one(comodel_name='res.company',string='Company',required=True,default=lambda self: self.env.company)
    salary_percentage_limit = fields.Float(string='Salary Percentage Limit (%)', help='Maximum loan amount as percentage of employee salary')

    @api.constrains('salary_percentage_limit')
    def _check_salary_percentage_limit(self):
        for rec in self:
            if rec.salary_percentage_limit <= 0:
                raise ValidationError(_("Salary percentage limit must be greater than 0."))