# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
# Module Developer: Ahmed Saeed, Ahmed Badr
{
    "name": "Nexa Purchase Request Extension",
    "author": "NEXA",
    "version": "18.0.1.0.1",
    "summary": "Extends purchase request functionality with RFQ creation and internal transfer options based on stock availability",
    "website": "https://www.nexa-solutions.com",
    "category": "Purchase Management",
    "depends": ["purchase_request"],
    "data": [
        "views/purchase_request_view.xml",
        "views/purchase_order_view.xml",
        "views/project_project_views.xml",
        "wizard/purchase_request_line_make_purchase_order_view.xml",
        "reports/report_purchase_request.xml",
    ],
    "license": "LGPL-3",
    "installable": True,
}
