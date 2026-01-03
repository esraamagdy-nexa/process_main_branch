# Delivery Slip Report Extended

## Overview
This module extends the delivery slip report (`stock.report_delivery_document`) by adding additional tracking fields and information below the existing content.

## Features
The module adds the following fields to the delivery slip report:

1. **Project**: Links the delivery operation to a specific project (from nexa_stock_custom module)
2. **Responsible**: Shows the person responsible for the delivery operation (uses existing user_id field from stock base)
3. **Source Location**: Shows the source location of the delivery
4. **Destination Location**: Shows the destination location of the delivery
5. **Source Document**: Displays the original document reference

## Installation
1. Copy this module to your Odoo addons directory
2. Update the apps list in Odoo
3. Install the module "Delivery Slip Report Extended"

## Dependencies
- stock
- nexa_stock_custom (for project_id field)

## Usage
Once installed, the delivery slip report will automatically display the additional fields when printing a delivery slip.

The fields can be filled in on the stock picking form:
- **Project**: Select from available projects (added by nexa_stock_custom)
- **Responsible**: Uses the standard "Responsible" field (user_id) from Odoo stock base module
- **Source Location**: Automatically set based on the picking operation
- **Destination Location**: Automatically set based on the picking operation
- **Source Document**: Shows the origin reference of the picking

## Technical Details
- Module name: `nx_delivery_slip_report_extend`
- Version: 18.0.1.0.0
- License: LGPL-3
- Inherits: `stock.report_delivery_document`
- No new fields added - uses existing fields from base modules:
  - `project_id` from nexa_stock_custom
  - `user_id` from stock base
  - `location_id` from stock base
  - `location_dest_id` from stock base
  - `origin` from stock base

## Author
NEXA

## Changelog

### Version 18.0.1.0.0
- Initial release
- Extends `stock.report_delivery_document` template
- Adds Additional Information section with Project, Responsible, Source Document, Source Location, and Destination Location
- Uses existing fields from base modules
