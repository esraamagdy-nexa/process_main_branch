# -*- coding: utf-8 -*-
# Module developed by: [Ahmed Badr]
{
    'name': "Nexa Journal Entries Print",

    'summary': "Allow to print Journal Entries report.",

    'author': "NEXA",
    'website': "nexa-solutions.com",

    'category': 'account',
    'version': '18.0',

    'depends': ['base', 'account'],

    'data': [
        'report/journal_entries_report.xml',
        'report/journal_entries_template.xml',
        'views/views.xml',
    ],
}
