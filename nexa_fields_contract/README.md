# Nexa Fields Contract Module

This Odoo module adds custom fields to employee contracts for managing various allowances and payment methods.

## Features

The module adds the following fields to employee contracts:

### Allowances
- **Housing Allowance**: Monthly housing allowance amount
- **Transportation Allowance**: Monthly transportation allowance amount
- **Meal/Food Allowance**: Monthly meal/food allowance amount
- **Mobile/Internet Allowance**: Monthly mobile and internet allowance amount
- **Other Allowances**: Other monthly allowances amount
- **Total Allowances**: Automatically calculated sum of all allowances

### Work Permit & Payment
- **Work Permit Salary**: Salary amount for work permit purposes
- **Payment Method**: Method of salary payment (Cash, Transfer, Other)

## Installation

1. Place this module in your Odoo addons directory
2. Update the addons list in Odoo
3. Install the "Nexa Fields Contract" module from the Apps menu

## Usage

After installation, the new fields will appear in the employee contract form view under the "Salary" tab. The fields are organized into two groups:

1. **Allowances**: Contains all allowance fields with a calculated total
2. **Work Permit & Payment**: Contains work permit salary and payment method fields

## Dependencies

- hr_contract (Odoo Human Resources Contract module)

## Technical Details

- All monetary fields use the contract's currency
- Total allowances are automatically calculated and stored
- Payment method defaults to "Transfer"
- All fields are in English as requested

## Support

For support or questions, please contact the development team.
