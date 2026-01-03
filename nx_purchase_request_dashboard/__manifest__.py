# Module Developer: Ahmed Badr
{
    'name': "Nexa Purchase Request Dashboard",

    'summary': "Purchase Request Dashboard",

    'author': "NEXA",

    'category': 'purchase',
    'version': '18.0',

    'depends': [
        'purchase',
        'purchase_order_type_dashboard',
        'purchase_request',
        'purchase_request_type',
        'nx_purchase_request_extend',
        'nexa_access_rights',
    ],

    'data': [
        # 'security/ir.model.access.csv',
        'views/purchase_request_views.xml',
        'views/purchase_request_type_views.xml',
        'views/menu_purchase_request.xml'
    ],
}
