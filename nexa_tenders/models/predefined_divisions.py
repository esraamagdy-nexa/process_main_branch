from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)

class BaseDivisionLine(models.AbstractModel):
    """Base abstract model for all division line items"""
    _name = 'base.division.line'
    _description = 'Base Division Line'
    _order = 'sequence, id'
    _rec_name = 'name'

    # Common fields for all division lines
    sequence = fields.Integer(string='Sequence', default=1, compute='_compute_sequence', store=True, readonly=False)
    code = fields.Char(string='Code', compute='_compute_code', store=True)
    master_division_id = fields.Many2one('master.division', string='Master Division', required=True)
    division_item_id = fields.Many2one('division.item', string='Division Item', 
                                      domain="[('sub_division_id.master_division_id', '=', master_division_id)]", required=True)
    item_name = fields.Char(string='Item Name', related='division_item_id.name_en', readonly=True)
    name = fields.Char(string='Name', compute='_compute_name', store=True)
    unit = fields.Char(string='Unit', related='division_item_id.uom_id.name', readonly=True)
    quantity = fields.Float(string='Quantity', default=1.0)
    margin = fields.Float(string='Margin (%)', default=0.0)
    price = fields.Float(string='Unit Price', default=0.0)
    price_computed = fields.Float(string='Computed Unit Price', compute='_compute_price', store=True)
    tender_id = fields.Many2one('tender', string='Tender', required=True, ondelete='cascade')
    
    def _is_tender_confirmed(self):
        """Check if the tender is confirmed"""
        if self.tender_id:
            return self.tender_id.state == 'confirmed'
        # For new records, check from context or default
        if self.env.context.get('default_tender_id'):
            tender = self.env['tender'].browse(self.env.context.get('default_tender_id'))
            return tender.state == 'confirmed'
        return False
    
    def write(self, vals):
        """Prevent writing when tender is confirmed"""
        for record in self:
            if record._is_tender_confirmed():
                raise ValidationError(_('Cannot modify division lines when tender is confirmed.'))
        return super().write(vals)
    
    @api.model_create_multi
    def create(self, vals_list):
        """Prevent creating when tender is confirmed"""
        for vals in vals_list:
            tender_id = vals.get('tender_id') or self.env.context.get('default_tender_id')
            if tender_id:
                tender = self.env['tender'].browse(tender_id)
                if tender.state == 'confirmed':
                    raise ValidationError(_('Cannot create division lines when tender is confirmed.'))
        return super().create(vals_list)
    
    def unlink(self):
        """Prevent deleting when tender is confirmed"""
        for record in self:
            if record._is_tender_confirmed():
                raise ValidationError(_('Cannot delete division lines when tender is confirmed.'))
        return super().unlink()
    total_amount = fields.Float(string='Total', compute='_compute_total_amount', store=True)
    cost = fields.Float(string='Total Cost', compute='_compute_cost', store=True)
    unit_cost = fields.Float(string='Unit Cost', compute='_compute_unit_cost', store=True)
    
    def _get_estimation_line_ids(self):
        """Get estimation lines for this division line"""
        self.ensure_one()
        division_line_ref = f'{self._name},{self.id}'
        return self.env['estimation.line'].search([
            ('division_line_id', '=', division_line_ref)
        ])

    @api.depends('master_division_id', 'tender_id')
    def _compute_sequence(self):
        """Compute sequence automatically for new records"""
        for record in self:
            if record.master_division_id and record.tender_id:
                # Only compute sequence for new records (no ID yet) and when sequence is not manually set
                if not record.id and (not record.sequence or record.sequence == 1):
                    # Find the next available sequence for this division within the same tender
                    last_record = self.search([
                        ('master_division_id', '=', record.master_division_id.id),
                        ('tender_id', '=', record.tender_id.id)
                    ], order='sequence desc', limit=1)
                    record.sequence = (last_record.sequence or 0) + 1

    @api.depends('master_division_id', 'sequence', 'tender_id')
    def _compute_code(self):
        """Compute code as MasterDivisionCode-Sequence - only for saved records"""
        for record in self:
            # Only show code for records that have been saved (have an ID) and have a saved tender
            if (record.id and record.master_division_id and record.sequence and
                record.tender_id and record.tender_id.id):
                base_code = record.master_division_id.display_code or record.master_division_id.code
                record.code = f"{base_code}-{record.sequence}"
            else:
                record.code = False
    
    @api.depends('code', 'item_name')
    def _compute_name(self):
        """Compute name as code - item_name"""
        for record in self:
            if record.code and record.item_name:
                record.name = f"{record.code} - {record.item_name}"
            elif record.code:
                record.name = record.code
            elif record.item_name:
                record.name = record.item_name
            else:
                record.name = 'New'
    
    @api.model
    def create(self, vals):
        """Override create to automatically set sequence for new lines"""
        if 'sequence' not in vals or not vals.get('sequence'):
            # Get the master division ID and tender ID from vals or context
            master_division_id = vals.get('master_division_id')
            tender_id = vals.get('tender_id')
            
            if not master_division_id:
                master_division_id = self.env.context.get('default_master_division_id')
            if not tender_id:
                tender_id = self.env.context.get('default_tender_id')
            
            if master_division_id and tender_id:
                # Find the next available sequence for this division within the same tender
                last_record = self.search([
                    ('master_division_id', '=', master_division_id),
                    ('tender_id', '=', tender_id)
                ], order='sequence desc', limit=1)
                vals['sequence'] = (last_record.sequence or 0) + 1
                # Also set master_division_id and tender_id if not already set
                if 'master_division_id' not in vals:
                    vals['master_division_id'] = master_division_id
                if 'tender_id' not in vals:
                    vals['tender_id'] = tender_id
        
        # Initialize price from computed price if not set
        if 'price' not in vals or not vals.get('price'):
            # We'll set it after creation based on computed price
            pass
        
        record = super(BaseDivisionLine, self).create(vals)
        # Trigger code computation after record is created and saved
        record._compute_code()
        # Initialize price from computed price if not manually set
        if not record.price or record.price == 0.0:
            record._compute_price()
            record.price = record.price_computed
        return record
    
    def write(self, vals):
        """Override write method to trigger recomputation when margin, price, or cost changes"""
        # Check if this is a programmatic update (from our own methods) by checking context
        is_programmatic = self.env.context.get('skip_recompute', False)
        
        result = super(BaseDivisionLine, self).write(vals)
        
        # Skip recomputation if this is a programmatic update to avoid recursion
        if is_programmatic:
            return result
        
        # If margin changed, trigger recomputation of dependent fields
        if 'margin' in vals:
            for record in self:
                # Recompute price based on new margin
                record._compute_price()
                # Update price using super().write() to avoid recursion
                record.with_context(skip_recompute=True).write({
                    'price': record.price_computed
                })
                # Recompute total_amount
                record._compute_total_amount()
        # If price changed manually, recalculate margin
        elif 'price' in vals:
            for record in self:
                if record.price and record.unit_cost and record.unit_cost > 0:
                    # Recalculate margin: margin = ((price - unit_cost) / unit_cost) * 100
                    # Use super().write() to avoid triggering our custom write logic
                    record.with_context(skip_recompute=True).write({
                        'margin': ((record.price - record.unit_cost) / record.unit_cost) * 100.0
                    })
                # Recompute total_amount
                record._compute_total_amount()
        # If cost or quantity changed (which affects unit_cost), update price to respect margin
        elif 'cost' in vals or 'quantity' in vals:
            for record in self:
                # Recompute unit_cost first
                record._compute_unit_cost()
                # Recompute price_computed based on new unit_cost and margin
                record._compute_price()
                # Update price to respect the margin when cost/quantity changes
                # Use super().write() to avoid triggering our custom write logic
                record.with_context(skip_recompute=True).write({
                    'price': record.price_computed
                })
                # Recompute total_amount
                record._compute_total_amount()
        return result

    @api.depends()
    def _compute_cost(self):
        """Compute cost as total of all estimation lines only"""
        for record in self:
            # Get the actual record ID (use _origin during onchange if available)
            # During onchange, record._origin contains the saved record
            origin = getattr(record, '_origin', None)
            record_id = origin.id if origin and origin.id else (record.id if record.id and isinstance(record.id, int) and record.id > 0 else None)
            
            # Only search for estimation lines if record has an ID (is saved)
            if record_id:
                # Search for estimation lines that reference this division line
                # Reference fields are stored as "model_name,record_id" string
                division_line_ref = f'{record._name},{record_id}'
                estimation_lines = self.env['estimation.line'].search([
                    ('division_line_id', '=', division_line_ref)
                ])
                estimation_total = sum(estimation_lines.mapped('total'))
            else:
                # For new records (not yet saved), estimation lines don't exist yet
                estimation_total = 0.0
            record.cost = estimation_total
    
    def _recompute_cost(self):
        """Manually trigger recomputation of cost and dependent fields"""
        self.ensure_one()
        # Check if we're already in a recomputation to avoid recursion
        if self.env.context.get('recomputing_cost', False):
            return
        
        # Compute cost value directly without triggering write()
        record_id = self.id
        if record_id:
            division_line_ref = f'{self._name},{record_id}'
            estimation_lines = self.env['estimation.line'].search([
                ('division_line_id', '=', division_line_ref)
            ])
            cost_value = sum(estimation_lines.mapped('total'))
        else:
            cost_value = 0.0
        
        # Compute unit_cost first
        if self.quantity and self.quantity > 0:
            unit_cost_value = cost_value / self.quantity
        else:
            unit_cost_value = cost_value if cost_value else 0.0
        
        # Compute price value based on unit_cost and margin
        if unit_cost_value:
            price_value = unit_cost_value + (unit_cost_value * self.margin / 100.0)
        else:
            price_value = 0.0
        
        # Update cost, unit_cost, and price using super().write() to avoid triggering our custom write logic
        super(BaseDivisionLine, self.with_context(skip_recompute=True, recomputing_cost=True)).write({
            'cost': cost_value,
            'unit_cost': unit_cost_value,
            'price': price_value
        })
        
        # Invalidate caches to ensure computed fields are updated
        self.invalidate_recordset(['cost', 'unit_cost', 'price', 'price_computed', 'total_amount'])
        
        # Recompute total_amount
        self._compute_total_amount()
    
    @api.depends('unit_cost', 'margin')
    def _compute_price(self):
        """Compute price from unit cost and margin percentage: Price = Unit Cost + (Unit Cost * Margin / 100)"""
        for record in self:
            try:
                if record.unit_cost:
                    record.price_computed = record.unit_cost + (record.unit_cost * record.margin / 100.0)
                else:
                    record.price_computed = 0.0
            except Exception:
                record.price_computed = 0.0
    
    @api.depends('quantity', 'price')
    def _compute_total_amount(self):
        """Compute total as quantity * price"""
        for record in self:
            record.total_amount = record.quantity * record.price
    
    @api.depends('cost', 'quantity')
    def _compute_unit_cost(self):
        """Compute unit cost as cost / quantity"""
        for record in self:
            if record.quantity and record.quantity > 0:
                record.unit_cost = record.cost / record.quantity
            else:
                record.unit_cost = record.cost if record.cost else 0.0
    
    @api.onchange('margin')
    def _onchange_margin(self):
        """Onchange handler for margin to ensure estimation lines are included"""
        # Force recomputation of cost, unit_cost, price, and total_amount
        # This ensures estimation lines are included even during onchange
        for record in self:
            # Recompute cost (which includes estimation lines if record is saved)
            record._compute_cost()
            # Recompute unit_cost based on new cost
            record._compute_unit_cost()
            # Recompute price based on new unit_cost
            record._compute_price()
            # Always update price based on unit_cost and margin
            record.price = record.price_computed
            # Recompute total_amount based on new price
            record._compute_total_amount()
    
    @api.onchange('price')
    def _onchange_price(self):
        """Onchange handler for price to recalculate margin when price is manually changed"""
        for record in self:
            if record.price and record.unit_cost and record.unit_cost > 0:
                # Recalculate margin: margin = ((price - unit_cost) / unit_cost) * 100
                record.margin = ((record.price - record.unit_cost) / record.unit_cost) * 100.0
            # Recompute total_amount based on new price
            record._compute_total_amount()

    @api.onchange('division_item_id')
    def _onchange_division_item_id(self):
        """Update related fields when division item changes"""
        if self.division_item_id:
            self.item_name = self.division_item_id.name_en
            self.unit = self.division_item_id.uom_id.name
    
    @api.onchange('master_division_id')
    def _onchange_master_division_id(self):
        """Update sequence when master division changes"""
        if self.master_division_id and self.tender_id:
            # Find the next available sequence for this division within the same tender
            last_record = self.search([
                ('master_division_id', '=', self.master_division_id.id),
                ('tender_id', '=', self.tender_id.id)
            ], order='sequence desc', limit=1)
            
            # Only update sequence if it's not manually set or is the default value
            if not self.sequence or self.sequence == 1:
                self.sequence = (last_record.sequence or 0) + 1

    @api.constrains('quantity', 'margin')
    def _check_positive_values(self):
        """Ensure quantity is positive and margin is reasonable"""
        for record in self:
            if record.quantity < 0:
                raise ValidationError('Quantity must be positive.')
            if record.margin < -100:
                raise ValidationError('Margin cannot be less than -100%.')
    
    def action_open_estimation_lines_wizard(self):
        """Open wizard to manage estimation lines for this division line"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Estimation Lines',
            'res_model': 'estimation.line.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'active_id': self.id,
                'default_division_line_id': f'{self._name},{self.id}',
                'default_division_line_model': self._name,
            }
        }

    @api.constrains('sequence')
    def _check_sequence_positive(self):
        """Ensure sequence is positive"""
        for record in self:
            if record.sequence < 0:
                raise ValidationError('Sequence must be positive.')

    @api.constrains('master_division_id', 'sequence', 'tender_id')
    def _check_unique_sequence_per_division(self):
        """Ensure unique sequence per master division within the same tender"""
        for record in self:
            if record.master_division_id and record.sequence and record.tender_id:
                duplicate = self.search([
                    ('master_division_id', '=', record.master_division_id.id),
                    ('sequence', '=', record.sequence),
                    ('tender_id', '=', record.tender_id.id),
                    ('id', '!=', record.id)
                ])
                if duplicate:
                    raise ValidationError('Sequence must be unique within the same master division and tender.')

    def name_get(self):
        """Custom name display"""
        result = []
        for record in self:
            name = (f"{record.code} - {record.item_name}"
                    if record.code and record.item_name
                    else record.code or record.item_name or 'New')
            result.append((record.id, name))
        return result

    def copy(self, default=None):
        """Override copy to handle sequence properly"""
        default = default or {}
        if 'sequence' not in default and self.master_division_id and self.tender_id:
            # Find the next available sequence within the same tender
            last_record = self.search([
                ('master_division_id', '=', self.master_division_id.id),
                ('tender_id', '=', self.tender_id.id)
            ], order='sequence desc', limit=1)
            default['sequence'] = (last_record.sequence or 0) + 1
        return super(BaseDivisionLine, self).copy(default)

    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
        """Enable searching by code and item name"""
        args = args or []
        domain = []
        if name:
            domain = ['|', '|',
                     ('code', operator, name),
                     ('item_name', operator, name),
                     ('master_division_id.name_en', operator, name)]
        return self._search(domain + args, limit=limit)


# Predefined Division Models based on CSI MasterFormat
# Division 00 - Procurement and Contracting Requirements
class Div00(models.Model):
    _name = 'div00'
    _description = 'Procurement and Contracting Requirements Line Items'
    _inherit = 'base.division.line'
    _table = 'div00'

# Division 01 - General Requirements
class Div01(models.Model):
    _name = 'div01'
    _description = 'General Requirements Line Items'
    _inherit = 'base.division.line'
    _table = 'div01'

# Division 02 - Existing Conditions
class Div02(models.Model):
    _name = 'div02'
    _description = 'Existing Conditions Line Items'
    _inherit = 'base.division.line'
    _table = 'div02'

# Division 03 - Concrete
class Div03(models.Model):
    _name = 'div03'
    _description = 'Concrete Line Items'
    _inherit = 'base.division.line'
    _table = 'div03'

# Division 04 - Masonry
class Div04(models.Model):
    _name = 'div04'
    _description = 'Masonry Line Items'
    _inherit = 'base.division.line'
    _table = 'div04'

# Division 05 - Metals
class Div05(models.Model):
    _name = 'div05'
    _description = 'Metals Line Items'
    _inherit = 'base.division.line'
    _table = 'div05'

# Division 06 - Wood, Plastics, and Composites
class Div06(models.Model):
    _name = 'div06'
    _description = 'Wood, Plastics, and Composites Line Items'
    _inherit = 'base.division.line'
    _table = 'div06'

# Division 07 - Thermal and Moisture Protection
class Div07(models.Model):
    _name = 'div07'
    _description = 'Thermal and Moisture Protection Line Items'
    _inherit = 'base.division.line'
    _table = 'div07'

# Division 08 - Openings
class Div08(models.Model):
    _name = 'div08'
    _description = 'Openings Line Items'
    _inherit = 'base.division.line'
    _table = 'div08'

# Division 09 - Finishes
class Div09(models.Model):
    _name = 'div09'
    _description = 'Finishes Line Items'
    _inherit = 'base.division.line'
    _table = 'div09'

# Division 10 - Specialties
class Div10(models.Model):
    _name = 'div10'
    _description = 'Specialties Line Items'
    _inherit = 'base.division.line'
    _table = 'div10'

# Division 11 - Equipment
class Div11(models.Model):
    _name = 'div11'
    _description = 'Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div11'

# Division 12 - Furnishings
class Div12(models.Model):
    _name = 'div12'
    _description = 'Furnishings Line Items'
    _inherit = 'base.division.line'
    _table = 'div12'

# Division 13 - Special Construction
class Div13(models.Model):
    _name = 'div13'
    _description = 'Special Construction Line Items'
    _inherit = 'base.division.line'
    _table = 'div13'

# Division 14 - Conveying Equipment
class Div14(models.Model):
    _name = 'div14'
    _description = 'Conveying Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div14'

# Division 21 - Fire Suppression
class Div21(models.Model):
    _name = 'div21'
    _description = 'Fire Suppression Line Items'
    _inherit = 'base.division.line'
    _table = 'div21'

# Division 22 - Plumbing
class Div22(models.Model):
    _name = 'div22'
    _description = 'Plumbing Line Items'
    _inherit = 'base.division.line'
    _table = 'div22'

# Division 23 - HVAC
class Div23(models.Model):
    _name = 'div23'
    _description = 'HVAC Line Items'
    _inherit = 'base.division.line'
    _table = 'div23'

# Division 25 - Integrated Automation
class Div25(models.Model):
    _name = 'div25'
    _description = 'Integrated Automation Line Items'
    _inherit = 'base.division.line'
    _table = 'div25'

# Division 26 - Electrical
class Div26(models.Model):
    _name = 'div26'
    _description = 'Electrical Line Items'
    _inherit = 'base.division.line'
    _table = 'div26'

# Division 27 - Communications
class Div27(models.Model):
    _name = 'div27'
    _description = 'Communications Line Items'
    _inherit = 'base.division.line'
    _table = 'div27'

# Division 28 - Electronic Safety and Security
class Div28(models.Model):
    _name = 'div28'
    _description = 'Electronic Safety and Security Line Items'
    _inherit = 'base.division.line'
    _table = 'div28'

# Division 31 - Earthwork
class Div31(models.Model):
    _name = 'div31'
    _description = 'Earthwork Line Items'
    _inherit = 'base.division.line'
    _table = 'div31'

# Division 32 - Exterior Improvements
class Div32(models.Model):
    _name = 'div32'
    _description = 'Exterior Improvements Line Items'
    _inherit = 'base.division.line'
    _table = 'div32'

# Division 33 - Utilities
class Div33(models.Model):
    _name = 'div33'
    _description = 'Utilities Line Items'
    _inherit = 'base.division.line'
    _table = 'div33'

# Division 34 - Transportation
class Div34(models.Model):
    _name = 'div34'
    _description = 'Transportation Line Items'
    _inherit = 'base.division.line'
    _table = 'div34'

# Division 35 - Waterway and Marine Construction
class Div35(models.Model):
    _name = 'div35'
    _description = 'Waterway and Marine Construction Line Items'
    _inherit = 'base.division.line'
    _table = 'div35'

# Division 40 - Process Integration
class Div40(models.Model):
    _name = 'div40'
    _description = 'Process Integration Line Items'
    _inherit = 'base.division.line'
    _table = 'div40'

# Division 41 - Material Processing and Handling Equipment
class Div41(models.Model):
    _name = 'div41'
    _description = 'Material Processing and Handling Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div41'

# Division 42 - Process Heating, Cooling, and Drying Equipment
class Div42(models.Model):
    _name = 'div42'
    _description = 'Process Heating, Cooling, and Drying Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div42'

# Division 43 - Process Gas and Liquid Handling, Purification and Storage Equipment
class Div43(models.Model):
    _name = 'div43'
    _description = 'Process Gas and Liquid Handling, Purification and Storage Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div43'

# Division 44 - Pollution Control Equipment
class Div44(models.Model):
    _name = 'div44'
    _description = 'Pollution Control Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div44'

# Division 45 - Industry-Specific Manufacturing Equipment
class Div45(models.Model):
    _name = 'div45'
    _description = 'Industry-Specific Manufacturing Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div45'

# Division 46 - Water and Wastewater Equipment
class Div46(models.Model):
    _name = 'div46'
    _description = 'Water and Wastewater Equipment Line Items'
    _inherit = 'base.division.line'
    _table = 'div46'

# Division 48 - Electrical Power Generation
class Div48(models.Model):
    _name = 'div48'
    _description = 'Electrical Power Generation Line Items'
    _inherit = 'base.division.line'
    _table = 'div48'

# Division 49 - Testing, Adjusting, and Balancing
class Div49(models.Model):
    _name = 'div49'
    _description = 'Testing, Adjusting, and Balancing Line Items'
    _inherit = 'base.division.line'
    _table = 'div49'

# Division 50 - Basic Material Sciences and Methods
class Div50(models.Model):
    _name = 'div50'
    _description = 'Basic Material Sciences and Methods Line Items'
    _inherit = 'base.division.line'
    _table = 'div50'
