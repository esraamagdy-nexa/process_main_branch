from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HrEosRuleSet(models.Model):
    _name = 'hr.eos.rule.set'
    _description = 'Termination Benefit Configuration'

    name = fields.Char(string='Configuration Name', required=True)
    active = fields.Boolean(string='Active', default=True)
    is_default = fields.Boolean(string='Default Configuration')
    description = fields.Text(string='Description')
    company_id = fields.Many2one(comodel_name='res.company', string='Company', default=lambda self: self.env.company,
                                 readonly=True)
    calculation_method = fields.Selection(selection=[
        ('simple', 'Simple Calculation'),
        ('tier', 'Tier Calculation'),
    ], string='Calculation Method', required=True, default='simple')

    # For simple & tier method
    monthly_simple_rate = fields.Float(string='Monthly Rate', help='Months per year')
    tier_ids = fields.One2many(comodel_name='hr.eos.tier', inverse_name='rule_set_id', string='Calculation Tiers')

    # Salary Configuration
    allowance_ids = fields.One2many(comodel_name='hr.eos.allowance', inverse_name='rule_set_id',
                                    string='Allowances to Include')
    include_last_month_salary = fields.Boolean(string='Include Last Month Salary', default=True)
    include_unused_leave_payment = fields.Boolean(string='Include Unused Leave', default=True)
    leave_calculation_days = fields.Float(string='Days per Month for Leave', default=30.0,
                                          help='Number of days to use when calculating unused leave value')

    # Rules
    rule_ids = fields.One2many(comodel_name='hr.eos.rule', inverse_name='rule_set_id', string='Percentage Rules')

    # Accounting Configuration
    eos_amount_account = fields.Many2one(comodel_name='account.account', string='EOS Amount Account')
    last_month_salary_account = fields.Many2one(comodel_name='account.account', string='Last Month Salary Account')
    unused_leave_amount_account = fields.Many2one(comodel_name='account.account', string='Unused Leave Account')
    other_allowances_account = fields.Many2one(comodel_name='account.account', string='Other Allowances Account')
    other_deductions_account = fields.Many2one(comodel_name='account.account', string='Other Deductions Account')
    employee_payable_account = fields.Many2one(comodel_name='account.account', string='Employee Payable Account')

    @api.constrains('is_default', 'company_id')
    def _check_default_rule_set(self):
        for rec in self:
            if rec.is_default:
                other_defaults = self.search([
                    ('is_default', '=', True),
                    ('company_id', '=', rec.company_id.id),
                    ('id', '!=', rec.id)
                ])
                if other_defaults:
                    raise ValidationError(_('Only one default configuration is allowed per company.'))


class HrEosRule(models.Model):
    _name = 'hr.eos.rule'
    _description = 'Percentage Rule'

    rule_set_id = fields.Many2one(comodel_name='hr.eos.rule.set', string='Configuration', required=True,
                                  ondelete='cascade')
    name = fields.Char(string='Rule Description', compute='_compute_name', store=True)
    termination_type_id = fields.Many2one(comodel_name='hr.termination.type', string='Termination Type', required=True)

    service_year_from = fields.Float(string='Service Years From', required=True)
    service_year_to = fields.Float(string='Service Years To', required=True)
    eos_percentage = fields.Float(string='Percentage (%)', required=True)

    # Additional Options
    apply_compensatory_bonus = fields.Boolean(string='Apply Additional Bonus')
    compensatory_bonus_rate = fields.Float(string='Bonus Rate')
    apply_gender_filter = fields.Boolean(string='Apply Gender Filter')
    gender = fields.Selection(selection=[('male', 'Male'), ('female', 'Female')], string='Gender')

    @api.constrains('service_year_from', 'service_year_to')
    def _check_service_years(self):
        for rec in self:
            if rec.service_year_to < rec.service_year_from:
                raise ValidationError(_('Service Years To must be greater than Service Years From.'))

    @api.constrains('eos_percentage')
    def _check_eos_percentage(self):
        for rec in self:
            if rec.eos_percentage < 0 or rec.eos_percentage > 100:
                raise ValidationError(_('Percentage must be between 0 and 100.'))


class HrEosTier(models.Model):
    _name = 'hr.eos.tier'
    _description = 'Calculation Tier'

    rule_set_id = fields.Many2one(comodel_name='hr.eos.rule.set', string='Configuration', required=True,
                                  ondelete='cascade')
    year_from = fields.Float(string='Years From', required=True)
    year_to = fields.Float(string='Years To', required=True)
    monthly_rate = fields.Float(string='Monthly Rate', required=True, help='Months per year')

    @api.constrains('year_from', 'year_to')
    def _check_years(self):
        for rec in self:
            if rec.year_to <= rec.year_from:
                raise ValidationError(_('Years To must be greater than Years From.'))


class HrEosAllowance(models.Model):
    _name = 'hr.eos.allowance'
    _description = 'EOS Allowance Configuration'

    rule_set_id = fields.Many2one(comodel_name='hr.eos.rule.set', string='Configuration',
                                  required=True, ondelete='cascade')
    contract_field_id = fields.Many2one(comodel_name='ir.model.fields', string='Contract Field',
                                        required=True, ondelete='cascade',
                                        domain="[('model', '=', 'hr.contract'), ('ttype', '=', 'monetary')]")
    contract_field = fields.Char(string='Field Name', compute='_compute_contract_field', store=True, readonly=True)
    name = fields.Char(string='Allowance Name', compute='_compute_name', store=True, readonly=False)
    active = fields.Boolean(string='Active', default=True)

    @api.depends('contract_field_id')
    def _compute_contract_field(self):
        for rec in self:
            rec.contract_field = rec.contract_field_id.name if rec.contract_field_id else False

    @api.depends('contract_field_id')
    def _compute_name(self):
        for rec in self:
            if rec.contract_field_id:
                rec.name = rec.contract_field_id.field_description
            elif not rec.name:
                rec.name = False