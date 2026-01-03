# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Expense Report Account Balance',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Add Account Balance field to Expense Reports from Journal Account',
    'description': """
        Expense Report Account Balance
        ==============================
        
        This module adds a Balance field to Expense Reports (hr.expense.sheet) that displays
        the account balance from the Journal's Account ID, similar to how it appears in Journal views.
        
        Features:
        ---------
        * Adds Balance field to Expense Report form view
        * Balance is computed from the Journal's default account
        * Balance updates automatically when journal is selected
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'hr_expense',
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_expense_sheet_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}

