# Nexa Asset Tracking Module

A comprehensive asset tracking extension for Odoo 18.0 Accounting Assets module that allows organizations to efficiently track, manage, and maintain their valuable assets with enhanced tracking capabilities.

## Features

### Core Functionality
- **Asset Tracking Extension**: Extends Odoo's native Accounting Assets with comprehensive tracking capabilities
- **Employee Assignment**: Assign assets to specific employees or departments
- **Transfer Management**: Easily transfer assets between employees or departments with full audit trail
- **Barcode Generation**: Automatic barcode generation for quick asset identification
- **Label Printing**: Print professional asset labels with barcodes for physical tagging
- **Mass Operations**: Bulk print labels and perform mass transfers
- **Transfer History**: Complete audit trail of all asset movements
- **Asset Status Integration**: Works with existing asset status (Draft, Running, Paused, Closed, Cancelled)
- **Reporting**: Generate comprehensive transfer reports

### Integration Features
- **Accounting Assets Integration**: Seamless integration with Odoo's Accounting Assets module
- **HR Integration**: Seamless integration with HR module for employee and department management
- **Multi-Company Support**: Full multi-company support with proper security rules
- **Mail Integration**: Email notifications and activity tracking
- **Barcode Integration**: Built-in barcode scanning and generation capabilities

## Installation

1. Copy the `nexa_asset_tracking` folder to your Odoo addons directory
2. Update the addons list in Odoo
3. Install the "Nexa Asset Tracking" module from the Apps menu
4. **Important**: After installation, upgrade the module to ensure all security access rules are properly applied
5. Assign users to the appropriate security groups:
   - **Asset Tracking User**: Can create, edit, and view asset tracking data (includes read access to employees and departments)
   - **Asset Tracking Manager**: Can delete transfers and manage tracking data

## Usage

### Accessing Assets
1. Navigate to **Accounting > Assets** (standard Odoo assets)
2. Assets now include an "Asset Tracking" section with:
   - Employee assignment
   - Department assignment
   - Assigned date
   - Barcode
   - Serial number
   - Current assignee

### Assigning Assets
1. Open an asset record from **Accounting > Assets**
2. In the **Asset Tracking** section, select the assignment type:
   - **Employee**: Assign to a specific employee
   - **Department**: Assign to a department
   - **Unassigned**: Keep asset unassigned
3. Select the employee or department
4. Set the assigned date
5. Enter barcode and serial number if needed
6. Save the changes

### Transferring Assets
1. Open an asset record from **Accounting > Assets**
2. Click the **Transfer Asset** button
3. In the transfer wizard:
   - View current assignment information
   - Select the new assignment type and assignee
   - Set the transfer date
   - Provide a reason for the transfer
   - Add any additional notes
4. Click **Transfer** to complete the process

### Printing Labels
1. Open an asset record from **Accounting > Assets**
2. Click the **Print Label** button
3. In the label wizard:
   - Select quantity of labels to print
   - Choose label format (Dymo, 2x7, 4x7, 4x12)
   - Add extra content if needed
4. Click **Confirm** to generate and print labels

### Viewing Transfer History
1. Navigate to **Accounting > Assets Transfer History**
2. View all asset transfers with details including:
   - Asset information
   - Transfer date
   - Old and new assignments
   - Transfer reason
   - User who performed the transfer

### Viewing Assets from Employee/Department Forms
1. Open any employee record from **Employees**
2. See the **Assets** button with count in the header
3. Click to view all assets assigned to that employee
4. Similarly, open department records to view assigned assets

## Security Groups

### Asset Tracking User
- Can create, edit, and view asset tracking data
- Can create and view asset transfers
- Can print asset labels
- Can read employee and department records (required for asset assignment)
- Cannot delete transfers
- Cannot modify employee or department records (read-only access)

### Asset Tracking Manager
- All permissions of Asset Tracking User
- Can delete asset transfers
- Can manage all tracking data

## Reports

### Asset Label Report
- Prints individual asset labels with barcodes
- Includes asset name, barcode, and serial number
- Supports multiple formats and quantities
- Suitable for physical asset tagging

### Asset Transfer History Report
- Comprehensive report of asset transfer history
- Includes company header and asset details
- Shows complete transfer history table
- Professional PDF format for audit purposes

## Technical Details

### Dependencies
- `base`: Core Odoo functionality
- `hr`: Human Resources module for employee and department management
- `account`: Accounting module for financial tracking
- `account_asset`: Odoo's Accounting Assets module
- `mail`: Mail module for notifications and activity tracking
- `barcodes`: Barcode generation and scanning

### Models

The module extends the following models:

- `account.asset`: Extended with asset tracking functionality
- `nexa.asset.transfer`: Asset transfer history
- `nexa.asset.transfer.wizard`: Transfer wizard
- `nexa.asset.label.wizard`: Label printing wizard
- `hr.employee`: Extended to show assigned assets
- `hr.department`: Extended to show assigned assets

### Sequences
- Barcodes: `BC` prefix with 8-digit padding
- Transfer references: `TRF` prefix with 5-digit padding

## Configuration

### Asset Tracking Fields
The module adds the following fields to account.asset:
- **Barcode**: Auto-generated unique barcode
- **Serial Number**: Asset serial number for identification
- **Assigned To Type**: Employee, Department, or Unassigned
- **Employee ID**: Assigned employee
- **Department ID**: Assigned department
- **Assigned Date**: Date of assignment
- **Current Assignee**: Computed field showing current assignee
- **Transfer History**: One2many field linking to transfer records

### Menu Integration
- **Accounting > Assets Transfer History**: View all asset transfers
- **Asset Tracking > Assets**: Access to standard Odoo assets with tracking
- **Asset Tracking > Transfers > Transfer History**: Alternative access to transfers

### Customization
You can customize the module by:
- Modifying the asset tracking fields
- Customizing report templates
- Adding custom fields to assets
- Extending transfer functionality

## Troubleshooting

### Common Issues

1. **Barcode not generating**: Ensure the barcode sequence is properly configured
2. **Transfer wizard not opening**: Check user permissions and ensure the asset is in 'Running' state
3. **Reports not printing**: Verify that the report templates are properly installed
4. **Assets not showing in employee/department forms**: Ensure assets are assigned to employees/departments
5. **"You are not allowed to access Employee records" error**: 
   - Ensure users are assigned to the "Asset Tracking User" or "Asset Tracking Manager" group
   - Upgrade the module after installation to apply security access rules
   - The module automatically grants read-only access to hr.employee and hr.department models for asset tracking users

### Support
For technical support or feature requests, please contact the development team.

## Changelog

### Version 18.0.1.0
- Redesigned to extend Odoo's Accounting Assets module
- Removed custom asset model in favor of extending account.asset
- Enhanced asset tracking with employee and department assignment
- Transfer management with comprehensive audit trail
- Barcode generation and label printing with format options
- Asset transfer history reporting
- Integration with HR module for employee and department asset views
- Multi-company support
- Security groups and access control
- Fixed: Added read access to hr.employee and hr.department models for Asset Tracking User group to prevent access errors

## License

This module is licensed under AGPL-3.0.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests. 