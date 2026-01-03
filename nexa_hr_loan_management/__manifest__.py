# -*- coding: utf-8 -*-
# Module Developer: Ahmed Badr
{
    'name': "Nexa HR Loan Management",

    'summary': "HR Loan Management",

    'author': "NEXA",

    'category': 'HR',
    'version': '18.2',

    'depends': ['base', 'hr', 'hr_payroll'],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/hr_employee_loan_views.xml',
        'views/hr_loan_type_views.xml',
        'wizard/hr_loan_cancel_wizard_views.xml',
        'data/ir_sequence_data.xml',
        'data/hr_salary_rule_data.xml',
        'data/hr_payslip_input_data.xml',
    ],

}
