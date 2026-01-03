from odoo import models, fields, api


class HrContract(models.Model):
    _inherit = 'hr.contract'

    # Allowance fields
    housing_allowance = fields.Monetary(
        string='Housing Allowance',
        currency_field='currency_id',
        help='Monthly housing allowance amount'
    )
    
    transportation_allowance = fields.Monetary(
        string='Transportation Allowance',
        currency_field='currency_id',
        help='Monthly transportation allowance amount'
    )
    
    meal_allowance = fields.Monetary(
        string='Meal/Food Allowance',
        currency_field='currency_id',
        help='Monthly meal/food allowance amount'
    )
    
    mobile_internet_allowance = fields.Monetary(
        string='Mobile/Internet Allowance',
        currency_field='currency_id',
        help='Monthly mobile and internet allowance amount'
    )
    
    other_allowances = fields.Monetary(
        string='Other Allowances',
        currency_field='currency_id',
        help='Other monthly allowances amount'
    )
    
    traveling_allowance = fields.Monetary(
        string='Traveling Allowance',
        currency_field='currency_id',
        help='Monthly traveling allowance amount'
    )
    
    car_allowance = fields.Monetary(
        string='Car Allowance',
        currency_field='currency_id',
        help='Monthly car allowance amount'
    )
    
    work_permit_salary = fields.Monetary(
        string='Work Permit Salary',
        currency_field='currency_id',
        help='Salary amount for work permit purposes'
    )
    
    # Payment method field
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('transfer', 'Transfer'),
        ('other', 'Other')
    ], string='Payment Method', default='transfer', help='Method of salary payment')
    
    # Computed field for total allowances
    total_allowances = fields.Monetary(
        string='Total Allowances',
        currency_field='currency_id',
        compute='_compute_total_allowances',
        store=True,
        help='Sum of all allowances'
    )
    
    @api.depends('housing_allowance', 'transportation_allowance', 'meal_allowance', 
                'mobile_internet_allowance', 'other_allowances', 'traveling_allowance', 'car_allowance')
    def _compute_total_allowances(self):
        for contract in self:
            contract.total_allowances = (
                (contract.housing_allowance or 0) +
                (contract.transportation_allowance or 0) +
                (contract.meal_allowance or 0) +
                (contract.mobile_internet_allowance or 0) +
                (contract.other_allowances or 0) +
                (contract.traveling_allowance or 0) +
                (contract.car_allowance or 0)
            )
