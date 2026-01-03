# Nexa HR Salary Modification Module

## Overview
This Odoo module provides a comprehensive employee salary modification system with approval workflow. It integrates with the HR module and allows HR managers to modify employee salaries and allowances with proper approval processes.

## Features

### Core Functionality
- **Employee Salary Modification Screen**: Integrated within the HR module
- **Approval Workflow**: Three-level approval system (Direct Manager → HR → Final Approval)
- **Salary & Allowance Management**: Track current and new values with change calculations
- **Execution Date Tracking**: Schedule modifications for future dates
- **Reason Documentation**: Required reason field for all modifications

### Views
- **Tree View**: List all salary modifications with status indicators
- **Form View**: Detailed form with approval workflow buttons
- **Search View**: Advanced filtering and grouping options
- **Employee Integration**: Extended employee views with salary information

### Approval Process
1. **Draft**: Initial creation state
2. **Manager Approval**: Direct manager reviews and approves/rejects
3. **HR Approval**: HR manager final review and approval
4. **Approved**: Modification applied to employee record
5. **Rejected**: Modification rejected with notification

### Additional Features
- **Print Reports**: Professional PDF reports with external layout
- **Email Notifications**: Automatic notifications for approval requests
- **Security Rules**: Role-based access control
- **Audit Trail**: Complete modification history tracking

## Installation

1. Place the module in your Odoo addons directory
2. Update the addons list in Odoo
3. Install the module from Apps menu
4. Configure user access rights as needed

## Configuration

### User Access Rights
- **HR Users**: Can create and view their own modifications
- **HR Managers**: Can approve/reject modifications and view all records
- **Direct Managers**: Can approve/reject modifications for their subordinates

### Security Groups
- `hr.group_hr_user`: Basic access to create modifications
- `hr.group_hr_manager`: Full access to all modifications

## Usage

### Creating a Salary Modification
1. Navigate to **HR → Salary Modifications → Salary Modifications**
2. Click **Create** button
3. Select the employee
4. Enter new salary and/or allowances
5. Set execution date
6. Provide reason for modification
7. Submit for manager approval

### Approval Process
1. **Direct Manager** receives notification and reviews
2. Manager approves or rejects the modification
3. If approved, moves to HR approval stage
4. **HR Manager** reviews and gives final approval
5. Modification is applied to employee record

### Reports
- Access print functionality from the form view
- Professional PDF layout with company branding
- Complete modification details and approval history

## Technical Details

### Models
- `nexa.hr.salary.modification`: Main salary modification model
- Extended `hr.employee` model with allowances field

### Dependencies
- `base`: Core Odoo functionality
- `hr`: Human Resources module
- `hr_holidays`: Time Off module integration
- `mail`: Communication and notifications
- `report_xml`: Report generation

### Fields
- **Employee Information**: Employee, department, manager details
- **Current Values**: Current salary and allowances
- **New Values**: Proposed salary and allowances
- **Changes**: Calculated differences and totals
- **Approval**: Status, dates, and approver information
- **Metadata**: Creation date, currency, company

## Customization

### Adding New Approval Levels
1. Extend the state selection field
2. Add corresponding approval methods
3. Update workflow logic
4. Modify views and reports

### Custom Fields
1. Add fields to the main model
2. Update views to display new fields
3. Include in reports if needed
4. Update security rules if required

### Workflow Modifications
1. Modify approval methods
2. Update state transitions
3. Customize notification logic
4. Adjust security rules

## Troubleshooting

### Common Issues
- **Permission Denied**: Check user access rights and security groups
- **Missing Manager**: Ensure employee has direct manager assigned
- **HR Manager Not Found**: Verify HR department and manager configuration
- **Report Generation Error**: Check report template and paper format settings

### Debug Mode
Enable debug mode to see detailed error messages and traceback information.

## Support

For technical support or customization requests, please contact the development team.

## Version History

- **v1.0.0**: Initial release with basic functionality
  - Core salary modification system
  - Three-level approval workflow
  - Basic reporting functionality

## License

This module is licensed under LGPL-3.
