from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EstimationLineWizard(models.TransientModel):
    """Wizard for managing estimation lines for a division line"""
    _name = 'estimation.line.wizard'
    _description = 'Estimation Lines Wizard'

    division_line_id = fields.Reference(
        selection='_get_division_line_models',
        string='Division Line',
        required=True,
        readonly=True
    )
    division_line_model = fields.Char(string='Division Line Model', readonly=True)
    is_tender_confirmed = fields.Boolean(string='Is Tender Confirmed', compute='_compute_is_tender_confirmed', store=False)
    
    @api.depends('division_line_id')
    def _compute_is_tender_confirmed(self):
        """Compute if tender is confirmed"""
        for record in self:
            record.is_tender_confirmed = record._is_tender_confirmed()
    estimation_line_ids = fields.One2many(
        'estimation.line.wizard.line',
        'wizard_id',
        string='Estimation Lines'
    )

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

    @api.model
    def default_get(self, fields_list):
        """Load existing estimation lines"""
        res = super().default_get(fields_list)
        active_id = self.env.context.get('active_id')
        division_line_model = self.env.context.get('default_division_line_model')
        division_line_ref = self.env.context.get('default_division_line_id')
        
        if division_line_ref:
            model_name, record_id = division_line_ref.split(',')
            division_line = self.env[model_name].browse(int(record_id))
            res['division_line_id'] = division_line_ref
            res['division_line_model'] = model_name
            
            # Load existing estimation lines by searching directly
            # Reference fields are stored as "model_name,record_id" string
            existing_lines = []
            estimation_lines = self.env['estimation.line'].search([
                ('division_line_id', '=', division_line_ref)
            ])
            for line in estimation_lines:
                existing_lines.append((0, 0, {
                    'analytical_account': line.analytical_account.id,
                    'quantity': line.quantity,
                    'price': line.price,
                }))
            res['estimation_line_ids'] = existing_lines
        elif active_id and division_line_model:
            division_line = self.env[division_line_model].browse(active_id)
            division_line_ref = f'{division_line_model},{division_line.id}'
            res['division_line_id'] = division_line_ref
            res['division_line_model'] = division_line_model
            
            # Load existing estimation lines by searching directly
            # Reference fields are stored as "model_name,record_id" string
            existing_lines = []
            estimation_lines = self.env['estimation.line'].search([
                ('division_line_id', '=', division_line_ref)
            ])
            for line in estimation_lines:
                existing_lines.append((0, 0, {
                    'analytical_account': line.analytical_account.id,
                    'quantity': line.quantity,
                    'price': line.price,
                }))
            res['estimation_line_ids'] = existing_lines
        
        return res

    def _is_tender_confirmed(self):
        """Check if the related division line's tender is confirmed"""
        if self.division_line_id:
            division_line = self.division_line_id
            if division_line.tender_id:
                return division_line.tender_id.state == 'confirmed'
        return False
    
    def action_save(self):
        """Save estimation lines to the division line"""
        self.ensure_one()
        division_line = self.division_line_id
        
        if not division_line:
            return {'type': 'ir.actions.act_window_close'}
        
        # Check if tender is confirmed
        if self._is_tender_confirmed():
            raise ValidationError(_('Cannot save estimation lines when tender is confirmed.'))
        
        # Delete existing estimation lines for this division line
        # Search for estimation lines that reference this division line
        # Reference fields are stored as "model_name,record_id" string
        division_line_ref = f'{division_line._name},{division_line.id}'
        existing_lines = self.env['estimation.line'].search([
            ('division_line_id', '=', division_line_ref)
        ])
        existing_lines.unlink()
        
        # Create new estimation lines
        for wizard_line in self.estimation_line_ids:
            if wizard_line.analytical_account and wizard_line.quantity and wizard_line.price:
                self.env['estimation.line'].create({
                    'division_line_id': f'{division_line._name},{division_line.id}',
                    'analytical_account': wizard_line.analytical_account.id,
                    'quantity': wizard_line.quantity,
                    'price': wizard_line.price,
                })
        
        return {'type': 'ir.actions.act_window_close'}


class EstimationLineWizardLine(models.TransientModel):
    """Lines in the estimation lines wizard"""
    _name = 'estimation.line.wizard.line'
    _description = 'Estimation Line Wizard Line'


    wizard_id = fields.Many2one('estimation.line.wizard', string='Wizard', required=True, ondelete='cascade')
    wizard_division_line_id = fields.Reference(
        related='wizard_id.division_line_id',
        string='Wizard Division Line',
        readonly=True
    )
    
    available_analytical_account_ids = fields.Many2many(
        'account.analytic.account',
        compute='_compute_available_analytical_account_ids',
        string='Available Analytical Accounts',
        store=False
    )
    
    @api.depends('wizard_division_line_id')
    @api.depends_context('default_division_line_id')
    def _compute_available_analytical_account_ids(self):
        """Compute available analytical accounts based on wizard's division line item"""
        for record in self:
            # Try to get division_line from the wizard
            division_line = record.wizard_division_line_id
            
            # For new lines in form view, try context
            if not division_line:
                division_line_ref = self.env.context.get('default_division_line_id')
                if division_line_ref and ',' in str(division_line_ref):
                    model_name, record_id = division_line_ref.split(',')
                    division_line = self.env[model_name].browse(int(record_id))
            
            if division_line and hasattr(division_line, 'division_item_id') and division_line.division_item_id and division_line.division_item_id.analytical_account_ids:
                record.available_analytical_account_ids = division_line.division_item_id.analytical_account_ids
            else:
                record.available_analytical_account_ids = False
    
    analytical_account = fields.Many2one(
        'account.analytic.account', 
        string='Analytical Account', 
        required=True,
        domain="[('id', 'in', available_analytical_account_ids)]"
    )
    quantity = fields.Float(string='Quantity', default=1.0, required=True)
    price = fields.Float(string='Price', default=0.0, required=True)
    total = fields.Float(string='Total', compute='_compute_total', readonly=True)

    @api.model
    def default_get(self, fields_list):
        """Set default quantity from division line"""
        res = super().default_get(fields_list)
        
        # Get division line from context or wizard
        division_line = None
        division_line_ref = self.env.context.get('default_division_line_id')
        
        if division_line_ref and ',' in str(division_line_ref):
            model_name, record_id = division_line_ref.split(',')
            division_line = self.env[model_name].browse(int(record_id))
        elif 'default_wizard_id' in self.env.context:
            wizard_id = self.env.context.get('default_wizard_id')
            wizard = self.env['estimation.line.wizard'].browse(wizard_id)
            if wizard and wizard.division_line_id:
                division_line = wizard.division_line_id
        
        # Set default quantity from division line
        if division_line and hasattr(division_line, 'quantity') and 'quantity' in fields_list:
            res['quantity'] = division_line.quantity if division_line.quantity else 1.0
        
        return res

    @api.depends('quantity', 'price')
    def _compute_total(self):
        """Compute total as quantity * price"""
        for record in self:
            record.total = record.quantity * record.price

