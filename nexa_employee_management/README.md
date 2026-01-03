# Nexa Employee Management

A comprehensive Odoo 18 module that enhances employee management with advanced status tracking, badge-based search functionality, and seamless integration across HR modules.

## Overview

The Nexa Employee Management module extends Odoo's base HR functionality with intelligent employee status computation, enhanced search capabilities, and improved user interface elements. It provides a unified experience across all HR modules with consistent badge-based employee identification.

## Key Features

### 🏷️ Badge-Based Employee Identification
- **Badge ID (رقم الاشارة)**: Numerical employee identification system
- **Cross-Module Search**: Search employees by badge ID in all HR modules
- **Numerical Sorting**: Proper integer-based sorting from small to large
- **Validation**: Badge ID must contain only numbers

### 📊 Employee Status Management
- **Automatic Status Computation**: Real-time status based on leave records
- **Three Status Types**:
  - **في الاجازة (In Leave)**: Employee on validated leave
  - **في الخدمة (In Service)**: Employee working normally
  - **متغيب (Absent)**: Employee absent (extensible for custom modules)
- **hr_holidays Integration**: Uses existing `is_absent` and `current_leave_state` fields
- **Future-Ready**: Placeholder for custom absence tracking modules

### 💼 Contract Integration
- **Contract Type Display**: Shows current contract type in employee records
- **Total Salary Calculation**: Automatic computation of wage + allowances
- **Allowance Integration**: Works with nexa_fields_contract allowance fields
- **Cost Calculations**: Enhanced yearly cost computations including allowances

### 🔍 Enhanced Search & Views
- **Multi-Field Search**: Search by name, badge ID, or analytic account
- **Improved Tree Views**: Organized display with relevant fields
- **Filter Options**: Filter by employee status, contract type, analytic account
- **Group By Options**: Group employees by various criteria
- **Search Panel**: Quick filtering by analytic account

### 🌐 Bilingual Support
- **Arabic Names**: Uses base `name` field for Arabic employee names
- **English Names**: Integration with `name_english` from nexa_fields_employee
- **Bilingual Display**: Proper support for Arabic/English environments

## Technical Architecture

### Models Enhanced

#### `hr.employee`
```python
# Key Fields Added:
- contract_type_id: Related field from current contract
- employee_status: Computed status (in_leave/in_service/absent)
- barcode_int: Integer representation of badge ID for sorting
```

#### `hr.contract`
```python
# Key Fields Added:
- total_salary: Computed wage + allowances
- employee_barcode_int: Related employee badge ID
```

#### `hr.leave`
```python
# Key Fields Added:
- employee_barcode_int: Related employee badge ID for search
```

#### `hr.expense`
```python
# Key Fields Added:
- employee_barcode_int: Related employee badge ID for search
```

### Status Computation Logic

The employee status is computed using existing hr_holidays fields:

```python
@api.depends('is_absent', 'current_leave_state')
def _compute_employee_status(self):
    for employee in self:
        if employee.is_absent and employee.current_leave_state == 'validate':
            employee.employee_status = 'in_leave'
        elif hasattr(employee, '_is_employee_absent') and employee._is_employee_absent():
            employee.employee_status = 'absent'
        else:
            employee.employee_status = 'in_service'
```

### Badge ID Validation

```python
@api.constrains('barcode')
def _check_barcode_is_integer(self):
    for employee in self:
        if employee.barcode and not employee.barcode.isdigit():
            raise ValidationError("Badge ID must contain only numbers.")
```

## Installation

### Prerequisites
- Odoo 18.0
- Required modules:
  - `hr` (Human Resources)
  - `hr_contract` (Employee Contracts)
  - `hr_holidays` (Leave Management)
  - `hr_expense` (Expense Management)
  - `hr_contract_salary` (Enterprise - for salary management)
  - `analytic` (Analytic Accounting)
  - `mail` (Mail Thread)
  - `nexa_fields_employee` (NEXA Employee Fields)
  - `nexa_fields_contract` (NEXA Contract Fields)

### Installation Steps
1. Place the module in your Odoo addons directory
2. Update the addons list: `./odoo-bin -u all -d your_database`
3. Install the module from Apps menu
4. Restart Odoo server if needed

## Configuration

### Initial Setup
1. **Badge ID Configuration**:
   - Go to Employees → Employees
   - Set numerical badge IDs for all employees
   - Ensure badge IDs are unique and contain only numbers

2. **Contract Types**:
   - Configure contract types in HR → Configuration → Contract Types
   - Assign contract types to employee contracts

3. **Analytic Accounts**:
   - Set up analytic accounts in Accounting → Configuration → Analytic Accounts
   - Link employees to analytic accounts via projects or directly

## Usage Guide

### Employee Management

#### Employee Records
1. Navigate to **Employees → Employees**
2. Open any employee record
3. Key information available:
   - **Badge ID**: Numerical identifier (validated)
   - **Contract Type**: From current contract (read-only)
   - **Employee Status**: Automatically computed (read-only)
   - **Arabic/English Names**: Bilingual support

#### Employee Tree View
The enhanced tree view displays:
- **Badge ID**: First column with numerical sorting
- **Arabic Name**: Employee name in Arabic
- **English Name**: Employee name in English
- **Job Position**: Current job title
- **Work Permit Job**: Job position for work permit
- **Direct Manager**: Employee's manager
- **Optional Fields**: Analytic account, ID numbers, passport info, etc.

### Search Functionality

#### Employee Search
- **By Name**: Search Arabic or English names
- **By Badge ID**: Search using numerical badge ID
- **By Analytic Account**: Find employees by project/account

