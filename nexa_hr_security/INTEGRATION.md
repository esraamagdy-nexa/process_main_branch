# HR Security Groups Integration Guide

## Overview

This module provides centralized security groups that work **alongside** existing module-specific groups. The integration is designed to be non-intrusive and complementary.

## Existing Groups in HR Modules

### 1. Loan Management (`nexa_hr_loan_management`)
- `group_hr_loan_management` - Full access to loan management
- `group_loan_first_approve` - First level approval
- `group_loan_second_approve` - Second level approval
- Uses: `hr.group_hr_user`, `hr.group_hr_manager`

### 2. Employee Transfer (`nx_hr_employee_transfer`)
- `group_transfer_hr_project` - Transfer HR Project access
- `group_transfer_hr_officer` - Transfer HR Officer access

### 3. Salary Modification (`nexa_hr_salary_modification`)
- Uses: `base.group_user`, `hr.group_hr_user`, `hr.group_hr_manager`

### 4. Clearance (`nx_hr_employee_clearance`)
- Uses: `hr.group_hr_user`, `hr.group_hr_manager`

## Our Centralized Groups

### HR Employee
- **Purpose**: View only own records
- **Implies**: `base.group_user`
- **Works with**: All existing groups

### HR Manager
- **Purpose**: View all records in department
- **Implies**: `group_hr_employee`
- **Works with**: All existing groups

### HR Admin
- **Purpose**: View all records for all employees
- **Implies**: `group_hr_manager`, `hr.group_hr_user`, `hr.group_hr_manager`
- **Works with**: All existing groups

## Integration Strategy

### 1. Non-Conflicting Approach
Our record rules work **in addition to** existing rules:
- Existing modules' rules still apply to their groups
- Our rules apply to our centralized groups
- Both can coexist without conflict

### 2. Group Hierarchy
```
HR Admin
  ├── HR Manager (department access)
  │     └── HR Employee (own records)
  └── hr.group_hr_manager (standard Odoo)
       └── hr.group_hr_user (standard Odoo)
```

### 3. Record Rules Behavior
- **Employee Group**: Restricts to own records
- **Manager Group**: Allows department + direct reports
- **Admin Group**: Allows all records (overrides restrictions)

### 4. Working with Module-Specific Groups

#### Loan Management
- Users with `group_hr_loan_management` can still manage loans
- Users with our `group_hr_admin` can also see all loans
- Approval groups (`group_loan_first_approve`, `group_loan_second_approve`) remain functional

#### Employee Transfer
- Users with `group_transfer_hr_project` or `group_transfer_hr_officer` keep their access
- Users with our `group_hr_admin` can see all transfers

## Usage Recommendations

### For New Implementations
1. Use our centralized groups (`HR Employee`, `HR Manager`, `HR Admin`)
2. Assign users to appropriate level
3. Module-specific functional groups (like approval groups) can be assigned separately

### For Existing Implementations
1. Keep existing groups assigned to users
2. Add our centralized groups for unified access control
3. Users can have both types of groups simultaneously

### Best Practice
- **Regular Employees**: Assign `HR Employee` group
- **Department Managers**: Assign `HR Manager` group
- **HR Administrators**: Assign `HR Admin` group
- **Functional Roles**: Keep module-specific groups (e.g., `group_loan_first_approve`)

## Example Scenarios

### Scenario 1: Employee Access
- User has: `HR Employee` group
- Can see: Only their own records across all HR modules
- Cannot see: Other employees' records

### Scenario 2: Manager Access
- User has: `HR Manager` group
- Can see: All records in their department + direct reports
- Can also: Have module-specific groups for approvals

### Scenario 3: Admin Access
- User has: `HR Admin` group
- Automatically gets: `hr.group_hr_user` and `hr.group_hr_manager`
- Can see: All records for all employees
- Can also: Have module-specific functional groups

## Migration Notes

If you want to migrate from existing groups to centralized groups:

1. **Do NOT remove existing groups** - They may be used in views/buttons
2. **Add our groups** to users alongside existing groups
3. **Test access** to ensure everything works
4. **Gradually migrate** users to centralized groups if desired

## Compatibility

✅ **Fully Compatible** with:
- `nexa_hr_loan_management` groups
- `nx_hr_employee_transfer` groups
- `nexa_hr_salary_modification` (uses standard HR groups)
- `nx_hr_employee_clearance` (uses standard HR groups)
- Standard Odoo HR groups (`hr.group_hr_user`, `hr.group_hr_manager`)

## Questions?

If you need to integrate with additional modules or have specific requirements, the security rules can be extended to work with any module-specific groups.

