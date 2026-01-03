# Module Developer: Ahmed Badr
{
    'name': "Nexa HR Employee Clearance",
    'version': '18.1',
    'category': 'hr',
    'summary': "HR Management Employee Clearance",
    'description': """
        Employee Clearance Management
    
        Features:
        - Create reusable clearance templates for different employee types
        - Automatic task assignment with progress tracking
        - Asset return integration with transfer records
        - Notifications and approval workflows
        - Clearance reports (Arabic/English)
    """,
    'author': "NEXA",
    'depends': [
        'hr',
        'account',
        'account_asset',
        'nexa_asset_tracking'
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'data/data.xml',
        'views/hr_clearance_plan_views.xml',
        'views/hr_clearance_request_views.xml',
        'views/hr_employee_views.xml',
        'reports/clearance_request_reports.xml',
        'reports/clearance_request_en_template.xml',
        'reports/clearance_request_ar_template.xml',
    ],

}
