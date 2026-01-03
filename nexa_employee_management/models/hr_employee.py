# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date, datetime


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # Contract Type - get from current contract's contract_type_id
    contract_type_id = fields.Many2one(
        'hr.contract.type', 
        string='Contract Type', 
        related='contract_id.contract_type_id', 
        store=True, 
        readonly=True,
        help='Type of employment contract from current contract'
    )

    # Employee Status - use existing hr_holidays fields and add custom absent logic
    employee_status = fields.Selection([
        ('in_leave', 'In Leave'),
        ('in_service', 'In Service'),
        ('absent', 'Absent'),
    ], string='Employee Status', compute='_compute_employee_status', store=True, 
       help='Current status: In Leave (from hr_holidays is_absent), In Service (default), Absent (from future custom module)')

    # Computed integer barcode field
    barcode_int = fields.Integer(
        string='Badge ID',
        compute='_compute_barcode_int',
        store=True,
        help='Integer representation of employee badge ID for sorting and display'
    )

    # Use existing barcode field for reference number search
    # barcode field already exists in base HR module as 'Badge ID'
    # Use existing is_absent field from hr_holidays module
    # Use existing current_leave_state field from hr_holidays module

    @api.depends('barcode')
    def _compute_barcode_int(self):
        """Convert barcode string to integer for sorting and display"""
        for employee in self:
            if employee.barcode and employee.barcode.isdigit():
                employee.barcode_int = int(employee.barcode)
            else:
                employee.barcode_int = 0

    @api.constrains('barcode')
    def _check_barcode_is_integer(self):
        """Validate that barcode contains only digits"""
        for employee in self:
            if employee.barcode and not employee.barcode.isdigit():
                raise ValidationError("Badge ID must contain only numbers.")

    @api.depends('is_absent', 'current_leave_state')
    def _compute_employee_status(self):
        """Compute employee status based on existing hr_holidays fields and future custom module"""
        for employee in self:
            # Use existing is_absent field from hr_holidays module
            if employee.is_absent and employee.current_leave_state == 'validate':
                employee.employee_status = 'in_leave'
            else:
                # Check if employee has absent status from future custom module
                # This will be implemented when the custom module is available
                if hasattr(employee, '_is_employee_absent') and employee._is_employee_absent():
                    employee.employee_status = 'absent'
                else:
                    # Default status when not on leave and not absent
                    employee.employee_status = 'in_service'

    def _is_employee_absent(self):
        """
        Placeholder method for future custom module to determine if employee is absent.
        This method should be overridden by a custom module that handles absence tracking.
        
        Returns:
            bool: True if employee is absent, False otherwise
        """
        # This will be overridden by future custom module
        return False

