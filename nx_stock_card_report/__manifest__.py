# Copyright 2019 Ecosoft Co., Ltd. (http://ecosoft.co.th)
# Copyright 2025 NEXA (<https://www.nexa-solutions.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
# Module Developer: Hassan Haridy
{
    "name": "Stock Card Report",
    "summary": "Add stock card report on Inventory Reporting.",
    "version": "18.0.1.0.0",
    "category": "Warehouse",
    "website": "https://nexa-solutions.com",
    "author": "NEXA",
    "license": "AGPL-3",
    "depends": ["stock", "date_range", "report_xlsx_helper"],
    "data": [
        "security/ir.model.access.csv",
        "data/paper_format.xml",
        "data/report_data.xml",
        "reports/stock_card_report.xml",
        "wizard/stock_card_report_wizard_view.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "nx_stock_card_report/static/src/css/**/*",
            "nx_stock_card_report/static/src/js/**/*",
            "nx_stock_card_report/static/src/js/stock_card_report_backend.xml",
        ]
    },
    "installable": True,
}
