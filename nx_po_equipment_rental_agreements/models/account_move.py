from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    rental_period_end = fields.Date(string='Rental Period End')
    is_rental_bill = fields.Boolean(string='Is Rental Bill', default=False, copy=False, readonly=True)


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    rental_days = fields.Integer(string='Rental Days')
    rental_unit_price = fields.Float(string='Rental Price')