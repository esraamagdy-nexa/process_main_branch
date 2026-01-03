# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Fields Contract',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Custom Allowances & Work Permit fields for employee contracts',
    'description': """
        This module adds custom fields to employee contracts including:
        - Housing allowances
        - Transportation allowances
        - Meal/Food Allowance
        - Mobile/Internet Allowance
        - Other Allowances
        - Work permit salary
        - Payment method (Cash - Transfer - Other)
    """,
    'author': 'NEXA',
    'website': 'www.nexa-solutions.com',
    'depends': ['hr_contract'],
    'data': [
        'views/hr_contract_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'LGPL-3',
}
