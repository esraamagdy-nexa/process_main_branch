# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Employee Documents Management',
    'version': '1.0',
    'summary': 'Manage employee documents with reminders and notifications.',
    'description': 'A module to manage employee documents, set reminders, and send notifications.',
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': ['base', 'hr', 'mail', 'documents_hr'],
    'data': [
        'security/ir.model.access.csv',
        'views/employee_document_views.xml',
        'views/employee_document_upload_views.xml',
        'views/employee_views.xml',
        'views/documents_document_views.xml',
        'views/documents_document_kanban_views.xml',
        'views/res_config_settings_views.xml',
        'data/reminder_email_template.xml',
        'data/ir_cron.xml',
    ],
    'assets': {
      'web.assets_backend': [
          'nexa_employee_documents/static/src/css/custom_styles.css',
          'nexa_employee_documents/static/src/components/**/*',
      ]
    },
    'installable': True,
    'application': True,
}