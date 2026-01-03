# -*- coding: utf-8 -*-
{
    'name': "Nexa HR Project Auto Create Salary Rules",

    'summary': "Auto Create Projects Salary Rules",

    'author': "NEXA",

    'category': 'hr',
    'version': '18.0',

    'depends': ['hr', 'hr_attendance', 'hr_payroll', 'project'],

    'data': [
        # 'security/ir.model.access.csv',
        'views/project_project_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
}
