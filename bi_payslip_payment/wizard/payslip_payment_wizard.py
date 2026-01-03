# -*- coding:utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class PayslipPaymentWizard(models.Model):
    _name = 'payslip.payment.wizard'
    _description = 'Payslip Payment Wizard'

    name = fields.Char(string="Name")
    payment_date = fields.Datetime(default=lambda self: fields.datetime.now(), string="Payment Date", required=True)
    journal_id = fields.Many2one('account.journal', string='Payment Jouranl')
    payslip_ids = fields.One2many('payslip.payment.wizard.line', 'wizard_id')

    @api.onchange('journal_id')
    def _onchange_journal_id(self):
        if self.journal_id:
            self.payslip_ids.journal_id = self.journal_id

    @api.model
    def default_get(self, fields):
        selected_records = self.env['hr.payslip'].browse(self._context.get('active_ids'))
        slip_number = []
        move_ids = {}
        payslipToMoveLine = {}
        paySlipTonetWage = {}
        paySlipToTotalWage = {}
        for rec in selected_records:
            slip_number = self.env['account.move.line'].sudo().search([('name', '=', rec.number)])
            paySlipTonetWage[rec.id] = rec.net_wage
            payslipToMoveLine[rec.id] = slip_number
        for key in payslipToMoveLine:
            move_ids = []
            total_moveline_Amount = 0
            for value in payslipToMoveLine[key]:
                if value.move_id in move_ids:
                    continue
                else:
                    total_moveline_Amount = total_moveline_Amount + value.move_id.amount_total
                    move_ids.append(value.move_id)
            paySlipToTotalWage[key] = abs(total_moveline_Amount - paySlipTonetWage[key])
        data = {}
        pay_lst = []
        for rec in selected_records:
            due_amount = paySlipToTotalWage[rec.id]
            if due_amount > 0:
                pay_lst.append((0, 0, {
                    'employee_id': rec.employee_id and rec.employee_id.id or False,
                    'number': rec.number or False,
                    'name': rec.name or False,
                    'payslip_id': rec and rec.id or False,
                    'net_wage': rec.net_wage if not due_amount else due_amount,
                    'amount_to_pay': rec.net_wage if not due_amount else due_amount,
                }))
            data.update({
                'payslip_ids': pay_lst,
            })
        return data

    def create_journal_entries(self):
        for rec in self:
            move = []
            for line in rec.payslip_ids:
                line_items = []
                debit = line.amount_to_pay
                credit = line.amount_to_pay
                if line.amount_to_pay > line.net_wage:
                    raise UserError(_('Amount To Pay will not be greater than Net Wage'))
                line_items.append((0, 0, {
                    'name': line.number,
                    'debit': debit,
                    'account_id': line.journal_id.default_account_id.id,
                    'partner_id': line.employee_id.id,
                }))
                line_items.append((0, 0, {
                    'name': line.number,
                    'credit': credit,
                    'account_id': line.journal_id.default_account_id.id,
                    'partner_id': line.employee_id.id,
                }))
                move.append({
                    'name': '/',
                    'journal_id': line.journal_id.id,
                    'date': fields.Date.today(),
                    'ref': rec.name,
                    'state': 'draft',
                    'line_ids': line_items
                })
                if line.amount_to_pay == line.net_wage:
                    selected_records = self.env['hr.payslip'].browse(self._context.get('active_ids'))
                    selected_records.action_payslip_paid()

        move_id = rec.env['account.move'].create(move)
        move_id._post()
        return move_id


class PayslipPaymentWizardLine(models.Model):
    _name = 'payslip.payment.wizard.line'
    _description = 'Payslip Payment Wizard'

    wizard_id = fields.Many2one('payslip.payment.wizard')
    employee_id = fields.Many2one('hr.employee', string='Employee')
    name = fields.Char(string=' Payslip')
    payslip_id = fields.Many2one('hr.payslip', 'Payslip')
    number = fields.Char(string="Reference")
    net_wage = fields.Float(string="Due Amount")
    amount_to_pay = fields.Float(string="Amount To Pay")
    journal_id = fields.Many2one('account.journal', string='Payment Jouranl')
