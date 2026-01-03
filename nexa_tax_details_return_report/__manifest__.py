# -*- coding: utf-8 -*-
# Module developed by: [Ahmed Badr]
{
    'name': "Nexa Tax Details Return Report",

    'summary': "Tax Details Return Report",

    'author': "NEXA",

    'category': 'account',
    'version': '18.0',

    'depends': ['base', 'account_accountant'],

    'data': [
        'security/ir.model.access.csv',
        'views/tax_details_wizard_views.xml',
    ],

}
