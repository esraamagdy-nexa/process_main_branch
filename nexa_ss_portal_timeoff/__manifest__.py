# Module Developer: Ahmed Badr
{
    'name': "Nexa Portal Time Off",
    'version': '18.0',
    'category': 'HR',
    'summary': "Employee Time Off Portal Management",
    'description': """
            Employee Time Off Portal
           
            Features:
            - Empower employees to manage their own time off requests through the portal
            - Create new time off requests
            - View all time off history
            - Edit pending requests
            - Delete draft requests
            - Track approval status
    """,
    'author': "NEXA",
    'depends': [
        'hr_holidays',
        'portal',
        'nexa_self_service_base',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/portal_time_off_security.xml',
        'views/portal_time_off_templates.xml',
    ],
}
