# Nexa Employee Fields

This Odoo module extends employee records with custom fields and configuration models for PROCES company requirements.

## Features

### Employee Fields
- **Employee Name English**: A field to store employee names in English
  - Available in tree view with option to hide/show
  - Searchable in employee search view
  - Positioned after the main name field in the form view

### Project and Analytic Account Management
- **Projects**: Many2many relationship with projects assigned to employee
  - Domain filtered by company (or no company)
  - Widget: many2many_tags for easy selection
- **Analytic Account**: Computed field automatically populated from the first selected project
  - Read-only field in the UI
  - Automatically updates when projects change
  - Uses existing analytic account from project's `account_id` field

### Employee Sponsor Management
- **Employee Sponsor (ملف الاقامة - الكفيل)**: Standalone configuration model with:
  - Name (required)
  - Company (required)
  - Sponsor File No. (required)
  - Mail thread and activity tracking
  - Smart button to view linked employees
- **Employee Sponsor Selection**: Many2one field in employee records to select from configuration
- Available in HR Configuration menu for management

### Profession - Work Permit Management
- **Profession - Work Permit (اذن العمل)**: Standalone configuration model with:
  - Profession Name (required)
  - Department (required)
  - Job Location (required)
  - Company (required)
  - Mail thread and activity tracking
  - Smart button to view linked employees
- **Profession Selection**: Many2one field in employee records to select from configuration
- Available in HR Configuration menu for management

### Contract Integration
- **Automatic Analytic Account Population**: Contracts automatically populate the existing `analytic_account_id` field from the employee's selected project
- **Real-time Updates**: When employee projects change, existing contracts are automatically updated
- **Create/Write Hooks**: New contracts and contract updates automatically sync with employee's analytic account

## Installation

1. Place this module in your Odoo addons directory
2. Update the addons list in Odoo
3. Install the module from Apps menu
4. Restart Odoo server

## Usage

### Employee Records
1. Go to Employees > Employees
2. Open any employee record
3. Fill in the required information:
   - **Employee Name English**: Enter the employee's name in English
   - **Projects**: Assign projects to the employee (analytic account will be auto-populated)
   - **Employee Sponsor**: Select an employee sponsor from the dropdown
   - **Profession - Work Permit**: Select a profession from the dropdown

### Configuration
1. Go to Employees > Configuration > Employee Sponsor (ملف الاقامة - الكفيل)
   - Create and manage employee sponsors
   - View linked employees via smart button
2. Go to Employees > Configuration > Profession - Work Permit (اذن العمل)
   - Create and manage professions
   - View linked employees via smart button

### Contracts
1. Go to Employees > Contracts
2. Create a new contract or open existing one
3. Select the employee - analytic account will be automatically populated from employee's project
4. Uses the existing `analytic_account_id` field from the base contract model

## Technical Details

### Models
- `hr.employee` (inherited) - Extended with custom fields
- `hr.contract` (inherited) - Enhanced with automatic analytic account population
- `employee.sponsor` (new) - Standalone configuration model
- `profession.work.permit` (new) - Standalone configuration model

### Key Fields
- `name_english` (Char) - Employee name in English
- `project_ids` (Many2many) - Projects assigned to employee
- `analytic_account_id` (Many2one, computed) - Auto-populated from first project
- `selected_sponsor_id` (Many2one) - Selected employee sponsor
- `selected_profession_id` (Many2one) - Selected profession

### Views
- Enhanced employee form, tree, and search views
- Enhanced contract form and tree views
- Configuration views for sponsors and professions
- Menu structure in HR configuration

### Security
- Access rights for HR users and managers
- Proper model access controls for both configuration models

### Dependencies
- hr (Human Resources)
- hr_contract (Employee Contracts)
- analytic (Analytic Accounts)
- project (Project Management)
- mail (Mail Thread and Activities)

## Support

For support and questions, please contact the Nexa development team.
