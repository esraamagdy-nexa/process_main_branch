# -*- coding: utf-8 -*-

from odoo import models, fields, api
from collections import defaultdict


class HrExpense(models.Model):
    _inherit = 'hr.expense'

    # Employee barcode integer for display
    employee_barcode_int = fields.Integer(
        string='Employee Badge ID',
        related='employee_id.barcode_int',
        store=True,
        help='Employee badge ID as integer for sorting and display'
    )
    
    def get_analytic_distribution_display(self):
        """Get human-readable display of analytic distribution"""
        self.ensure_one()
        if not self.analytic_distribution:
            return '-'
        
        result = []
        # analytic_distribution can have different formats:
        # Standard: {account_id: percentage} e.g., {"139": 100.0}
        # Or: {percentage: "account_id1,account_id2"} e.g., {100.0: "1,39"}
        
        for key, value in self.analytic_distribution.items():
            try:
                # Try to determine which is the account_id(s)
                account_ids_str = None
                percentage_val = None
                
                # Check if key is the account_id (standard format)
                key_str = str(key)
                # If key doesn't contain a decimal point or is an integer-like string
                if '.' not in key_str or (key_str.replace('.', '', 1).isdigit() and float(key_str) == int(float(key_str))):
                    # Standard format: key is account_id
                    if key_str.replace(',', '').replace('.', '').isdigit():
                        account_ids_str = key_str
                        percentage_val = float(value) if value else 100.0
                
                # If we haven't found account_id yet, value might contain it
                if not account_ids_str:
                    value_str = str(value)
                    account_ids_str = value_str
                    percentage_val = float(key) if key else 100.0
                
                # Handle comma-separated account IDs (e.g., "1,39" means accounts 1 and 39)
                if account_ids_str:
                    account_id_parts = [part.strip() for part in account_ids_str.split(',')]
                    
                    for account_id_part in account_id_parts:
                        # Remove any non-digit characters except the account ID itself
                        clean_id = account_id_part.replace('.', '').strip()
                        if clean_id.isdigit():
                            account = self.env['account.analytic.account'].browse(int(clean_id))
                            if account.exists():
                                if percentage_val == 100.0:
                                    result.append(account.name)
                                else:
                                    result.append(f"{account.name} ({percentage_val}%)")
            except (ValueError, TypeError):
                # Skip invalid entries
                continue
        
        return ', '.join(result) if result else '-'


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    # Related analytic distribution from expense lines
    analytic_distribution = fields.Json(
        string='Analytic Distribution',
        compute='_compute_analytic_distribution',
        store=True,
        help='Analytic distribution from expense lines'
    )
    
    # Precision for analytic distribution widget
    analytic_precision = fields.Integer(
        store=False,
        default=lambda self: self.env['decimal.precision'].precision_get("Percentage Analytic"),
    )

    @api.depends('expense_line_ids.analytic_distribution')
    def _compute_analytic_distribution(self):
        for sheet in self:
            if sheet.expense_line_ids:
                # Get the first expense line's analytic distribution
                # or combine all if needed
                first_line = sheet.expense_line_ids[0]
                sheet.analytic_distribution = first_line.analytic_distribution
            else:
                sheet.analytic_distribution = {}

