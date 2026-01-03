# -*- coding: utf-8 -*-
# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
{
    'name': 'Nexa HR Security Groups',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Centralized HR Security Groups for Employee, Manager, and Admin access',
    'description': """
        This module provides centralized security groups for all HR modules:
        
        **Security Groups:**
        - Employee: Can view only their own records
        - Manager: Can view all records in their department
        - Admin: Can view all records for all employees
        
        **Applies to:**
        - Loan Management
        - Timeoff (Leave)
        - Attendances
        - Employees
        - Contracts
        - Clearance
        - Employee Transfers
        - Payroll
        - Appraisals
        - Salary Modifications
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'base',
        'hr',
        'hr_contract',
        'hr_holidays',
        'hr_attendance',
        'hr_payroll',
        'project',
        'nexa_hr_loan_management',
        'nx_hr_employee_clearance',
        'nx_hr_employee_transfer',
        'nexa_hr_salary_modification',
        'nexa_fields_employee',
    ],
    'data': [
        'security/nexa_hr_security_groups.xml',
        'security/ir.model.access.csv',
        # 'views/project_project_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}

