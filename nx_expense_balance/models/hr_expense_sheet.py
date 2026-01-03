# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    account_balance = fields.Monetary(
        string='Balance',
        currency_field='company_currency_id',
        compute='_compute_account_balance',
        store=False,
        readonly=True,
        help='Account balance from the Payment Method\'s Outstanding Payments Account'
    )
    
    remaining_balance = fields.Monetary(
        string='Remaining',
        currency_field='company_currency_id',
        compute='_compute_remaining_balance',
        store=False,
        readonly=True,
        help='Remaining balance after deducting total expense amount (Balance - Total)'
    )

    @api.depends('payment_method_line_id', 'payment_method_line_id.payment_account_id', 'company_id')
    def _compute_account_balance(self):
        """Compute account balance from payment method line's outstanding payments account
        Uses sudo() to allow users without accounting groups to see the balance
        """
        for sheet in self:
            balance = 0.0
            # Get the outstanding payments account from the payment method line
            # This is the account shown in "Outstanding Payments accounts" section of the journal
            if sheet.payment_method_line_id and sheet.payment_method_line_id.payment_account_id:
                account = sheet.payment_method_line_id.payment_account_id
                # Compute balance similar to account.current_balance
                # Get balance from posted account move lines
                company_id = sheet.company_id.id or self.env.company.id
                domain = [
                    ('account_id', '=', account.id),
                    ('parent_state', '=', 'posted'),
                    ('company_id', '=', company_id)
                ]
                # Use _read_group similar to account.current_balance computation
                # Use sudo() to bypass access rights - this is safe as we're only reading balance data
                # _read_group returns tuples of (account_record, balance)
                result = self.env['account.move.line'].sudo()._read_group(
                    domain=domain,
                    groupby=['account_id'],
                    aggregates=['balance:sum'],
                )
                if result:
                    # result is a list of tuples: [(account_record, balance_sum), ...]
                    balance = result[0][1] or 0.0
            sheet.account_balance = balance

    @api.depends('account_balance', 'total_amount')
    def _compute_remaining_balance(self):
        """Compute remaining balance: Balance - Total Amount"""
        for sheet in self:
            sheet.remaining_balance = sheet.account_balance - sheet.total_amount

