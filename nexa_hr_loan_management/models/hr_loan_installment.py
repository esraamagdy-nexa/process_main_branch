# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrLoanInstallment(models.Model):
    _name = 'hr.loan.installment'
    _description = 'Loan Installment'

    loan_id = fields.Many2one('hr.employee.loan', string='Loan')
    installment_number = fields.Integer(string='Installment')
    due_date = fields.Date(string='Due Date', required=True)
    amount = fields.Float(string='Amount', required=True)
    cleared = fields.Boolean(string='Cleared', readonly=True, default=False)
    payment_date = fields.Date(string='Payment Date')
    payment_reference = fields.Char(string='Payment Reference')