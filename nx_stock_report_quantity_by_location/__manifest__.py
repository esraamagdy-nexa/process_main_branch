# Copyright 2019-25 ForgeFlow, S.L.
# Copyright 2025 NEXA (<https://www.nexa-solutions.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
# Module Developer: Hassan Haridy
{
    "name": "Stock Report Quantity By Location",
    "summary": "Stock Report Quantity By Location",
    "version": "18.0.1.0.1",
    "author": "ForgeFlow, Odoo Community Association (OCA), NEXA",
    "website": "https://nexa-solutions.com",
    "category": "Warehouse Management",
    "license": "AGPL-3",
    "depends": ["product", "stock"],
    "data": [
        "wizards/stock_report_quantity_by_location_views.xml",
        "security/ir.model.access.csv",
    ],
    "installable": True,
}
