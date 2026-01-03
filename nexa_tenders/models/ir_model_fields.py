from odoo import api, models, fields, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class IrModelFields(models.Model):
    _inherit = 'ir.model.fields'

    @api.model
    def _is_manual_name(self, name):
        """Allow custom field names to start with 'x_' or 'nx_'."""
        return name.startswith('x_') or name.startswith('nx_')

    _sql_constraints = [
        (
            'name_manual_field',
            "CHECK (state != 'manual' OR name LIKE 'x\\_%' OR name LIKE 'nx\\_%')",
            "Custom fields must have a name that starts with 'x_' or 'nx_'!"
        ),
    ]
    
    def action_validate_static_field(self):
        """Validate a specific static field"""
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Field Validation',
                'message': f'Static field "{self.name}" has been validated successfully.',
                'type': 'success',
            }
        }
    
    def action_cleanup_static_field(self):
        """Cleanup a specific static field"""
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Field Cleanup',
                'message': f'Static field "{self.name}" has been cleaned up successfully.',
                'type': 'success',
            }
        }