# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Recruitment Survey',
    'version': '1.0.0',
    'category': 'Human Resources/Recruitment',
    'summary': 'Link recruitment surveys to application stages',
    'description': """
        This module provides integration between Recruitment and Survey modules:
        - Add survey selection field to application stages
        - Show smart button in applications when survey is selected for stage
        - Display application info at the start of recruitment surveys
    """,
    'author': 'Nexa',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'base',
        'hr_recruitment',
        'survey',
        'hr',
    ],
    'data': [
        'views/hr_applicant_views.xml',
        'views/hr_recruitment_stage_views.xml',
        'views/survey_user_input_views.xml',
        'views/survey_templates.xml',
    ],
    'demo': [],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
