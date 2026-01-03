# -*- coding: utf-8 -*-

import logging
from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class PurchaseRequest(models.Model):
    _inherit = "purchase.request"

    # def _default_request_type(self):
    #     """Override default_request_type to check context first"""
    #     # Check if context has default_request_type
    #     if self.env.context.get('default_request_type'):
    #         _logger.info(f"Using context default_request_type: {self.env.context.get('default_request_type')}")
    #         return self.env.context.get('default_request_type')
    #     
    #     # Fall back to original behavior
    #     _logger.info("Using original _default_request_type method")
    #     return self.env["purchase.request.type"].search(
    #         [("company_id", "in", [False, self.env.company.id])],
    #         limit=1,
    #     )

    # @api.model
    # def default_get(self, fields_list):
    #     """Override default_get to ensure request_type from context is used"""
    #     res = super(PurchaseRequest, self).default_get(fields_list)
        
    #     # Force the request_type from context if available
    #     if 'request_type' in fields_list and self.env.context.get('default_request_type'):
    #         res['request_type'] = self.env.context.get('default_request_type')
    #         _logger.info(f"Set request_type from context in default_get: {res['request_type']}")
        
    #     return res

    @api.onchange('company_id')
    def _onchange_company_preserve_request_type(self):
        """Override company onchange to preserve request_type from context"""
        # Call the original onchange first
        super(PurchaseRequest, self)._onchange_company()
        
        # If we have a default_request_type in context, preserve it
        if self.env.context.get('default_request_type'):
            self.request_type = self.env.context.get('default_request_type')
            _logger.info(f"Preserved request_type from context during company onchange: {self.request_type}")


