# Copyright (C) 2025 NEXA (<https://www.nexa-solutions.com>).
# License LGPL-3.0 or later (<http://www.gnu.org/licenses/lgpl.html>).
# Module Developer: Hassan Haridy
{
    'name': 'Nexa Access Rights',
    'version': '18.0.1.0.0',
    'category': 'Security',
    'summary': 'Comprehensive access rights and control for product, project, accounting, purchase requests, and scrap operations',
    'description': """
        This module provides comprehensive access rights and control for:
        
        **Access Rights:**
        - Creating products
        - Creating product categories
        - Creating projects
        - Confirming invoices
        - Confirming payments
        - Confirming bills
        - Confirming journal entries
        - Resetting invoices/bills to draft
        - Resetting payments to draft
        - Resetting journal entries to draft
        - Creating activities for confirmation requests
        
        **Access Control:**
        - Team Leader Access Control for Purchase Requests
        - Team leaders can only view their team's Purchase Requests
        - Can see all their approved PR and their requested PR
        - Requested by fills employee by default
        - Employee field fills approver by default with employee's manager
        - Scrap Operations Approval
        - Access rights for scrap approvers
        - Activity creation for approval requests on action_validate
        
        **Reset to Draft Access Rights:**
        - Reset to Draft (Invoice/Bill): Control who can reset invoices and bills to draft
        - Reset to Draft (Payment): Control who can reset payments to draft
        - Reset to Draft (Journal Entry): Control who can reset journal entries to draft
        - Button visibility controlled by user group membership
        - Maintains original button behavior while adding security
    """,
    'author': 'NEXA',
    'website': 'https://www.nexa-solutions.com',
    'depends': [
        'base',
        'product',
        'project',
        'account',
        'purchase',
        'sale',
        'mail',
        'stock',
        'purchase_request',
        'nx_purchase_request_extend',
    ],
    'data': [
        'security/nexa_access_rights_security.xml',
        'security/ir.model.access.csv',
        'views/confirmation_wizard_views.xml',
        'views/account_move_views.xml',
        'views/account_payment_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
} 