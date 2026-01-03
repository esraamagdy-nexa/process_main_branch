# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy

{
    'name': 'Nexa Project Code',
    'version': '18.0.1.0.0',
    'category': 'Project',
    'summary': 'Add code field to projects with sequence functionality',
    'description': """
        This module adds a 'code' field to the project.project model.
        The code field is automatically generated using a sequence and is editable by users.
        The sequence is also editable in ir.sequence.
    """,
    'author': 'Nexa',
    'depends': ['project'],
    'data': [
        'data/ir_sequence_data.xml',
        'views/project_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
} 