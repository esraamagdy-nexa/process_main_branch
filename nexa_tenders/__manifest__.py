# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Tenders Management',
    'version': '18.0.2.0.1',
    'category': 'Operations',
    'summary': 'Manage tenders with master divisions, sub-divisions, and items',
    'description': """
        This module provides comprehensive tender management functionality:
        
        **Master Divisions:**
        - Dynamic master division management with predefined CSI divisions
        - Sub-division and division item management
        - Flexible model mapping for different tender types
        
        **Tender Management:**
        - Complete tender lifecycle management
        - Dynamic view generation based on division types
        
        **Features:**
        - Predefined CSI division data
        - Dynamic model creation and method patching
        - Comprehensive security and access control
        - Integration with product, UOM, and accounting modules
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'base',
        'mail',
        'product',
        'uom',
        'account',
        'project',
        'sale',
        'sale_stock',
        'nexa_access_rights',
    ],
    'data': [
        'data/sequences.xml',
        'data/csi_divisions.xml',
        'security/nexa_tenders_security.xml',
        'security/ir.model.access.csv',
        'views/tender_views.xml',
        'views/tender_dashboard_views.xml',
        # 'views/unified_management_views.xml',
        'views/tender_menu.xml',
        'views/master_division_views.xml',
        'views/sub_division_views.xml',
        'views/division_item_views.xml',
        'views/estimation_line_wizard_views.xml',
        'views/tender_estimation_lines_wizard_views.xml',
        'views/tender_division_lines_wizard_views.xml',
        'views/tender_set_to_draft_wizard_views.xml',
        'views/estimation_line_views.xml',
        'views/project_views.xml',
        'views/sale_order_views.xml',
        'views/account_move_line_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}