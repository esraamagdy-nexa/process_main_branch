# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'NX Project Integration',
    'version': '18.0.1.0.0',
    'category': 'Sales',
    'summary': 'Integrate project field across sales, delivery, invoicing, payments, and purchase modules',
    'description': """
NX Project Integration
======================

This module integrates project field across various Odoo modules:

Features:
---------
* Sales: Move project_id field after payment_term_id and include in printouts
* Delivery: Set project field default from quotation/order and include in printouts
* Customer Invoice: Add project field to form view and set default in analytic
* Payment: Add project field to form view and set default in analytic and journal entry
* Vendor Bill: Add project field to form view and set default in analytic and journal entry
* Journal Entry: Add project field to form view and set default in analytic
* Purchase Agreements: Add project field to form view and set default in analytic and PO
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'base',
        'sale',
        'sale_project',
        'stock',
        'account',
        'purchase',
        'purchase_requisition',
        'project',
        'analytic',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/stock_picking_views.xml',
        'views/account_move_views.xml',
        'views/account_payment_views.xml',
        'views/account_journal_entry_views.xml',
        'views/purchase_agreement_views.xml',
        'views/purchase_order_views.xml',
        'reports/sale_order_report.xml',
        'reports/delivery_slip_report.xml',
        'reports/picking_operations_report.xml',
        'reports/invoice_report.xml',
        'reports/payment_report.xml',
        'reports/journal_entry_report.xml',
        'reports/purchase_agreement_report.xml',
    ],
    'images': ['static/description/icon.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'LGPL-3',
}
