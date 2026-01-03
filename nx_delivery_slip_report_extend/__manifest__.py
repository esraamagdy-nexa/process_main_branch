# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Delivery Slip Report Extended',
    'version': '18.0.1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Extend delivery slip report with project, responsible, and location fields',
    'description': """
Delivery Slip Report Extended
============================
This module extends the delivery slip report by adding the following fields:
* Project (project_id)
* Responsible (user_id)
* Source Location (location_id)
* Destination Location (location_dest_id)
* Source Document (origin)
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'stock',
        'nexa_stock_custom',  # This module adds project_id to stock.picking
    ],
    'data': [
        'report/delivery_slip_report_extended.xml',
    ],
    'assets': {
        'web.report_assets_common': [
            'nx_delivery_slip_report_extend/static/src/css/delivery_slip_rtl.css',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
