# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa HR Salary Modification',
    'version': '1.0.0',
    'category': 'Human Resources',
    'summary': 'Employee Salary Modification Management',
    'description': """
        This module allows HR managers to modify employee salaries and allowances
        with proper approval workflow. It provides a comprehensive salary modification system.
        
        Features:
        - Employee salary modification screen
        - Approval workflow (Direct Manager, HR, Final Approval)
        - Salary and allowance modifications
        - Execution date tracking
        - Print functionality
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'base',
        'hr',
        'hr_contract',
        'hr_holidays',
        'hr_payroll',
        'nexa_fields_contract',
        'mail',
    ],
    'data': [
        'data/nexa_hr_salary_modification_data.xml',
        'security/ir.model.access.csv',
        'security/nexa_hr_salary_modification_security.xml',
        'views/nexa_hr_salary_modification_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_contract_views.xml',
        'report/nexa_hr_salary_modification_report.xml',
        'report/nexa_hr_salary_modification_report_templates.xml',
    ],
    'demo': [],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
