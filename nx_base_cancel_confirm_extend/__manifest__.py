# Module Developer: Ahmed Badr
{
    'name': "Nexa Base Cancel Confirm",

    "summary": "Extends base cancel confirm Cancel Reason field",

    'author': "NEXA",


    'category': 'Uncategorized',
    'version': '18.0',

    # any module necessary for this one to work correctly
    'depends': ['purchase_request','base_cancel_confirm'],

    'data': [
        'security/ir.model.access.csv'
    ],
}

