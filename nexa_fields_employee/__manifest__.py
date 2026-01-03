# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Employee Fields',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Custom employee fields and configuration for PROCES',
    'description': """
        This module extends employee records with custom fields and configuration models:
        
        **Employee Fields:**
        - Employee Name English (with tree view and search options)
        - Projects assignment (many2many with automatic analytic account population)
        - Analytic Account (auto-computed from first selected project)
        - Employee Sponsor selection (from configuration)
        - Profession - Work Permit selection (from configuration)
        - Passport Expiration Date (with date widget)
        
        **Configuration Models:**
        - Employee Sponsor (ملف الاقامة - الكفيل): Name, Company (res.company), Sponsor File No.
        - Profession - Work Permit (اذن العمل): Name, Department, Job Location, Company (res.company)
        
        **Contract Integration:**
        - Automatic population of analytic_account_id in contracts from employee's project
        - Real-time updates when employee projects change
        
        **Features:**
        - Smart buttons to view linked employees
        - Mail thread and activity tracking
        - Configuration menus in HR settings
        - Search and filter capabilities
        - Passport expiration tracking for compliance
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'hr',
        'hr_contract',
        'hr_payroll',
        'hr_holidays',
        'analytic',
        'project',
        'mail',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_employee_views.xml',
        'views/employee_sponsor_views.xml',
        'views/profession_work_permit_views.xml',
        'views/menu_views.xml',
        'views/employees_filter.xml',
    ],
    'demo': [],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
