# Nexa Stock Keeper Location

This module adds a 'Stock Keeper' field to stock locations and implements validation logic for Internal Transfers, Receipts, and Deliveries.

## Features

1. **Stock Keeper Field**: Adds a many2many field to stock.location model to assign multiple users as Stock Keepers for each location.

2. **Internal Transfer Validation**: Only users assigned as Stock Keepers to the destination location can validate Internal Transfers.

3. **Receipt Validation**: Only users assigned as Stock Keepers to the destination location can validate Receipts (Incoming Transfers).

4. **Delivery Validation**: Only users assigned as Stock Keepers to the source location can validate Deliveries (Outgoing Transfers).

5. **Quantity Validation**: Prevents receiving more quantity than originally demanded in purchase orders. When validating receipts, the system checks that the total received quantity across all move lines doesn't exceed the original demand quantity from the purchase order line.

6. **Enhanced UI**: 
   - Shows destination stock keepers for Internal Transfers and Receipts
   - Shows source stock keepers for Deliveries
   - Provides clear error messages when unauthorized users attempt to validate transfers
   - Shows detailed error messages when quantity validation fails

## Usage

1. Go to Inventory > Configuration > Locations
2. Edit any location
3. Add users to the "Stock Keepers" field
4. When creating stock movements:
   - **Internal Transfers**: Only destination location Stock Keepers can validate
   - **Receipts**: Only destination location Stock Keepers can validate  
   - **Deliveries**: Only source location Stock Keepers can validate

## Technical Details

- Extends `stock.location` model with `stock_keeper_ids` field
- Extends `stock.picking` model with:
  - `dest_stock_keeper_ids` computed field (for Internal Transfers and Receipts)
  - `source_stock_keeper_ids` computed field (for Deliveries)
- Overrides `button_validate` method in `stock.picking` to check permissions for all transfer types
- Adds custom views for location and picking forms
- Implements proper error handling with user-friendly messages
- Supports three transfer types: internal, incoming (receipts), and outgoing (deliveries)

## Dependencies

- stock (Odoo core module) 