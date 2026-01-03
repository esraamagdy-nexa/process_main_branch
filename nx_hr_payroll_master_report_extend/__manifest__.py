# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': "Nexa HR Payroll Master Report Extend",
    'summary': "Extend Master Payroll Report to work for non-KSA countries",
    'author': "NEXA",
    'website': 'https://www.nexa-solutions.com',
    'category': 'Human Resources',
    'version': '18.0.1.0.0',
    'depends': ['l10n_sa_hr_payroll'],
    'data': [
        'views/hr_payroll_master_report_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}

