# -*- coding: utf-8 -*-
{
    'name': "Nexa HR Attendance Project Analytics",

    'summary': "Add project and analytics distribution to HR attendance and payslip",

    'author': "NEXA",

    'category': 'hr',
    'version': '18.0',

    'depends': ['hr', 'hr_attendance', 'hr_payroll', 'project'],

    'data': [
        # 'security/ir.model.access.csv',
        'views/hr_attendance_views.xml',
        'views/hr_payslip_views.xml',
        'views/hr_payslip_run.xml',
        'wizard/hr_payslip_employees_views.xml',
        'report/report_payslip_templates_views.xml',
        'data/data.xml',
    ],
}
