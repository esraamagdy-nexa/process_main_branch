from odoo import api, fields, models


class IrUiView(models.Model):
    _inherit = 'ir.ui.view'
    
    # Many2one field to link back to master division
    master_division_id = fields.Many2one('master.division', string='Master Division', 
                                        help='The master division that created this dynamic view')
    
    def get_master_division_info(self):
        """Get information about the master division that created this view"""
        if self.master_division_id:
            return {
                'division_name': self.master_division_id.name_en,
                'division_code': self.master_division_id.code,
                'is_published': self.master_division_id.is_published,
                'dynamic_field_name': self.master_division_id.dynamic_field_name,
            }
        return None 