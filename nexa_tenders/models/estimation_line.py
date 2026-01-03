from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EstimationLine(models.Model):
    """Model for estimation lines - additional costs for division lines"""
    _name = 'estimation.line'
    _description = 'Estimation Line'
    _order = 'id'

    division_line_id = fields.Reference(
        selection='_get_division_line_models',
        string='Division Line',
        required=True,
        ondelete='cascade'
    )
    available_analytical_account_ids = fields.Many2many(
        'account.analytic.account',
        compute='_compute_available_analytical_account_ids',
        string='Available Analytical Accounts',
        store=False
    )
    
    @api.depends('division_line_id')
    def _compute_available_analytical_account_ids(self):
        """Compute available analytical accounts based on division line item"""
        for record in self:
            if record.division_line_id:
                division_line = record.division_line_id
                if division_line and hasattr(division_line, 'division_item_id') and division_line.division_item_id and division_line.division_item_id.analytical_account_ids:
                    record.available_analytical_account_ids = division_line.division_item_id.analytical_account_ids
                else:
                    record.available_analytical_account_ids = False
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
    total = fields.Float(string='Total', compute='_compute_total', store=True)
    
    # Computed fields for list/pivot view
    division_name = fields.Char(string='Division', compute='_compute_division_info', store=True)
    division_line_code = fields.Char(string='Division Line Code', compute='_compute_division_info', store=True)
    division_line_item_name = fields.Char(string='Division Line Item', compute='_compute_division_info', store=True)
    tender_id = fields.Many2one('tender', string='Tender', compute='_compute_division_info', store=True)
    
    @api.depends('division_line_id')
    def _compute_division_info(self):
        """Compute division information for list/pivot view"""
        for record in self:
            # Initialize with empty values
            record.division_name = ''
            record.division_line_code = ''
            record.division_line_item_name = ''
            record.tender_id = False
            
            if not record.division_line_id:
                continue
                
            try:
                # Try to access the division line
                division_line = record.division_line_id
                
                # Check if division_line exists and is accessible
                if not division_line or not division_line.exists():
                    continue
                
                # Get division name
                try:
                    if hasattr(division_line, 'master_division_id') and division_line.master_division_id:
                        record.division_name = division_line.master_division_id.name_en or division_line.master_division_id.code or ''
                    else:
                        record.division_name = getattr(division_line, '_name', '') or ''
                except Exception:
                    record.division_name = ''
                
                # Get division line code
                try:
                    if hasattr(division_line, 'code'):
                        record.division_line_code = division_line.code or ''
                except Exception:
                    record.division_line_code = ''
                
                # Get division line item name
                try:
                    if hasattr(division_line, 'item_name'):
                        record.division_line_item_name = division_line.item_name or ''
                    elif hasattr(division_line, 'name'):
                        record.division_line_item_name = division_line.name or ''
                except Exception:
                    record.division_line_item_name = ''
                
                # Get tender
                try:
                    if hasattr(division_line, 'tender_id') and division_line.tender_id:
                        record.tender_id = division_line.tender_id.id
                except Exception:
                    record.tender_id = False
                    
            except Exception:
                # If there's any error accessing the division line, keep empty values
                pass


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

    @api.depends('quantity', 'price')
    def _compute_total(self):
        """Compute total as quantity * price"""
        for record in self:
            record.total = record.quantity * record.price
    
    @api.onchange('division_line_id')
    def _onchange_division_line_id(self):
        """Clear analytical account when division line changes"""
        # Clear analytical account when division line changes
        if self.division_line_id:
            division_line = self.division_line_id
            if division_line and division_line.division_item_id:
                # Check if current analytical account is still valid
                if self.analytical_account and self.analytical_account not in division_line.division_item_id.analytical_account_ids:
                    self.analytical_account = False
        else:
            self.analytical_account = False
    
    def _get_division_line_record(self):
        """Get the division line record from the Reference field"""
        if not self.division_line_id:
            return None
        # division_line_id is a Reference field, which stores "model_name,record_id"
        # We can access it directly as it returns the recordset
        return self.division_line_id
    
    def _is_tender_confirmed(self):
        """Check if the related division line's tender is confirmed"""
        division_line = self._get_division_line_record()
        if division_line and division_line.tender_id:
            return division_line.tender_id.state == 'confirmed'
        return False
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to check if tender is confirmed and trigger recomputation"""
        # Check if tender is confirmed before creating
        for vals in vals_list:
            division_line_ref = vals.get('division_line_id')
            if division_line_ref:
                model_name, record_id = division_line_ref.split(',')
                division_line = self.env[model_name].browse(int(record_id))
                if division_line.tender_id and division_line.tender_id.state == 'confirmed':
                    raise ValidationError(_('Cannot create estimation lines when tender is confirmed.'))
        
        records = super(EstimationLine, self).create(vals_list)
        # Trigger recomputation of cost for all affected division lines
        records._trigger_division_line_recomputation()
        return records
    
    def write(self, vals):
        """Override write to check if tender is confirmed and trigger recomputation"""
        # Check if tender is confirmed before writing
        for record in self:
            if record._is_tender_confirmed():
                raise ValidationError(_('Cannot modify estimation lines when tender is confirmed.'))
        
        result = super(EstimationLine, self).write(vals)
        # Trigger recomputation if quantity, price, or division_line_id changed
        if any(field in vals for field in ['quantity', 'price', 'division_line_id', 'total']):
            self._trigger_division_line_recomputation()
        return result
    
    def unlink(self):
        """Override unlink to check if tender is confirmed and trigger recomputation"""
        # Check if tender is confirmed before deleting
        for record in self:
            if record._is_tender_confirmed():
                raise ValidationError(_('Cannot delete estimation lines when tender is confirmed.'))
        
        # Get division lines before deletion
        division_lines_to_update = set()
        for record in self:
            division_line = record._get_division_line_record()
            if division_line:
                division_lines_to_update.add(division_line)
        
        result = super(EstimationLine, self).unlink()
        
        # Trigger recomputation after deletion
        for division_line in division_lines_to_update:
            division_line._recompute_cost()
        
        return result
    
    def _trigger_division_line_recomputation(self):
        """Trigger recomputation of cost for all affected division lines"""
        division_lines_to_update = set()
        for record in self:
            division_line = record._get_division_line_record()
            if division_line:
                division_lines_to_update.add(division_line)
        
        # Recompute cost for all affected division lines
        for division_line in division_lines_to_update:
            division_line._recompute_cost()

