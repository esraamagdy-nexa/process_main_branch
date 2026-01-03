from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ClientSelectionWizard(models.TransientModel):
    _name = 'client.selection.wizard'
    _description = 'Client Selection Wizard for Subcontractor Tenders'

    # Source subcontractor tender
    subcontractor_tender_id = fields.Many2one('tender', string='Subcontractor Tender', required=True)
    
    # Client selection
    client_ids = fields.Many2many('res.partner', string='Selected Clients', required=True)
    
    # Additional fields for Call for Tender creation
    project = fields.Char(string='Project', related='subcontractor_tender_id.project', readonly=True)
    project_location = fields.Char(string='Project Location', related='subcontractor_tender_id.project_location', readonly=True)
    validity_date = fields.Date(string='Validity Date', related='subcontractor_tender_id.validity_date', readonly=True)
    template = fields.Char(string='Template', related='subcontractor_tender_id.template', readonly=True)
    description = fields.Text(string='Description', related='subcontractor_tender_id.description', readonly=True)
    total_amount = fields.Float(string='Total Amount', related='subcontractor_tender_id.total_amount', readonly=True)
    currency_id = fields.Many2one('res.currency', string='Currency', related='subcontractor_tender_id.currency_id', readonly=True)
    
    @api.constrains('client_ids')
    def _check_client_ids(self):
        """Validate that at least one client is selected"""
        for record in self:
            if not record.client_ids:
                raise ValidationError("Please select at least one client to create Call for Tender records.")
    
    @api.model
    def default_get(self, fields_list):
        """Set default values when wizard is opened"""
        res = super(ClientSelectionWizard, self).default_get(fields_list)
        
        # Get the active subcontractor tender
        active_id = self.env.context.get('active_id')
        if active_id:
            subcontractor_tender = self.env['tender'].browse(active_id)
            res['subcontractor_tender_id'] = active_id
            
            # Set default client if subcontractor tender has one
            if subcontractor_tender.client:
                res['client_ids'] = [(6, 0, [subcontractor_tender.client.id])]
        
        return res
    
    def action_create_call_for_tenders(self):
        """Create Call for Tender records for each selected client"""
        self.ensure_one()
        
        if not self.client_ids:
            raise ValidationError("Please select at least one client to create Call for Tender records.")
        
        created_tenders = []
        
        for client in self.client_ids:
            # Get all published divisions that are checked
            published_divisions = self.env['master.division'].search([('is_published', '=', True)])
            division_data = {}
            for division in published_divisions:
                if getattr(self.subcontractor_tender_id, division.dynamic_field_name, False):
                    division_data[division.dynamic_field_name] = True
            
            # Create a Call for Tender record
            call_for_tender_vals = {
                'estimate_name': f"Call for Tender - {self.subcontractor_tender_id.estimate_name} - {client.name}",
                'project': self.project,
                'client': client.id,
                'validity_date': self.validity_date,
                'issue_number': self.subcontractor_tender_id.issue_number,
                'issue_date': self.subcontractor_tender_id.issue_date,
                'project_location': self.project_location,
                'template': self.template,
                'state': 'draft',
                'description': self.description,
                'total_amount': self.total_amount,
                'currency_id': self.currency_id.id if self.currency_id else False,
                'subcontractor_tender_id': self.subcontractor_tender_id.id,
                # Add all checked division checkboxes
                **division_data
            }
            
            call_for_tender = self.env['tender'].create(call_for_tender_vals)
            created_tenders.append(call_for_tender.id)
        
        # Show success message
        message = f"Successfully created {len(created_tenders)} Call for Tender record(s) for the selected clients."
        
        # Return action to show notification and close wizard
        return {
            'type': 'ir.actions.act_window_close'
        }