{
    'name': 'Nexa Account Dashboard For Draft',
    'version': '18.0',
    "author": "NEXA",
    'summary': 'Show draft and Unposted entries in accounting dashboard',
    'description': """
        Show draft bills, invoices and journal entries in the accounting dashboard.
        - Displays draft miscellaneous entries
        - Displays draft Vendor bills and Customer invoices
    """,
    'category': 'Accounting',
    'depends': ['account'],
    'data': [
        'views/account_journal_dashboard_views.xml',
    ],
}
