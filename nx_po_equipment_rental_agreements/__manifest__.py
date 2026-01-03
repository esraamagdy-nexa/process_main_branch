# -*- coding: utf-8 -*-
{
    'name': "Nexa Purchase Order Equipment Rental",

    'summary': "Custom Purchase Order Equipment Rental",

    'author': "NEXA",
    'category': 'purchase',
    'version': '18.1',

    'depends': ['purchase','purchase_order_type','account','stock', 'purchase_order_type_dashboard'],

    'data': [
        'views/purchase_order_type_views.xml',
        'views/purchase_order_views.xml',
        'views/account_move_views.xml',
        'views/stock_picking_views.xml',
        'views/purchase_order_type_dashboard_views.xml',
        'data/data.xml',
    ],
}
