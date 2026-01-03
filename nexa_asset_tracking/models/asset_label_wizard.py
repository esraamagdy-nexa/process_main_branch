from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class AssetLabelWizard(models.TransientModel):
    _name = 'nexa.asset.label.wizard'
    _description = 'Asset Label Printing Wizard'

    asset_ids = fields.Many2many('account.asset', string='Assets', required=True)
    quantity = fields.Integer(string='Quantity', default=1, required=True)
    format = fields.Selection([
        ('dymo', 'Dymo'),
        ('2x7', '2 x 7'),
        ('4x7', '4 x 7'),
        ('4x12', '4 x 12'),
    ], string='Format', default='2x7', required=True)
    extra_content = fields.Text(string='Extra Content', help='Type "/" for commands')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # Handle both active_ids (from list view) and default_asset_ids (from form view)
        if self.env.context.get('default_asset_ids'):
            res['asset_ids'] = self.env.context.get('default_asset_ids')
        elif self.env.context.get('active_ids'):
            res['asset_ids'] = [(6, 0, self.env.context.get('active_ids'))]
        return res

    def action_print_labels(self):
        self.ensure_one()
        
        # Check if assets are loaded
        if not self.asset_ids:
            raise ValidationError(_('No assets selected for printing labels.'))
        
        # Create a list of assets repeated based on quantity
        assets_to_print = []
        for asset in self.asset_ids:
            for i in range(self.quantity):
                assets_to_print.append(asset.id)
        
        # Check if assets_to_print is populated
        if not assets_to_print:
            raise ValidationError(_('No assets to print.'))
        
        # Return the label report action with actual asset records
        return {
            'type': 'ir.actions.report',
            'report_name': 'nexa_asset_tracking.asset_label_report',
            'report_type': 'qweb-pdf',
            'context': {
                'active_ids': assets_to_print,
                'active_model': 'account.asset',
                'report_data': {
                    'format': self.format,
                    'extra_content': self.extra_content,
                }
            }
        }