# -*- coding: utf-8 -*-
{
    'name': "Nexa Purchase Order Report",

    'summary': "Customize Nexa Purchase Order Report (AR)",

    'author': "NEXA",
    'category': 'purchase',
    'version': '18.0',

    'depends': ['purchase', 'project', 'purchase_request'],
    'data': [
        'views/project_views.xml',
        'reports/purchase_order_report_actions.xml',
        'reports/purchase_order_template.xml',
        'reports/purchase_order_report_arabic_template.xml',
        'reports/purchase_order_report_english_template.xml',
        'reports/report_purchaseorder_document.xml',
    ],
}

