# Nexa Project Code Module

This Odoo 18 module adds a 'code' field to the project.project model with sequence functionality.

## Features

- **Code Field**: Adds a unique 'code' field to projects
- **Automatic Sequence**: Codes are automatically generated using a sequence (PRJ00001, PRJ00002, etc.)
- **User Editable**: Users can edit the code field after project creation
- **Unique Constraint**: Ensures no duplicate codes across projects
- **Sequence Management**: The sequence is editable in ir.sequence
- **Multi-View Support**: Code field appears in form, tree, kanban, and quick create views

## Installation

1. Place this module in your Odoo addons directory
2. Update the addons list in Odoo
3. Install the 'Nexa Project Code' module

## Usage

### Creating a New Project
- When creating a new project, the code field will be automatically populated with the next sequence number
- The format is: PRJ + 5-digit number (e.g., PRJ00001, PRJ00002)
- Users can also manually enter a code during project creation

### Editing Project Code
- Users can edit the code field after project creation
- The system validates that the new code is unique
- If a duplicate code is entered, an error message will be displayed

### Managing the Sequence
- Go to Settings > Technical > Sequences & Identifiers
- Find the "Project Code" sequence
- You can modify the prefix, padding, next number, etc.

## Technical Details

### Model Extension
- Extends `project.project` model
- Adds `code` field with validation
- Overrides `create` and `write` methods for sequence handling
- Implements `@api.constrains` for uniqueness validation

### Sequence Configuration
- Sequence code: `project.project.code`
- Default prefix: `PRJ`
- Default padding: `5` digits
- Starts from: `1`
- Increment: `1`

### Views
- **Form View**: Code field appears before the label_tasks field
- **Tree View**: Code column added before the display_name
- **Kanban View**: Code displayed with tag icon before partner_name
- **Quick Create Form**: Code field added after name field with placeholder
- **Simplified Form**: Code field in a group after name field

## Files Structure

```
nexa_project_code/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── project.py
├── views/
│   └── project_views.xml
├── data/
│   └── ir_sequence_data.xml
├── static/
│   └── description/
│       └── icon.png
└── README.md
```

## Dependencies

- Odoo 18.0
- project module

## License

LGPL-3

## Developer

Module Developer: Hassan Haridy
Company: NEXA (<https://www.nexa-solutions.com>) 