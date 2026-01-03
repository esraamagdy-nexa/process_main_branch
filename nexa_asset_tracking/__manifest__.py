# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License AGPL-3.0 or later (<http://www.gnu.org/licenses/agpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Asset Tracking',
    'version': '18.0.1.0',
    'category': 'Accounting',
    'summary': 'Asset tracking extension for Odoo Accounting Assets',
    'description': """
        Extends Odoo's Accounting Assets module with comprehensive asset tracking capabilities.
        
        Features:
        - Track assets assigned to employees/departments
        - Transfer assets between employees/departments
        - Generate barcodes for assets
        - Print labels for assets
        - Mass print labels
        - Asset transfer history reports
        - Display assets assigned to employees/departments from their forms
    """,
    'author': 'NEXA',
    'depends': [
        'base',
        'hr',
        'account',
        'account_asset',
        'mail',
        'barcodes',
    ],
    'data': [
        'security/asset_tracking_security.xml',
        'security/ir.model.access.csv',
        'data/asset_tracking_data.xml',
        'views/account_asset_views.xml',
        'views/asset_transfer_views.xml',
        'views/asset_label_wizard_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_department_views.xml',
        'views/menu_views.xml',
        'report/asset_label_report.xml',
        'report/asset_transfer_report.xml',
        'report/asset_transfer_history_report.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'AGPL-3',
} 