# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
# Module Developer: Amr ElAdl, Ahmed Badr
{
    "name": "Nexa GL Accounting Inventory & Analytic Distribution",
    "author": "NEXA",
    "version": "18.1",
    "summary": "GL Accounting Inventory & Analytic Distribution",
    "website": "https://www.nexa-solutions.com",
    "depends": ["stock_account", "sale_stock", "purchase_stock", "account_asset", "stock_landed_costs"],
    "data": [
        'security/security.xml',
        'views/product_category_views.xml',
        'views/stock_picking_views.xml',
        'views/stock_picking_type_views.xml',
        'views/account_asset_views.xml',
        # 'views/maintenance_equipment_views.xml',
        'views/stock_landed_cost_views.xml',
    ],
    "license": "LGPL-3",
    "installable": True,
}
