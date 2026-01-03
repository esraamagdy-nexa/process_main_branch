# -*- coding: utf-8 -*-

from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class SystemManagementWizard(models.TransientModel):
    _name = 'system.management.wizard'
    _description = 'System Management Dashboard Wizard'

    name = fields.Char(string='Dashboard Name', default='System Management Dashboard', readonly=True)
    
    def create_access_rights_for_predefined_models(self):
        """Create access rights for all predefined division models"""
        division_mapping = self.env['division.model.mapping']
        result = division_mapping.create_access_rights_for_predefined_models()
        
        # Build concise message
        message_parts = []
        
        if result['created_count'] > 0:
            message_parts.append(f"{result['created_count']} new access rights created")
            
            # Only show created models if there aren't too many
            if result['created_count'] <= 5:
                created_list = []
                for item in result['created_models']:
                    created_list.append(f"  • {item['division']} → {item['model_display']}")
                message_parts.extend(created_list)
        
        if result['skipped_count'] > 0:
            message_parts.append(f"{result['skipped_count']} models already had access rights")
        
        if result['invalid_count'] > 0:
            message_parts.append(f"{result['invalid_count']} models not found in system:")
            invalid_list = []
            for item in result['invalid_models']:
                invalid_list.append(f"  • {item['division']} → {item['model']}")
            message_parts.extend(invalid_list)
        
        message_parts.append(f"Total: {result['total_mappings']} active mappings processed")
        
        # Determine notification type and title
        if result['created_count'] > 0:
            if result['invalid_count'] > 0:
                title = "Access Rights Created (with issues)"
                msg_type = "warning"
            else:
                title = "Access Rights Created Successfully"
                msg_type = "success"
        elif result['skipped_count'] > 0 and result['invalid_count'] == 0:
            title = "All Access Rights Already Exist"
            msg_type = "info"
        else:
            title = "Access Rights Creation Completed"
            msg_type = "warning"
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': title,
                'message': '\n'.join(message_parts),
                'type': msg_type,
                'sticky': result['created_count'] > 0 or result['invalid_count'] > 0
            }
        }
    
    def validate_model_access_rights(self):
        """Validate that all predefined models have proper access rights"""
        division_mapping = self.env['division.model.mapping']
        result = division_mapping.validate_model_access_rights()
        
        # Build concise message
        if result['missing_count'] > 0 or result['invalid_count'] > 0:
            message_parts = []
            
            if result['missing_count'] > 0:
                message_parts.append(f"{result['missing_count']} models missing access rights")
                # Only show details if not too many
                if result['missing_count'] <= 5:
                    missing_list = []
                    for item in result['missing_access']:
                        missing_list.append(f"  • {item['division']} → {item['model_display']}")
                    message_parts.extend(missing_list)
            
            if result['invalid_count'] > 0:
                message_parts.append(f"{result['invalid_count']} invalid model references")
                invalid_list = []
                for item in result['invalid_models']:
                    invalid_list.append(f"  • {item['division']} → {item['model']}")
                message_parts.extend(invalid_list)
            
            if result['valid_count'] > 0:
                message_parts.append(f"{result['valid_count']} models have valid access rights")
            
            message_parts.append(f"Total: {result['total_mappings']} active mappings checked")
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Validation Issues Found',
                    'message': '\n'.join(message_parts),
                    'type': 'warning',
                    'sticky': True
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Validation Passed',
                    'message': f'All {result["valid_count"]} predefined models have proper access rights!',
                    'type': 'success',
                }
            }
    
    def cleanup_orphaned_access_rights(self):
        """Remove access rights for models that are no longer active"""
        division_mapping = self.env['division.model.mapping']
        result = division_mapping.cleanup_orphaned_access_rights()
        
        # Build detailed message
        if result['removed_count'] > 0:
            message_parts = [f"{result['removed_count']} orphaned access rights removed:"]
            
            removed_list = []
            for model_info in result['removed_models']:
                removed_list.append(f"  • {model_info['name']} ({model_info['model_display']})")
            message_parts.extend(removed_list)
            
            message_parts.append(f"{result['skipped_count']} active access rights kept")
            message_parts.append(f"Total active models: {result['active_models_count']}")
            
            message = '\n'.join(message_parts)
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Cleanup Completed Successfully',
                    'message': message,
                    'type': 'success',
                    'sticky': True
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'No Cleanup Needed',
                    'message': f'No orphaned access rights found. All {result["skipped_count"]} access rights are for active models.',
                    'type': 'info',
                }
            }
    
    def get_all_predefined_models(self):
        """Get all predefined model names and show in notification"""
        division_mapping = self.env['division.model.mapping']
        models = division_mapping.get_all_predefined_models()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Predefined Models',
                'message': f'Found {len(models)} predefined models: {", ".join(models) if models else "None"}',
                'type': 'info',
            }
        }
