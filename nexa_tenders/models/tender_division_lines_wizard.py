from odoo import api, fields, models


class TenderDivisionLinesWizard(models.TransientModel):
    """Wizard for viewing all division lines of a tender"""
    _name = 'tender.division.lines.wizard'
    _description = 'Tender Division Lines Wizard'

    tender_id = fields.Many2one('tender', string='Tender', required=True, readonly=True)
    division_line_ids = fields.One2many(
        'tender.division.lines.wizard.line',
        'wizard_id',
        string='Division Lines'
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to auto-populate division lines"""
        wizards = super().create(vals_list)
        for wizard in wizards:
            if wizard.tender_id:
                # Get only activated division models
                division_models = wizard.tender_id._get_activated_division_models()
                
                # Collect all division lines
                division_lines = []
                for div_model in division_models:
                    # Get all division lines for this tender
                    model_lines = self.env[div_model].search([('tender_id', '=', wizard.tender_id.id)])
                    
                    for division_line in model_lines:
                        # Get division name (translated based on user language)
                        if division_line.master_division_id:
                            division_name = division_line.master_division_id.get_translated_name()
                        else:
                            division_name = div_model
                        division_lines.append((0, 0, {
                            'division_line_id': f'{div_model},{division_line.id}',
                            'division_name': division_name,
                            'code': division_line.code or '',
                            'item_name': division_line.item_name or '',
                            'unit': division_line.unit or '',
                            'quantity': division_line.quantity,
                            'cost': division_line.cost,
                            'unit_cost': division_line.unit_cost if hasattr(division_line, 'unit_cost') else 0.0,
                            'margin': division_line.margin,
                            'price': division_line.price,
                            'total_amount': division_line.total_amount,
                        }))
                
                wizard.division_line_ids = division_lines
        return wizards

    @api.model
    def default_get(self, fields_list):
        """Set default tender_id from context"""
        res = super().default_get(fields_list)
        active_id = self.env.context.get('active_id') or self.env.context.get('default_tender_id')
        
        if active_id:
            res['tender_id'] = active_id
        
        return res


class TenderDivisionLinesWizardLine(models.TransientModel):
    """Lines in the tender division lines wizard"""
    _name = 'tender.division.lines.wizard.line'
    _description = 'Tender Division Lines Wizard Line'
    _order = 'division_name, code'

    wizard_id = fields.Many2one('tender.division.lines.wizard', string='Wizard', required=True, ondelete='cascade')
    division_line_id = fields.Reference(
        selection='_get_division_line_models',
        string='Division Line',
        readonly=True
    )
    division_name = fields.Char(string='Division', readonly=True)
    code = fields.Char(string='Code', readonly=True)
    item_name = fields.Char(string='Item Name', readonly=True)
    unit = fields.Char(string='Unit', readonly=True)
    quantity = fields.Float(string='Quantity', readonly=True)
    cost = fields.Float(string='Total Cost', readonly=True)
    unit_cost = fields.Float(string='Unit Cost', readonly=True)
    margin = fields.Float(string='Margin (%)', readonly=True)
    price = fields.Float(string='Price', readonly=True)
    total_amount = fields.Float(string='Total Amount', readonly=True)
    
    @api.model
    def _get_division_line_models(self):
        """Get all division line models"""
        models_info = [
            ('div00', 'Division 00 - Procurement and Contracting Requirements'),
            ('div01', 'Division 01 - General Requirements'),
            ('div02', 'Division 02 - Existing Conditions'),
            ('div03', 'Division 03 - Concrete'),
            ('div04', 'Division 04 - Masonry'),
            ('div05', 'Division 05 - Metals'),
            ('div06', 'Division 06 - Wood, Plastics, and Composites'),
            ('div07', 'Division 07 - Thermal and Moisture Protection'),
            ('div08', 'Division 08 - Openings'),
            ('div09', 'Division 09 - Finishes'),
            ('div10', 'Division 10 - Specialties'),
            ('div11', 'Division 11 - Equipment'),
            ('div12', 'Division 12 - Furnishings'),
            ('div13', 'Division 13 - Special Construction'),
            ('div14', 'Division 14 - Conveying Equipment'),
            ('div21', 'Division 21 - Fire Suppression'),
            ('div22', 'Division 22 - Plumbing'),
            ('div23', 'Division 23 - HVAC'),
            ('div25', 'Division 25 - Integrated Automation'),
            ('div26', 'Division 26 - Electrical'),
            ('div27', 'Division 27 - Communications'),
            ('div28', 'Division 28 - Electronic Safety and Security'),
            ('div31', 'Division 31 - Earthwork'),
            ('div32', 'Division 32 - Exterior Improvements'),
            ('div33', 'Division 33 - Utilities'),
            ('div34', 'Division 34 - Transportation'),
            ('div35', 'Division 35 - Waterway and Marine Construction'),
            ('div40', 'Division 40 - Process Integration'),
            ('div41', 'Division 41 - Material Processing and Handling Equipment'),
            ('div42', 'Division 42 - Process Heating, Cooling, and Drying Equipment'),
            ('div43', 'Division 43 - Process Gas and Liquid Handling, Purification and Storage Equipment'),
            ('div44', 'Division 44 - Pollution Control Equipment'),
            ('div45', 'Division 45 - Industry-Specific Manufacturing Equipment'),
            ('div46', 'Division 46 - Water and Wastewater Equipment'),
            ('div48', 'Division 48 - Electrical Power Generation'),
            ('div49', 'Division 49 - Testing, Adjusting, and Balancing'),
            ('div50', 'Division 50 - Basic Material Sciences and Methods'),
        ]
        return models_info

