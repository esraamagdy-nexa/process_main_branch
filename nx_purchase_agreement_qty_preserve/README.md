# Purchase Agreement Quantity Preserve

## Overview

This module addresses a common issue in Odoo's purchase workflow where product quantities defined in purchase agreements (blanket orders/purchase requisitions) are reset to zero when creating new quotations from those agreements.

## Problem

In standard Odoo behavior:
1. You create a purchase agreement with products and their quantities
2. When you create a new purchase order/quotation from that agreement
3. The quantities in the new quotation default to zero
4. Users must manually re-enter quantities

## Solution

This module automatically preserves the quantities from the purchase agreement when creating new quotations:
- Quantities are transferred from agreement lines to purchase order lines
- No manual re-entry required
- Maintains data consistency between agreements and orders

## Features

- ✅ Automatic quantity transfer from purchase agreements to quotations
- ✅ Works with standard Odoo purchase agreement workflow
- ✅ Preserves product quantities and UOM
- ✅ Seamless integration with existing purchase process

## Installation

1. Copy the module to your Odoo addons directory
2. Update the apps list in Odoo
3. Install "Purchase Agreement Quantity Preserve"

## Dependencies

- `purchase` - Odoo Purchase module
- `purchase_requisition` - Purchase Agreements/Requisitions module

## Usage

1. Create a purchase agreement with products and quantities
2. Create a new quotation from the agreement
3. The quantities will automatically be populated from the agreement

## Technical Details

This module extends:
- `purchase.order` model
- `purchase.order.line` model

It overrides the `_onchange_requisition_id` method to transfer quantities when an agreement is selected.

## Version

- **Version**: 18.0.1.0.0
- **Odoo Version**: 18.0
- **License**: LGPL-3

## Author

NEXA

## Support

For support, please contact your system administrator or NEXA (www.nexa-solutions.com).

