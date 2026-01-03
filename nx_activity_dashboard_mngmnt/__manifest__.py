# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'NX Activity Dashboard Management',
    'version': '18.0.1.0.0',
    'category': 'Extra Tools',
    'summary': """Extended Activity Dashboard with Access Rights and Team Management.""",
    'description': """Extended Activity Dashboard Management module that adds:
    - Access rights for own activities, team activities, and all activities
    - Team-based activity filtering
    - Manager access to team activities
    - Enhanced dashboard with role-based views""",
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': ['activity_dashboard_mngmnt', 'hr'],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'views/mail_activity_views.xml',
        'views/activity_dashboard_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'nx_activity_dashboard_mngmnt/static/src/css/dashboard.css',
            'nx_activity_dashboard_mngmnt/static/src/xml/activity_dashboard_template.xml',
            'nx_activity_dashboard_mngmnt/static/src/js/activity_dashboard.js',
        ],
    },
    'images': ['static/description/icon.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'LGPL-3',
}
