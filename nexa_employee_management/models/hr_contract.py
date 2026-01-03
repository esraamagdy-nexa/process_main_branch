# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrContract(models.Model):
    _inherit = 'hr.contract'

    # Total Salary field - computed from wage + total_allowances (which exists in nexa_fields_contract)
    total_salary = fields.Monetary(
        string='Total Salary',
        currency_field='currency_id',
        compute='_compute_total_salary',
        store=True,
        help='Total salary including wage and allowances'
    )
    
    # Employee barcode integer for display
    employee_barcode_int = fields.Integer(
        string='Employee Badge ID',
        related='employee_id.barcode_int',
        store=True,
        help='Employee badge ID as integer for sorting and display'
    )

    @api.depends('wage', 'total_allowances')
    def _compute_total_salary(self):
        """Compute total salary including wage and allowances"""
        for contract in self:
            wage = contract.wage or 0.0
            allowances = getattr(contract, 'total_allowances', 0.0) or 0.0
            contract.total_salary = wage + allowances

    def _get_yearly_cost_from_wage(self):
        """Override to include allowances in yearly cost calculation"""
        self.ensure_one()
        # Get original cost and add allowances
        original_cost = super()._get_yearly_cost_from_wage()
        allowances_yearly = (getattr(self, 'total_allowances', 0.0) or 0.0) * 12.0
        return original_cost + allowances_yearly

    @api.depends(lambda self: (
        'wage',
        'total_allowances', 
        'housing_allowance', 
        'transportation_allowance', 
        'meal_allowance',
        'mobile_internet_allowance', 
        'other_allowances',
        'traveling_allowance',
        'car_allowance',
        'structure_type_id.salary_benefits_ids.res_field_id',
        'structure_type_id.salary_benefits_ids.cost_res_field_id',
        *self._get_benefit_fields()))
    def _compute_final_yearly_costs(self):
        """Override to ensure recomputation when allowances change"""
        for contract in self:
            if abs(contract.final_yearly_costs - contract._get_yearly_cost_from_wage()) > 0.10:
                contract.final_yearly_costs = contract._get_yearly_cost_from_wage()

    def _get_gross_from_employer_costs(self, yearly_cost):
        """Override to exclude allowances when calculating wage from yearly cost"""
        self.ensure_one()
        # Remove allowances from yearly cost before calculating wage
        allowances_yearly = (getattr(self, 'total_allowances', 0.0) or 0.0) * 12.0
        yearly_cost_without_allowances = yearly_cost - allowances_yearly
        # Use original method with allowances removed
        remaining_for_gross = yearly_cost_without_allowances - self._get_benefits_costs()
        return remaining_for_gross / self._get_salary_costs_factor()
