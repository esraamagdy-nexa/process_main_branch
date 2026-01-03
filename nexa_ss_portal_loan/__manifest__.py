# Module Developer: Ahmed Badr
{
    'name': "Nexa Portal Loan",
    'version': '18.0',
    'category': 'HR',
    'summary': "Employee Loan Portal Management",
    'description': """
            Employee Loan Portal
           
            Features:
            - Allow employees to manage their own Loan requests through the portal
            - Create new loan requests
            - View all loan history
            - Edit pending requests
            - Delete draft requests
            - Track approval status
    """,
    'author': "NEXA",
    'depends': [
        'hr',
        'hr_contract',
        'portal',
        'nexa_self_service_base',
        'nexa_hr_loan_management',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/portal_loan_security.xml',
        'views/portal_loan_templates.xml',
    ],
}
