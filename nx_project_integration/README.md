# NX Project Integration Module

## Overview
This Odoo module integrates project field functionality across various modules including Sales, Delivery, Invoicing, Payments, Vendor Bills, Journal Entries, and Purchase Agreements.

## Changelog
- [ADD] nx_project_integration: internal transfer print out (#205)
- [ADD] nx_project_integration: print out purchase agreement (#221)

## Features

### 1. Sales Module
- **Field Position**: Moves `project_id` field to appear after `payment_term_id` field in sales order form
- **Printouts**: Includes project information in sales order and quotation printouts
- **Search & Filter**: Adds project field to search and filter options

### 2. Delivery Module
- **Default Project**: Automatically sets project field from related quotation or sales order
- **Form Integration**: Adds project field to delivery form view
- **Printouts**: Includes project information in delivery slip printouts

### 3. Customer Invoice
- **Form Integration**: Adds project field to invoice form view
- **Analytic Default**: Automatically sets analytic distribution based on selected project
- **Printouts**: Includes project information in invoice printouts

### 4. Payment Module
- **Form Integration**: Adds project field to payment form view
- **Analytic Default**: Sets default analytic distribution based on project
- **Journal Entry**: Automatically applies project to journal entry lines
- **Printouts**: Includes project information in payment printouts

### 5. Vendor Bill
- **Form Integration**: Adds project field to vendor bill form view
- **Analytic Default**: Sets default analytic distribution based on project
- **Journal Entry**: Automatically applies project to journal entry lines
- **Printouts**: Includes project information in vendor bill printouts

### 6. Journal Entry
- **Form Integration**: Adds project field to journal entry form view
- **Analytic Default**: Sets default analytic distribution based on project
- **Printouts**: Includes project information in journal entry printouts

### 7. Purchase Agreements
- **Form Integration**: Adds project field to purchase agreement form view
- **Analytic Default**: Sets default analytic distribution based on project
- **Purchase Order**: Automatically passes project to generated purchase orders
- **Printouts**: Includes project information in purchase agreement printouts

## Installation

1. Copy the module to your Odoo addons directory
2. Update the app list in Odoo
3. Install the "NX Project Integration" module

## Dependencies

- base
- sale
- stock
- account
- purchase
- project
- analytic

## Technical Details

### Models Extended
- `sale.order`
- `stock.picking`
- `account.move`
- `account.payment`
- `account.move.line`
- `purchase.agreement`

### Key Features
- Automatic project field population from related records
- Analytic distribution setup based on project selection
- Comprehensive printout integration
- Search and filter enhancements

## Usage

1. **Sales Orders**: Select a project when creating sales orders
2. **Deliveries**: Project is automatically inherited from sales order
3. **Invoices**: Project field is available and sets analytic distribution
4. **Payments**: Project field is available and applies to journal entries
5. **Vendor Bills**: Project field is available and sets analytic distribution
6. **Journal Entries**: Project field is available for manual entries
7. **Purchase Agreements**: Project field is available and passes to purchase orders

## Support

For issues or questions regarding this module, please contact your system administrator.
