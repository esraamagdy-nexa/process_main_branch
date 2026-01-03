# Module Developer: Ahmed Badr
{
    'name': "Nexa Portal Payslip",
    'version': '18.0',
    'category': 'HR',
    'summary': "Employee Payslip Portal Access",
    'description': """
            Employee Payslip Portal
            
            Features:
            - Allow employees to access their payslips through the portal
            - View all payslips history
            - Filter by month
            - Download payslip PDFs
    """,
    'author': "NEXA",
    'depends': [
        'portal',
        'hr',
        'hr_payroll',
        'nexa_self_service_base',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/payslip_portal_security.xml',
        'views/portal_payslip_templates.xml',
    ],
}
