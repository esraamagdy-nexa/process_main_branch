# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Stock Return Slip Report Custom',
    'version': '18.0.1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Customize return slip report with project, responsible, and other fields',
    'description': """
Stock Return Slip Report Customization
=======================================
This module adds the following fields to the return slip report:
* Project
* Responsible
* Source Document
* Destination Location
* Receive From
* Operations Returned (detailed line items)
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'stock',
        'nexa_stock_custom',  # This module adds project_id to stock.picking
    ],
    'data': [
        'report/stock_return_slip_report.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}

