# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    "name": "Nexa Stock Keeper Location",
    "author": "NEXA",
    "version": "18.0",
    "category": "Inventory",
    "summary": "Add Stock Keeper field to locations and validate Internal Transfers, Receipts, and Deliveries with quantity validation",
    "description": """
        This module adds a 'Stock Keeper' field to stock locations.
        
        **Internal Transfers**: Only users selected as Stock Keeper in the destination location 
        are allowed to validate Internal Transfers.
        
        **Receipts (Incoming Transfers)**: Only users selected as Stock Keeper in the destination location 
        are allowed to validate Receipts.
        
        **Deliveries (Outgoing Transfers)**: Only users selected as Stock Keeper in the source location 
        are allowed to validate Deliveries.
        
        **Quantity Validation**: Prevents receiving more quantity than originally demanded in purchase orders.
        When validating receipts, the system checks that the total received quantity doesn't exceed 
        the original demand quantity from the purchase order line.
        
        This ensures proper access control and authorization for all types of stock movements,
        plus prevents over-receiving of goods.
    """,
    "website": "https://www.nexa-solutions.com",
    "depends": ["stock"],
    "data": [
        'views/stock_location_views.xml',
        'views/stock_picking_views.xml',
    ],
    "license": "LGPL-3",
    "installable": True,
    "auto_install": False,
    "test": True,
} 