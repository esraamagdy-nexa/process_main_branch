# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy

{
    'name': 'Nexa Employee Management',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Enhanced employee management with status tracking, badge search, and contract integration',
    'description': """
        Enhanced employee management with automatic status tracking and badge-based search.
        
        **Key Features:**
        • Automatic employee status (In Leave, In Service, Absent) based on leave records
        • Badge ID search across all HR modules (Employees, Leaves, Expenses, Contracts)
        • Contract type display and total salary computation (wage + allowances)
        • Enhanced tree views with badge ID, bilingual names, and job positions
        • Bilingual name support with proper search functionality
        • Integration with existing hr_holidays and contract modules
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        # Core HR modules
        'hr',                           # Base HR functionality
        'hr_contract',                  # Employee contracts
        'hr_holidays',                  # Leave management (provides is_absent, current_leave_state)
        'hr_expense',                   # Expense management
        
        # Enterprise modules (if available)
        'hr_contract_salary',           # Contract salary management (Enterprise)
        
        # Accounting
        'analytic',                     # Analytic accounting
        
        # Communication
        'mail',                         # Mail thread functionality
        
        # Custom NEXA modules
        'nexa_fields_employee',         # Extended employee fields (name_english, analytic_account_id, etc.)
        'nexa_fields_contract',         # Extended contract fields (allowances, total_allowances)
    ],
    'data': [
        'views/hr_employee_views.xml',
        'views/hr_contract_views.xml',
        'views/hr_leave_views.xml',
        'views/hr_expense_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
