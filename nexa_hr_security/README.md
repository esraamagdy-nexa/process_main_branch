# Nexa HR Security Groups

## Overview
This module provides centralized security groups for all HR modules in the proces project. It implements three hierarchical security groups that control access to HR records across all HR-related modules.

## Security Groups

### 1. HR Employee
- **Access Level**: Own Records Only
- **Description**: Employees can view only their own records
- **Domain**: `[('employee_id.user_id', '=', user.id)]` or equivalent

### 2. HR Manager
- **Access Level**: Department Records
- **Description**: Managers can view all records in their department and direct reports
- **Domain**: Includes:
  - Own records
  - Records of employees in their department (if they are department manager)
  - Records of direct reports (if they are direct manager)

### 3. HR Admin
- **Access Level**: All Records
- **Description**: HR Admins can view all records for all employees
- **Domain**: `[(1, '=', 1)]` (all records)

## Modules Covered

This security module applies to the following HR modules:

1. **Loan Management** (`nexa_hr_loan_management`)
   - `hr.employee.loan`
   - `hr.loan.installment`

2. **Timeoff** (`hr_holidays`)
   - `hr.leave`

3. **Attendances** (`hr_attendance`)
   - `hr.attendance`

4. **Employees** (`hr`)
   - `hr.employee`

5. **Contracts** (`hr_contract`)
   - `hr.contract`

6. **Clearance** (`nx_hr_employee_clearance`)
   - `hr.clearance.request`
   - `hr.clearance.line`

7. **Employee Transfers** (`nx_hr_employee_transfer`)
   - `employee.transfer`

8. **Payroll** (`hr_payroll`)
   - `hr.payslip`
   - `hr.payslip.run`

9. **Appraisals** (`hr_appraisal` - if installed)
   - `hr.appraisal`

10. **Salary Modifications** (`nexa_hr_salary_modification`)
    - `nexa.hr.salary.modification`

## Installation

1. Place the module in your Odoo addons directory
2. Update the addons list in Odoo
3. Install the module from Apps menu
4. Assign users to the appropriate security groups:
   - Settings → Users & Companies → Users
   - Select a user
   - Go to Access Rights tab
   - Assign to "HR Employee", "HR Manager", or "HR Admin" group

## Usage

### Assigning Groups

1. Navigate to **Settings → Users & Companies → Users**
2. Select a user
3. Go to **Access Rights** tab
4. Check the appropriate group:
   - **HR Employee**: For regular employees
   - **HR Manager**: For department managers
   - **HR Admin**: For HR administrators

### Group Hierarchy

The groups follow a hierarchy:
- **HR Admin** includes **HR Manager** (can see all records)
- **HR Manager** includes **HR Employee** (can see department records)
- **HR Employee** (can see own records only)

## Technical Details

### Record Rules

Each model has three record rules:
1. **Employee Rule**: Restricts access to own records
2. **Manager Rule**: Allows access to department and direct reports
3. **Admin Rule**: Allows access to all records

### Manager Domain Logic

The manager domain includes:
- Own records: `('employee_id.user_id', '=', user.id)`
- Department records: `('employee_id.department_id.manager_id.user_id', '=', user.id)`
- Direct reports: `('employee_id.parent_id.user_id', '=', user.id)`

## Dependencies

- `base`
- `hr`
- `hr_contract`
- `hr_holidays`
- `hr_attendance`
- `hr_payroll`
- `nexa_hr_loan_management`
- `nx_hr_employee_clearance`
- `nx_hr_employee_transfer`
- `nexa_hr_salary_modification`

**Note**: `hr_appraisal` rules are included but will only work if the module is installed.

## License

LGPL-3

