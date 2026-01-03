# -*- coding: utf-8 -*-
from odoo import api, fields, models
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from odoo.exceptions import ValidationError


class TaxDetailsWizard(models.TransientModel):
    _name = 'tax.details.wizard'

    company_id = fields.Many2one(comodel_name='res.company', string="Company", default=lambda self: self.env.company,
                                 readonly=True, required=True)
    fiscal_year_id = fields.Many2one(comodel_name='account.fiscal.year', string="Fiscal Year")
    period_type = fields.Selection(selection=[
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('custom', 'Custom'),
    ], default='custom', string="Period Type", required=True)
    year = fields.Selection(selection='_get_year_selection', string="Year",
                            default=lambda self: str(fields.Date.context_today(self).year))
    month = fields.Selection(selection=[
        ('01', 'January'), ('02', 'February'), ('03', 'March'), ('04', 'April'), ('05', 'May'),
        ('06', 'June'), ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string="Month", default=lambda self: str(fields.Date.context_today(self).month).zfill(2))
    quarter = fields.Selection([
        ('1', 'Q1'),
        ('2', 'Q2'),
        ('3', 'Q3'),
        ('4', 'Q4')
    ], string="Quarter", default=lambda self: str(((fields.Date.context_today(self).month - 1) // 3) + 1))
    computed_date_from = fields.Date(string="Period From", readonly=True, compute='_compute_date_range')
    computed_date_to = fields.Date(string="Period To", readonly=True, compute='_compute_date_range')
    date_from = fields.Date(string="Date From")
    date_to = fields.Date(string="Date To")
    govt_type = fields.Selection([('a', 'A'), ('b', 'B')], string="Governmental Type")

    @api.model
    def _get_year_selection(self):
        # Generate selection options for the year field based on fiscal years.
        fiscal_years = self.env['account.fiscal.year'].search([])
        years = []
        for fiscal_year in fiscal_years:
            year_val = str(fiscal_year.date_from.year)
            label = fiscal_year.name or year_val
            years.append((year_val, label))
        return sorted(list(dict(years).items()), reverse=True)

    @api.depends('period_type', 'year', 'month', 'quarter', 'fiscal_year_id', 'date_from', 'date_to')
    def _compute_date_range(self):
        # Computes date range based on selected period type.
        for rec in self:
            if rec.period_type == 'custom':
                rec.computed_date_from = rec.date_from
                rec.computed_date_to = rec.date_to
                continue

            if not rec.year:
                rec.computed_date_from = False
                rec.computed_date_to = False
                continue

            year = int(rec.year)
            fiscal = rec.fiscal_year_id

            if rec.period_type == 'yearly':
                if fiscal:
                    rec.computed_date_from = fiscal.date_from
                    rec.computed_date_to = fiscal.date_to
                else:
                    rec.computed_date_from = date(year, month=1, day=1)
                    rec.computed_date_to = date(year, month=12, day=31)

            elif rec.period_type == 'monthly' and rec.month:
                month = int(rec.month)
                start = date(year, month, day=1)
                end = start + relativedelta(months=1) - timedelta(days=1)
                if fiscal:
                    rec.computed_date_from = max(fiscal.date_from, start)
                    rec.computed_date_to = min(fiscal.date_to, end)
                else:
                    rec.computed_date_from = start
                    rec.computed_date_to = end

            elif rec.period_type == 'quarterly' and rec.quarter:
                qtr = int(rec.quarter)
                start = date(year, (qtr - 1) * 3 + 1, day=1)
                end = start + relativedelta(months=3) - timedelta(days=1)
                if fiscal:
                    rec.computed_date_from = max(fiscal.date_from, start)
                    rec.computed_date_to = min(fiscal.date_to, end)
                else:
                    rec.computed_date_from = start
                    rec.computed_date_to = end
            else:
                rec.computed_date_from = False
                rec.computed_date_to = False

    @api.onchange('period_type', 'year', 'month', 'quarter', 'fiscal_year_id')
    def _onchange_period_selection(self):
        # Update date_from & date_to based on period selection.
        if self.period_type != 'custom':
            self.date_from = self.computed_date_from
            self.date_to = self.computed_date_to

    @api.constrains('date_from', 'date_to', 'fiscal_year_id')
    def _check_dates_within_period(self):
        # Ensures date_from is before date_to, and within fiscal year.
        for rec in self:
            if rec.date_from and rec.date_to and rec.date_from > rec.date_to:
                raise ValidationError("Start date cannot be after end date.")
            if rec.fiscal_year_id:
                if rec.date_from and rec.date_to:
                    if not (rec.fiscal_year_id.date_from <= rec.date_from <= rec.fiscal_year_id.date_to and
                            rec.fiscal_year_id.date_from <= rec.date_to <= rec.fiscal_year_id.date_to):
                        raise ValidationError("Selected dates must be within the selected fiscal year.")

    def action_print(self):
        # Generation XLSX report.
        return {
            'type': 'ir.actions.act_url',
            'url': '/report/xlsx/tax_details?wizard_id=%s' % self.id,
            'target': 'self'}