#### Cross-Module Search
- **Leaves**: Search leaves by employee badge ID
- **Expenses**: Search expenses by employee badge ID  
- **Contracts**: Search contracts by employee badge ID

### Status Tracking

#### Automatic Status Updates
- **In Leave**: Automatically set when employee has validated leave
- **In Service**: Default status for active employees
- **Absent**: Extensible for custom absence tracking

#### Status Filters
Use filters to view employees by status:
- Filter by "In Leave" to see employees on leave
- Filter by "In Service" to see active employees
- Filter by "Absent" to see absent employees

### Contract Management

#### Total Salary Calculation
- Automatically computed as: `wage + total_allowances`
- Includes all allowances from nexa_fields_contract:
  - Housing allowance
  - Transportation allowance
  - Meal allowance
  - Mobile/Internet allowance
  - Other allowances

#### Contract Views
- Enhanced form view shows total salary
- Tree view includes total salary column
- Search by employee badge ID available

## View Customizations

### Employee Tree View Structure

**Always Visible Fields:**
- Badge ID (رقم الاشارة) - with numerical sorting
- Arabic Name (اسم الموظف بالعربي)
- English Name (اسم الموظف بالانجليزي)
- Job Position (الوظيفية الفعلية)
- Work Permit Job (الوظيفية في اذن العمل)
- Direct Manager (المدير المباشر)

**Optional Fields (can be shown/hidden):**
- Analytic Account (الحساب تحليلي)
- ID Number (رقم الهوية)
- Passport Number (رقم جواز السفر)
- Bank Account (الحساب البنكي)
- Sponsor File (ملف الاقامة)
- ID Expiration Date (تاريخ انتهاء صلاحية الهوية)
- Work Permit Expiration Date (تاريخ الانتهاء صلاحية العمل)
- Contract Type
- Employee Status

### Hidden Fields
The following base fields are hidden for cleaner UI:
- Work Phone
- Work Email
- First Contract Date
- Company ID (in multi-company, shown when needed)
- Department ID
- Activity fields

## Integration Details

### hr_holidays Integration
Leverages existing fields from hr_holidays module:
- `is_absent`: Boolean indicating if employee is absent today
- `current_leave_state`: Current leave validation state
- `leave_date_from`: Leave start date
- `leave_date_to`: Leave end date
- `current_leave_id`: Current leave type

### nexa_fields_employee Integration
Uses extended employee fields:
- `name_english`: Employee name in English
- `analytic_account_id`: Employee's analytic account
- `selected_sponsor_id`: Employee sponsor
- `selected_profession_id`: Work permit profession
- `passport_expiration_date`: Passport expiration date

### nexa_fields_contract Integration
Uses extended contract fields:
- `housing_allowance`: Housing allowance amount
- `transportation_allowance`: Transportation allowance
- `meal_allowance`: Meal allowance
- `mobile_internet_allowance`: Mobile/Internet allowance
- `other_allowances`: Other allowances
- `total_allowances`: Computed total of all allowances

## Extensibility

### Future Absence Tracking
The module provides a placeholder method for custom absence tracking:

```python
def _is_employee_absent(self):
    """
    Placeholder method for future custom module to determine if employee is absent.
    This method should be overridden by a custom module that handles absence tracking.
    """
    return False
```

### Custom Status Types
The employee status field can be extended with additional status types by inheriting the model and extending the selection field.

### Additional Search Fields
New search fields can be added by extending the search views in custom modules.

## Troubleshooting

### Common Issues

#### Badge ID Validation Error
**Problem**: "Badge ID must contain only numbers" error
**Solution**: Ensure all employee badge IDs contain only numerical characters (0-9)

#### Status Not Updating
**Problem**: Employee status not reflecting leave status
**Solution**: Check that hr_holidays module is properly installed and leave records are validated

#### Missing Fields in Views
**Problem**: Some fields not visible in employee tree view
**Solution**: Use the column visibility options to show/hide optional fields

#### Search Not Working
**Problem**: Badge ID search not finding employees
**Solution**: Ensure badge IDs are set and contain only numbers

### Performance Considerations

- Badge ID integer field is stored for optimal sorting performance
- Employee status is computed and stored to avoid real-time calculations
- Related fields are properly indexed for search performance

## Development Notes

### Code Structure
```
nexa_employee_management/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── hr_employee.py      # Employee model enhancements
│   ├── hr_contract.py      # Contract model enhancements
│   ├── hr_leave.py         # Leave model enhancements
│   └── hr_expense.py       # Expense model enhancements
├── views/
│   ├── hr_employee_views.xml
│   ├── hr_contract_views.xml
│   ├── hr_leave_views.xml
│   └── hr_expense_views.xml
├── security/
│   └── ir.model.access.csv
├── static/
│   └── description/
│       └── icon.png
└── README.md
```

### Field Dependencies
- Employee status depends on hr_holidays fields
- Contract type depends on current contract
- Total salary depends on wage and allowances
- Badge integer depends on badge string

### Database Impact
- Adds computed and related fields (stored)
- No new models created
- Minimal database schema changes
- Uses existing Odoo infrastructure

## Support & Maintenance

### Version Compatibility
- Designed for Odoo 18.0
- Compatible with Enterprise and Community editions
- Requires hr_contract_salary for full functionality

### Updates & Migrations
- Module follows Odoo's standard migration patterns
- Computed fields automatically recalculate on upgrade
- View inheritance ensures compatibility with base updates

### Support Channels
- NEXA Solutions: https://www.nexa-solutions.com
- Module Developer: Hassan Haridy

## License

This module is licensed under LGPL-3.0.

## Credits

- **Developer**: Hassan Haridy
- **Company**: NEXA Solutions
- **Contributors**: NEXA Solutions Team

---
