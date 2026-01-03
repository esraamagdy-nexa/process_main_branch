# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Purchase Agreement Quantity Preserve',
    'version': '18.0.1.0.0',
    'category': 'Purchase',
    'summary': 'Preserve product quantities from purchase agreements in quotations',
    'description': """
Nexa Purchase Agreement Quantity Preserve
====================================

This module preserves product quantities from purchase agreements when creating new quotations.

Features:
---------
* Automatically transfers quantities from purchase agreement to new purchase orders/quotations
* Prevents quantity reset to zero when creating orders from agreements
* Maintains agreement quantities in purchase order lines
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'purchase',
        'purchase_requisition',
    ],
    'data': [   
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}

