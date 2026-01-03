# Stock Return Slip Report Custom

## Overview
This module extends the stock return slip report (`stock.report_return_slip`) by adding detailed tracking fields and operations information below the existing return address section.

## Features
The module adds the following fields to the return slip report:

1. **Project**: Links the return operation to a specific project (from nexa_stock_custom module)
2. **Responsible**: Shows the person responsible for the return operation (uses existing user_id field from stock base)
3. **Source Document**: Displays the original document reference
4. **Destination Location**: Shows where the returned items will be stored
5. **Receive From**: Shows the location where items are being returned from
6. **Operations Returned**: Detailed table showing all returned items with:
   - Line number
   - Product details
   - Quantity returned
   - Unit of measure
   - Source and destination locations
   - Operation status

## Installation
1. Copy this module to your Odoo addons directory
2. Update the apps list in Odoo
3. Install the module "Stock Return Slip Report Custom"

## Dependencies
- stock
- project

## Usage
Once installed, the return slip report will automatically display the additional fields when:
- The picking type is "incoming"
- The operation is a return (indicated by origin or backorder relationship)

The fields can be filled in on the stock picking form:
- **Project**: Select from available projects (added by nexa_stock_custom)
- **Responsible**: Uses the standard "Responsible" field (user_id) from Odoo stock base module

## Technical Details
- Module name: `nx_stock_return_slip_report`
- Version: 18.0.1.0.0
- License: LGPL-3
- Inherits: `stock.report_return_slip`
- No new fields added - uses existing fields from base modules:
  - `project_id` from nexa_stock_custom
  - `user_id` from stock base
  - Completely redesigns the return slip template

## Author
Nexa

## Changelog

### Version 18.0.1.0.0
- Initial release
- Extends `stock.report_return_slip` template (keeps original header and address)
- Adds Return Information section (Project, Responsible, Source Document, Dates)
- Adds Location Details section (Receive From, Destination Location, Partner, Status)
- Adds detailed Operations Returned table with all products and quantities
- Adds Original Operation Reference section for backorders
- Adds Notes and Signature sections
- Uses existing fields: project_id (nexa_stock_custom) and user_id (stock base)

