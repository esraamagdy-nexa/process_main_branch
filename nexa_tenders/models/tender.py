from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.tools import float_compare
import logging

_logger = logging.getLogger(__name__)


class Tender(models.Model):
    _name = 'tender'
    _description = 'Tender'
    _rec_name = 'estimate_name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    sequence_number = fields.Char(string='Sequence', required=True, copy=False, readonly=True, default='New', tracking=True)
    estimate_name = fields.Char(string='Estimate Name', required=True, tracking=True)
    project = fields.Char(string='Project', tracking=True)
    client = fields.Many2one('res.partner', string='Client', tracking=True)
    validity_date = fields.Date(string='Validity Date', tracking=True)
    
    issue_number = fields.Char(string='Issue Number', tracking=True)
    issue_date = fields.Date(string='Issue Date', default=fields.Date.today, tracking=True)
    project_location = fields.Char(string='Project Location', tracking=True)
    template = fields.Char(string='Template', tracking=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('estimation', 'Estimation'),
        ('review', 'Review'),
        ('confirmed', 'Confirmed')
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Additional fields for tender management
    description = fields.Text(string='Description', tracking=True)
    total_amount = fields.Float(string='Total Amount', compute='_compute_total_amount', store=True, tracking=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id, tracking=True)
    tax_rate = fields.Float(string='Tax Rate (%)', default=0.0, help='Default tax rate applied to division lines', tracking=True)
    
    
    # Select all divisions field
    select_all_divisions = fields.Boolean(string='Select All', default=False)
    
    # Active field for archiving
    active = fields.Boolean(string='Active', default=True)
    
    # Related project and quotation
    project_id = fields.Many2one('project.project', string='Related Project', readonly=True)
    sale_order_id = fields.Many2one('sale.order', string='Related Quotation', readonly=True)
    
    # Static One2many fields for predefined division models
    # These will be dynamically enabled/disabled based on published divisions
    div00_line_ids = fields.One2many('div00', 'tender_id', string='Procurement and Contracting Requirements Lines')
    div01_line_ids = fields.One2many('div01', 'tender_id', string='General Requirements Lines')
    div02_line_ids = fields.One2many('div02', 'tender_id', string='Existing Conditions Lines')
    div03_line_ids = fields.One2many('div03', 'tender_id', string='Concrete Lines')
    div04_line_ids = fields.One2many('div04', 'tender_id', string='Masonry Lines')
    div05_line_ids = fields.One2many('div05', 'tender_id', string='Metals Lines')
    div06_line_ids = fields.One2many('div06', 'tender_id', string='Wood, Plastics, and Composites Lines')
    div07_line_ids = fields.One2many('div07', 'tender_id', string='Thermal and Moisture Protection Lines')
    div08_line_ids = fields.One2many('div08', 'tender_id', string='Openings Lines')
    div09_line_ids = fields.One2many('div09', 'tender_id', string='Finishes Lines')
    div10_line_ids = fields.One2many('div10', 'tender_id', string='Specialties Lines')
    div11_line_ids = fields.One2many('div11', 'tender_id', string='Equipment Lines')
    div12_line_ids = fields.One2many('div12', 'tender_id', string='Furnishings Lines')
    div13_line_ids = fields.One2many('div13', 'tender_id', string='Special Construction Lines')
    div14_line_ids = fields.One2many('div14', 'tender_id', string='Conveying Equipment Lines')
    div21_line_ids = fields.One2many('div21', 'tender_id', string='Fire Suppression Lines')
    div22_line_ids = fields.One2many('div22', 'tender_id', string='Plumbing Lines')
    div23_line_ids = fields.One2many('div23', 'tender_id', string='HVAC Lines')
    div25_line_ids = fields.One2many('div25', 'tender_id', string='Integrated Automation Lines')
    div26_line_ids = fields.One2many('div26', 'tender_id', string='Electrical Lines')
    div27_line_ids = fields.One2many('div27', 'tender_id', string='Communications Lines')
    div28_line_ids = fields.One2many('div28', 'tender_id', string='Electronic Safety and Security Lines')
    div31_line_ids = fields.One2many('div31', 'tender_id', string='Earthwork Lines')
    div32_line_ids = fields.One2many('div32', 'tender_id', string='Exterior Improvements Lines')
    div33_line_ids = fields.One2many('div33', 'tender_id', string='Utilities Lines')
    div34_line_ids = fields.One2many('div34', 'tender_id', string='Transportation Lines')
    div35_line_ids = fields.One2many('div35', 'tender_id', string='Waterway and Marine Construction Lines')
    div40_line_ids = fields.One2many('div40', 'tender_id', string='Process Integration Lines')
    div41_line_ids = fields.One2many('div41', 'tender_id', string='Material Processing and Handling Equipment Lines')
    div42_line_ids = fields.One2many('div42', 'tender_id', string='Process Heating, Cooling, and Drying Equipment Lines')
    div43_line_ids = fields.One2many('div43', 'tender_id', string='Process Gas and Liquid Handling, Purification and Storage Equipment Lines')
    div44_line_ids = fields.One2many('div44', 'tender_id', string='Pollution Control Equipment Lines')
    div45_line_ids = fields.One2many('div45', 'tender_id', string='Industry-Specific Manufacturing Equipment Lines')
    div46_line_ids = fields.One2many('div46', 'tender_id', string='Water and Wastewater Equipment Lines')
    div48_line_ids = fields.One2many('div48', 'tender_id', string='Electrical Power Generation Lines')
    div49_line_ids = fields.One2many('div49', 'tender_id', string='Testing, Adjusting, and Balancing Lines')
    div50_line_ids = fields.One2many('div50', 'tender_id', string='Basic Material Sciences and Methods Lines')
    
    # Computed total fields for each division
    div00_total_amount = fields.Float(string='Division 00 Total', compute='_compute_division_totals', store=True)
    
    div01_total_amount = fields.Float(string='Division 01 Total', compute='_compute_division_totals', store=True)
    
    div02_total_amount = fields.Float(string='Division 02 Total', compute='_compute_division_totals', store=True)
    
    div03_total_amount = fields.Float(string='Division 03 Total', compute='_compute_division_totals', store=True)
    
    div04_total_amount = fields.Float(string='Division 04 Total', compute='_compute_division_totals', store=True)
    
    div05_total_amount = fields.Float(string='Division 05 Total', compute='_compute_division_totals', store=True)
    
    div06_total_amount = fields.Float(string='Division 06 Total', compute='_compute_division_totals', store=True)
    
    div07_total_amount = fields.Float(string='Division 07 Total', compute='_compute_division_totals', store=True)
    
    div08_total_amount = fields.Float(string='Division 08 Total', compute='_compute_division_totals', store=True)
    
    div09_total_amount = fields.Float(string='Division 09 Total', compute='_compute_division_totals', store=True)
    
    div10_total_amount = fields.Float(string='Division 10 Total', compute='_compute_division_totals', store=True)
    
    div11_total_amount = fields.Float(string='Division 11 Total', compute='_compute_division_totals', store=True)
    
    div12_total_amount = fields.Float(string='Division 12 Total', compute='_compute_division_totals', store=True)
    
    div13_total_amount = fields.Float(string='Division 13 Total', compute='_compute_division_totals', store=True)
    
    div14_total_amount = fields.Float(string='Division 14 Total', compute='_compute_division_totals', store=True)
    
    div21_total_amount = fields.Float(string='Division 21 Total', compute='_compute_division_totals', store=True)
    
    div22_total_amount = fields.Float(string='Division 22 Total', compute='_compute_division_totals', store=True)
    
    div23_total_amount = fields.Float(string='Division 23 Total', compute='_compute_division_totals', store=True)
    
    div25_total_amount = fields.Float(string='Division 25 Total', compute='_compute_division_totals', store=True)
    
    div26_total_amount = fields.Float(string='Division 26 Total', compute='_compute_division_totals', store=True)
    
    div27_total_amount = fields.Float(string='Division 27 Total', compute='_compute_division_totals', store=True)
    
    div28_total_amount = fields.Float(string='Division 28 Total', compute='_compute_division_totals', store=True)
    
    div31_total_amount = fields.Float(string='Division 31 Total', compute='_compute_division_totals', store=True)
    
    div32_total_amount = fields.Float(string='Division 32 Total', compute='_compute_division_totals', store=True)
    
    div33_total_amount = fields.Float(string='Division 33 Total', compute='_compute_division_totals', store=True)
    
    div34_total_amount = fields.Float(string='Division 34 Total', compute='_compute_division_totals', store=True)
    
    div35_total_amount = fields.Float(string='Division 35 Total', compute='_compute_division_totals', store=True)
    
    div40_total_amount = fields.Float(string='Division 40 Total', compute='_compute_division_totals', store=True)
    
    div41_total_amount = fields.Float(string='Division 41 Total', compute='_compute_division_totals', store=True)
    
    div42_total_amount = fields.Float(string='Division 42 Total', compute='_compute_division_totals', store=True)
    
    div43_total_amount = fields.Float(string='Division 43 Total', compute='_compute_division_totals', store=True)
    
    div44_total_amount = fields.Float(string='Division 44 Total', compute='_compute_division_totals', store=True)
    
    div45_total_amount = fields.Float(string='Division 45 Total', compute='_compute_division_totals', store=True)
    
    div46_total_amount = fields.Float(string='Division 46 Total', compute='_compute_division_totals', store=True)
    
    div48_total_amount = fields.Float(string='Division 48 Total', compute='_compute_division_totals', store=True)
    
    div49_total_amount = fields.Float(string='Division 49 Total', compute='_compute_division_totals', store=True)
    
    div50_total_amount = fields.Float(string='Division 50 Total', compute='_compute_division_totals', store=True)
    
    estimation_lines_count = fields.Integer(string='Estimation Lines Count', compute='_compute_estimation_lines_count')
    division_lines_count = fields.Integer(string='Division Lines Count', compute='_compute_division_lines_count')
    
    def _get_activated_division_models(self):
        """Get list of activated division model names for this tender"""
        self.ensure_one()
        activated_models = []
        
        # Get all published master divisions
        published_divisions = self.env['master.division'].search([('is_published', '=', True)])
        
        for division in published_divisions:
            # Check if this division is activated in the tender
            checkbox_value = getattr(self, division.dynamic_field_name, False)
            if checkbox_value:
                # Get the predefined model name for this division
                mapping = self.env['division.model.mapping'].search([
                    ('master_division_id', '=', division.id),
                    ('is_active', '=', True)
                ], limit=1)
                if mapping and mapping.model_name:
                    activated_models.append(mapping.model_name)
        
        return activated_models
    
    @api.depends()
    def _compute_estimation_lines_count(self):
        """Compute count of estimation lines for this tender (only from activated divisions)"""
        for record in self:
            # Get only activated division models
            division_models = record._get_activated_division_models()
            
            count = 0
            for div_model in division_models:
                # Get all division lines for this tender
                division_lines = self.env[div_model].search([('tender_id', '=', record.id)])
                
                for division_line in division_lines:
                    # Get estimation lines for this division line
                    division_line_ref = f'{div_model},{division_line.id}'
                    est_lines = self.env['estimation.line'].search([
                        ('division_line_id', '=', division_line_ref)
                    ])
                    count += len(est_lines)
            
            record.estimation_lines_count = count
    
    @api.depends()
    def _compute_division_lines_count(self):
        """Compute count of division lines for this tender (only from activated divisions)"""
        for record in self:
            # Get only activated division models
            division_models = record._get_activated_division_models()
            
            count = 0
            for div_model in division_models:
                # Get all division lines for this tender
                division_lines = self.env[div_model].search([('tender_id', '=', record.id)])
                count += len(division_lines)
            
            record.division_lines_count = count
    
    def action_view_all_division_lines(self):
        """Open list view showing all division lines for this tender"""
        self.ensure_one()
        # Create the wizard record to populate division lines
        wizard = self.env['tender.division.lines.wizard'].create({
            'tender_id': self.id,
        })
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'All Division Lines',
            'res_model': 'tender.division.lines.wizard.line',
            'view_mode': 'list,pivot',
            'domain': [('wizard_id', '=', wizard.id)],
            'target': 'current',
            'context': {
                'default_wizard_id': wizard.id,
                'search_default_group_by_division_name': 1,
            }
        }
    
    def action_open_estimation_lines_wizard(self):
        """Open list/pivot view to view all estimation lines for this tender"""
        self.ensure_one()
        # Get all estimation lines for this tender
        division_models = self._get_activated_division_models()
        estimation_line_ids = []
        
        for div_model in division_models:
            division_lines = self.env[div_model].search([('tender_id', '=', self.id)])
            for division_line in division_lines:
                division_line_ref = f'{div_model},{division_line.id}'
                est_lines = self.env['estimation.line'].search([
                    ('division_line_id', '=', division_line_ref)
                ])
                estimation_line_ids.extend(est_lines.ids)
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Estimation Lines',
            'res_model': 'estimation.line',
            'view_mode': 'list,pivot',
            'domain': [('id', 'in', estimation_line_ids)],
            'target': 'current',
            'context': {
                'default_tender_id': self.id,
            }
        }
    
    def action_view_project(self):
        """Open the related project"""
        self.ensure_one()
        if not self.project_id:
            raise UserError(_('No project has been created for this tender yet.'))
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Project',
            'res_model': 'project.project',
            'res_id': self.project_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_view_quotation(self):
        """Open the related quotation"""
        self.ensure_one()
        if not self.sale_order_id:
            raise UserError(_('No quotation has been created for this tender yet.'))
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Quotation',
            'res_model': 'sale.order',
            'res_id': self.sale_order_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_view_estimation_lines_readonly(self):
        """Open the readonly estimation lines wizard view"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Estimation Lines',
            'res_model': 'tender.estimation.lines.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_tender_id': self.id,
            }
        }
    
    @api.depends('div00_line_ids.total_amount',
                 'div01_line_ids.total_amount',
                 'div02_line_ids.total_amount',
                 'div03_line_ids.total_amount',
                 'div04_line_ids.total_amount',
                 'div05_line_ids.total_amount',
                 'div06_line_ids.total_amount',
                 'div07_line_ids.total_amount',
                 'div08_line_ids.total_amount',
                 'div09_line_ids.total_amount',
                 'div10_line_ids.total_amount',
                 'div11_line_ids.total_amount',
                 'div12_line_ids.total_amount',
                 'div13_line_ids.total_amount',
                 'div14_line_ids.total_amount',
                 'div21_line_ids.total_amount',
                 'div22_line_ids.total_amount',
                 'div23_line_ids.total_amount',
                 'div25_line_ids.total_amount',
                 'div26_line_ids.total_amount',
                 'div27_line_ids.total_amount',
                 'div28_line_ids.total_amount',
                 'div31_line_ids.total_amount',
                 'div32_line_ids.total_amount',
                 'div33_line_ids.total_amount',
                 'div34_line_ids.total_amount',
                 'div35_line_ids.total_amount',
                 'div40_line_ids.total_amount',
                 'div41_line_ids.total_amount',
                 'div42_line_ids.total_amount',
                 'div43_line_ids.total_amount',
                 'div44_line_ids.total_amount',
                 'div45_line_ids.total_amount',
                 'div46_line_ids.total_amount',
                 'div48_line_ids.total_amount',
                 'div49_line_ids.total_amount',
                 'div50_line_ids.total_amount')
    def _compute_division_totals(self):
        """Compute totals for each division (only for activated divisions)"""
        all_division_models = [
            'div00', 'div01', 'div02', 'div03', 'div04', 'div05', 'div06', 'div07', 'div08', 'div09',
            'div10', 'div11', 'div12', 'div13', 'div14', 'div21', 'div22', 'div23', 'div25', 'div26',
            'div27', 'div28', 'div31', 'div32', 'div33', 'div34', 'div35', 'div40', 'div41', 'div42',
            'div43', 'div44', 'div45', 'div46', 'div48', 'div49', 'div50'
        ]
        
        for record in self:
            # Get only activated division models
            activated_models = record._get_activated_division_models()
            
            for div_model in all_division_models:
                line_field = f"{div_model}_line_ids"
                total_amount_field = f"{div_model}_total_amount"
                
                # Only compute total if division is activated
                if div_model in activated_models:
                    lines = getattr(record, line_field, [])
                    total_amount = sum(line.total_amount for line in lines)
                    setattr(record, total_amount_field, total_amount)
                else:
                    # Set to 0 if division is not activated
                    setattr(record, total_amount_field, 0.0)
    
    @api.depends('div00_total_amount', 'div01_total_amount', 'div02_total_amount', 'div03_total_amount',
                 'div04_total_amount', 'div05_total_amount', 'div06_total_amount', 'div07_total_amount',
                 'div08_total_amount', 'div09_total_amount', 'div10_total_amount', 'div11_total_amount',
                 'div12_total_amount', 'div13_total_amount', 'div14_total_amount', 'div21_total_amount',
                 'div22_total_amount', 'div23_total_amount', 'div25_total_amount', 'div26_total_amount',
                 'div27_total_amount', 'div28_total_amount', 'div31_total_amount', 'div32_total_amount',
                 'div33_total_amount', 'div34_total_amount', 'div35_total_amount', 'div40_total_amount',
                 'div41_total_amount', 'div42_total_amount', 'div43_total_amount', 'div44_total_amount',
                 'div45_total_amount', 'div46_total_amount', 'div48_total_amount', 'div49_total_amount',
                 'div50_total_amount')
    def _compute_total_amount(self):
        """Compute total amount from all division totals"""
        division_models = [
            'div00', 'div01', 'div02', 'div03', 'div04', 'div05', 'div06', 'div07', 'div08', 'div09',
            'div10', 'div11', 'div12', 'div13', 'div14', 'div21', 'div22', 'div23', 'div25', 'div26',
            'div27', 'div28', 'div31', 'div32', 'div33', 'div34', 'div35', 'div40', 'div41', 'div42',
            'div43', 'div44', 'div45', 'div46', 'div48', 'div49', 'div50'
        ]
        
        for record in self:
            total = 0.0
            for div_model in division_models:
                total_amount_field = f"{div_model}_total_amount"
                total += getattr(record, total_amount_field, 0.0)
            record.total_amount = total
    
    @api.onchange('select_all_divisions')
    def _onchange_select_all_divisions(self):
        """Handle select all divisions checkbox"""
        if self.state == 'confirmed':
            return {'warning': {
                'title': _('Warning'),
                'message': _('Cannot modify divisions when tender is confirmed.')
            }}
        
        if self.select_all_divisions:
            # Get all published master divisions and set their checkboxes to True
            published_divisions = self.env['master.division'].search([('is_published', '=', True)])
            for division in published_divisions:
                setattr(self, division.dynamic_field_name, True)
        else:
            # Clear all division checkboxes
            published_divisions = self.env['master.division'].search([('is_published', '=', True)])
            for division in published_divisions:
                setattr(self, division.dynamic_field_name, False)
    
    def action_estimation(self):
        """Move tender to estimation state with approval check"""
        for tender in self:
            # Check if client is set before allowing state change
            if not tender.client:
                raise UserError(_('Please set a client for the tender before sending to estimation.'))
            
            # Check if user has permission to approve estimation stage
            if not self.env.user.has_group('nexa_tenders.group_nexa_tender_estimation_approver'):
                # Get approver names for better error message
                approver_names = tender._get_approver_names('nexa_tenders.group_nexa_tender_estimation_approver') or _('your administrator')
                
                # Create approval activity for estimation approvers
                tender._create_tender_approval_activity('estimation', approver_names)
                
                # Open confirmation wizard (modal) like nexa_access_rights pattern
                return self.env['nexa.confirmation.wizard'].create_tender_stage_warning(
                    record_id=tender.id,
                    stage_name='Estimation',
                    confirmer_names=approver_names,
                )
            
            # User has permission, proceed with state change
            tender.write({'state': 'estimation'})
            # Complete any pending approval activities
            tender._complete_tender_approval_activities('estimation')
    
    def action_review(self):
        """Review the tender with approval check"""
        for tender in self:
            # Check if client is set before allowing state change
            if not tender.client:
                raise UserError(_('Please set a client for the tender before sending to review.'))
            
            # Check if user has permission to approve review stage
            if not self.env.user.has_group('nexa_tenders.group_nexa_tender_review_approver'):
                # Get approver names for better error message
                approver_names = tender._get_approver_names('nexa_tenders.group_nexa_tender_review_approver') or _('your administrator')
                
                # Create approval activity for review approvers
                tender._create_tender_approval_activity('review', approver_names)
                
                # Open confirmation wizard (modal) like nexa_access_rights pattern
                return self.env['nexa.confirmation.wizard'].create_tender_stage_warning(
                    record_id=tender.id,
                    stage_name='Review',
                    confirmer_names=approver_names,
                )
            
            # User has permission, proceed with state change
            tender.write({'state': 'review'})
            # Complete any pending approval activities
            tender._complete_tender_approval_activities('review')
    
    def action_confirm(self):
        """Confirm the tender with approval check and ensure project/quotation"""
        for tender in self:
            # Check if client is set before allowing state change
            if not tender.client:
                raise UserError(_('Please set a client for the tender before sending to confirmed.'))
            
            # Validate any pre-selected quotation before proceeding
            tender._validate_selected_quotation_total()
            
            # Check if user has permission to approve confirmation stage
            if not self.env.user.has_group('nexa_tenders.group_nexa_tender_confirmation_approver'):
                # Get approver names for better error message
                approver_names = tender._get_approver_names('nexa_tenders.group_nexa_tender_confirmation_approver') or _('your administrator')
                
                # Create approval activity for confirmation approvers
                tender._create_tender_approval_activity('confirmed', approver_names)
                
                # Open confirmation wizard (modal) like nexa_access_rights pattern
                return self.env['nexa.confirmation.wizard'].create_tender_stage_warning(
                    record_id=tender.id,
                    stage_name='Confirmation',
                    confirmer_names=approver_names,
                )
            
            # User has permission, proceed with confirmation
            tender.write({'state': 'confirmed'})
            # Complete any pending approval activities
            tender._complete_tender_approval_activities('confirmed')
            
            # Create or link project/quotation after confirmation
            tender._ensure_project_and_quotation()
    
    def action_draft(self):
        """Set tender to draft"""
        # Prevent setting to draft if project or quotation exists
        for tender in self:
            if tender.project_id or tender.sale_order_id:
                raise UserError(_('Cannot set tender to draft when project or quotation has been created. Please delete them first.'))
        self.write({'state': 'draft'})
    
    def action_set_to_draft_wizard(self):
        """Open wizard to set tender to draft with reason"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Set to Draft',
            'res_model': 'tender.set.to.draft.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_tender_id': self.id,
            }
        }
    
    def action_create_project_quotation(self):
        """Create project and quotation from confirmed tender"""
        self.ensure_one()
        if self.state != 'confirmed':
            raise UserError(_('Tender must be confirmed before creating project and quotation.'))
        
        if not self.client:
            raise UserError(_('Please set a client for the tender before creating project and quotation.'))
        
        # Create project if not exists
        if not self.project_id:
            self._create_project_from_tender()
        
        # Create quotation if not exists
        if not self.sale_order_id:
            self._create_quotation_from_tender()
        else:
            # If a quotation already exists (pre-selected), make sure links are set
            self._link_existing_quotation(self.sale_order_id)
            # Validate total to guard against manual changes
            self._validate_selected_quotation_total()
        
        # Refresh the view to show the created project and quotation
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }
    
    
    def write(self, vals):
        """Prevent writing when tender is confirmed"""
        # Define fields that are allowed to be written even when confirmed
        allowed_fields = {'project_id', 'sale_order_id', 'state'}
        
        # Check if only division static fields are being written (system-generated metadata)
        # These fields end with _code, _name, or _description and should be allowed
        def is_division_static_field(field_name):
            """Check if field is a division static field (code, name, description)"""
            return (field_name.endswith('_code') or 
                    field_name.endswith('_name') or 
                    field_name.endswith('_description'))
        
        # Allow state changes through action methods
        if 'state' in vals:
            result = super().write(vals)
            # After state change to confirmed, allow setting project_id and sale_order_id
            # These are set during the confirmation process
            if vals.get('state') == 'confirmed':
                remaining_vals = {k: v for k, v in vals.items() if k not in allowed_fields and not is_division_static_field(k)}
                if remaining_vals:
                    # If there are other fields being set, check them
                    for record in self:
                        if record.state == 'confirmed':
                            # Check if trying to uncheck a division checkbox
                            published_divisions = self.env['master.division'].search([('is_published', '=', True)])
                            for division in published_divisions:
                                checkbox_field = division.dynamic_field_name
                                if checkbox_field in remaining_vals:
                                    # If trying to set to False (uncheck), prevent it
                                    if remaining_vals[checkbox_field] is False:
                                        current_value = getattr(record, checkbox_field, False)
                                        if current_value:
                                            raise UserError(_('Cannot deactivate division "%s" when tender is confirmed.') % division.name_en)
                                    # If trying to set to True (check), also prevent it (no new divisions when confirmed)
                                    elif remaining_vals[checkbox_field] is True:
                                        current_value = getattr(record, checkbox_field, False)
                                        if not current_value:
                                            raise UserError(_('Cannot activate new divisions when tender is confirmed.'))
                            
                            # Prevent select_all_divisions changes
                            if 'select_all_divisions' in remaining_vals:
                                raise UserError(_('Cannot modify "Select All Divisions" when tender is confirmed.'))
                            
                            # Check for any other disallowed fields
                            disallowed_fields = set(remaining_vals.keys()) - allowed_fields
                            if disallowed_fields:
                                raise UserError(_('Cannot modify tender when it is confirmed.'))
            return result
        
        # Check if writing to a confirmed tender
        for record in self:
            if record.state == 'confirmed':
                # Allow project_id, sale_order_id, and division static fields to be written even when confirmed
                # Division static fields are system-generated metadata that need to be synced
                only_allowed_fields = all(k in allowed_fields or is_division_static_field(k) for k in vals.keys())
                if only_allowed_fields:
                    return super(Tender, self).write(vals)
                
                # Check if trying to uncheck a division checkbox
                published_divisions = self.env['master.division'].search([('is_published', '=', True)])
                for division in published_divisions:
                    checkbox_field = division.dynamic_field_name
                    if checkbox_field in vals:
                        # If trying to set to False (uncheck), prevent it
                        if vals[checkbox_field] is False:
                            current_value = getattr(record, checkbox_field, False)
                            if current_value:
                                raise UserError(_('Cannot deactivate division "%s" when tender is confirmed.') % division.name_en)
                        # If trying to set to True (check), also prevent it (no new divisions when confirmed)
                        elif vals[checkbox_field] is True:
                            current_value = getattr(record, checkbox_field, False)
                            if not current_value:
                                raise UserError(_('Cannot activate new divisions when tender is confirmed.'))
                
                # Prevent select_all_divisions changes
                if 'select_all_divisions' in vals:
                    raise UserError(_('Cannot modify "Select All Divisions" when tender is confirmed.'))
                
                # Prevent other field modifications
                raise UserError(_('Cannot modify tender when it is confirmed.'))
        
        # Check if any division checkbox is being changed
        checkbox_changed = False
        published_divisions = self.env['master.division'].search([('is_published', '=', True)])
        for division in published_divisions:
            if division.dynamic_field_name in vals:
                checkbox_changed = True
                break
        
        # Also check if select_all_divisions changed
        if 'select_all_divisions' in vals:
            checkbox_changed = True
        
        result = super(Tender, self).write(vals)
        
        # If any checkbox changed, manually trigger recomputation of division totals
        if checkbox_changed:
            for record in self:
                # Manually recompute division totals
                record._compute_division_totals()
                # Manually recompute total amount
                record._compute_total_amount()
        
        return result
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to generate sequence and populate static division fields for new records"""
        for vals in vals_list:
            if not vals.get('sequence_number') or vals.get('sequence_number') == 'New':
                vals['sequence_number'] = self.env['ir.sequence'].next_by_code('tender.estimate') or 'New'
        records = super(Tender, self).create(vals_list)
        for record in records:
            record._populate_static_division_fields()
        return records
    
    def _populate_static_division_fields(self):
        """Populate static division fields for this tender record"""
        # Get all published divisions
        published_divisions = self.env['master.division'].search([('is_published', '=', True)])
        
        # Get Arabic language code
        arabic_lang = self.env['res.lang'].search([('code', 'like', 'ar_%')], limit=1)
        
        for division in published_divisions:
            # Set the static field values
            code_field = f"{division.dynamic_field_name}_code"
            name_field = f"{division.dynamic_field_name}_name"
            desc_field = f"{division.dynamic_field_name}_description"
            # Only set if fields exist on the model
            if code_field in self._fields:
                setattr(self, code_field, division.code)
            if name_field in self._fields:
                setattr(self, name_field, division.name_en)
                # Set Arabic translation for name field
                if arabic_lang:
                    try:
                        self.update_field_translations(name_field, {
                            arabic_lang.code: division.name_ar
                        })
                    except Exception as e:
                        _logger.warning(f"Failed to set translation for {name_field}: {str(e)}")
            if desc_field in self._fields:
                setattr(self, desc_field, division.description_en or '')
                # Set Arabic translation for description field
                if arabic_lang:
                    try:
                        self.update_field_translations(desc_field, {
                            arabic_lang.code: division.description_ar or ''
                        })
                    except Exception as e:
                        _logger.warning(f"Failed to set translation for {desc_field}: {str(e)}")
    
    def _get_approver_users(self, group_xml_id):
        """Get users who have the specified approval group"""
        group = self.env.ref(group_xml_id, raise_if_not_found=False)
        if group:
            return group.users.filtered(lambda u: u.active)
        return self.env['res.users']
    
    def _get_approver_names(self, group_xml_id):
        """Get formatted names of users with approval rights"""
        approver_users = self._get_approver_users(group_xml_id)
        if len(approver_users) == 1:
            return approver_users.name
        elif len(approver_users) == 2:
            return f"{approver_users[0].name} & {approver_users[1].name}"
        elif len(approver_users) > 2:
            names = [user.name for user in approver_users]
            return f"{', '.join(names[:-1])} & {names[-1]}"
        return ""
    
    def _create_tender_approval_activity(self, stage_name, approver_names):
        """Create activity for tender approval for all approver users - avoid duplicates"""
        self.ensure_one()
        group_xml_ids = {
            'estimation': 'nexa_tenders.group_nexa_tender_estimation_approver',
            'review': 'nexa_tenders.group_nexa_tender_review_approver',
            'confirmed': 'nexa_tenders.group_nexa_tender_confirmation_approver',
        }
        group_xml_id = group_xml_ids.get(stage_name)
        if not group_xml_id:
            return
        
        approver_users = self._get_approver_users(group_xml_id)
        if not approver_users:
            return
        
        # Use standard "To Do" activity type
        activity_type = self.env.ref('mail.mail_activity_data_todo')
        
        # Create activities for ALL approver users using activity_schedule (mail module pattern)
        for user in approver_users:
            # Check if activity already exists for this user and record
            existing_activity = self.env['mail.activity'].search([
                ('activity_type_id', '=', activity_type.id),
                ('res_model', '=', 'tender'),
                ('res_id', '=', self.id),
                ('user_id', '=', user.id),
                ('summary', 'ilike', f'Approve Tender {stage_name.title()}'),
                ('active', '=', True),
                ('date_deadline', '>=', fields.Date.today()),
            ], limit=1)
            
            if not existing_activity:
                # Use activity_schedule method (from mail.activity.mixin) - following mail module pattern
                self.activity_schedule(
                    activity_type_id=activity_type.id,
                    user_id=user.id,
                    summary=f'Approve Tender {stage_name.title()}: {self.estimate_name}',
                    note=self._get_tender_approval_note(stage_name),
                    date_deadline=fields.Date.today(),
                    automated=False  # Manual activity, not automated
                )
        
        # Add message to chatter for all approver users
        if approver_users:
            self.message_post(
                body=f'Tender {stage_name.title()} approval requested. Please contact {approver_names} to approve this tender.',
                message_type='notification',
                subtype_xmlid='mail.mt_note',
                partner_ids=approver_users.partner_id.ids
            )
    
    def _get_tender_approval_note(self, stage_name):
        """Generate note for tender approval activity"""
        return f"Please approve tender {stage_name} for {self.estimate_name} (Sequence: {self.sequence_number}) requested by {self.env.user.name}"
    
    def _complete_tender_approval_activities(self, stage_name):
        """Mark ALL tender approval activities as done when any user approves (handles multi-record)."""
        activity_type = self.env.ref('mail.mail_activity_data_todo')
        if not activity_type:
            return
        for tender in self:
            activities = self.env['mail.activity'].search([
                ('res_model', '=', 'tender'),
                ('res_id', '=', tender.id),
                ('activity_type_id', '=', activity_type.id),
                ('summary', 'ilike', f'Approve Tender {stage_name.title()}'),
                ('active', '=', True),
            ])
            if activities:
                activities.action_done()
                tender.message_post(
                    body=f'Tender {stage_name.title()} (ID: {tender.sequence_number or tender.id}) approved by {self.env.user.name}. All approval activities have been completed.',
                    message_type='notification',
                    subtype_xmlid='mail.mt_note'
                )
    
    def _create_project_from_tender(self):
        """Create a project from the confirmed tender"""
        self.ensure_one()
        if not self.client:
            raise UserError(_('Please set a client for the tender before confirming.'))
        
        # Create analytical account for the project
        # Get project plan (preferred) or first available plan
        project_plan_id = self.env['ir.config_parameter'].sudo().get_param('analytic.project_plan')
        if project_plan_id:
            try:
                plan = self.env['account.analytic.plan'].browse(int(project_plan_id))
                if plan.exists():
                    default_plan = plan
                else:
                    default_plan = self.env['account.analytic.plan'].search([], limit=1)
            except (ValueError, TypeError):
                default_plan = self.env['account.analytic.plan'].search([], limit=1)
        else:
            default_plan = self.env['account.analytic.plan'].search([], limit=1)
        
        if not default_plan:
            raise UserError(_('No analytical plan found. Please create an analytical plan first.'))
        
        analytical_account_vals = {
            'name': self.estimate_name or self.sequence_number,
            'partner_id': self.client.id,
            'plan_id': default_plan.id,
        }
        analytical_account = self.env['account.analytic.account'].create(analytical_account_vals)
        
        project_vals = {
            'name': self.estimate_name or self.sequence_number,
            'partner_id': self.client.id,
            'description': self.description or '',
            'allow_billable': True,
            'account_id': analytical_account.id,
        }
        
        # Add project location if available
        if self.project_location:
            project_vals['description'] = f"{project_vals.get('description', '')}\n\nLocation: {self.project_location}".strip()
        
        project = self.env['project.project'].create(project_vals)
        self.project_id = project.id
        # Link tender to project
        project.tender_id = self.id
        
        self.message_post(
            body=f'Project {project.name} has been created from this tender with analytical account {analytical_account.name}.',
            message_type='notification',
            subtype_xmlid='mail.mt_note'
        )
        return project
    
    def _create_quotation_from_tender(self):
        """Create a quotation (sale order) from the confirmed tender"""
        self.ensure_one()
        if not self.client:
            raise UserError(_('Please set a client for the tender before confirming.'))
        
        # Create sale order (quotation)
        sale_order_vals = {
            'partner_id': self.client.id,
            'origin': f'Tender: {self.sequence_number}',
            'currency_id': self.currency_id.id,
        }
        
        sale_order = self.env['sale.order'].create(sale_order_vals)
        self.sale_order_id = sale_order.id
        # Link tender to sale order
        sale_order.tender_id = self.id
        
        # Link project if created
        if self.project_id:
            sale_order.project_id = self.project_id.id
        
        # Get only activated division line models
        division_models = self._get_activated_division_models()
        
        # Get mapping from model to master division
        division_model_to_master = {}
        published_divisions = self.env['master.division'].search([('is_published', '=', True)])
        for division in published_divisions:
            mapping = self.env['division.model.mapping'].search([
                ('master_division_id', '=', division.id),
                ('is_active', '=', True)
            ], limit=1)
            if mapping and mapping.model_name:
                division_model_to_master[mapping.model_name] = division
        
        # Create sale order lines from division lines, grouped by division with sections
        line_count = 0
        sequence = 10
        for div_model in division_models:
            # Get all division lines for this tender
            division_lines = self.env[div_model].search([('tender_id', '=', self.id)], order='sequence, id')
            
            # Skip if no lines
            if not division_lines:
                continue
            
            # Get division info for section header
            master_division = division_model_to_master.get(div_model)
            if master_division:
                # Create section line for this division
                section_name = f"{master_division.code} - {master_division.name_en}"
                self.env['sale.order.line'].create({
                    'order_id': sale_order.id,
                    'display_type': 'line_section',
                    'name': section_name,
                    'sequence': sequence,
                })
                sequence += 10
            
            # Create product lines for this division
            for division_line in division_lines:
                # Check if division line has item and product
                if division_line.division_item_id and division_line.division_item_id.product_id:
                    # Create sale order line
                    self.env['sale.order.line'].create({
                        'order_id': sale_order.id,
                        'product_id': division_line.division_item_id.product_id.id,
                        'name': division_line.name or division_line.item_name,
                        'product_uom_qty': division_line.quantity,
                        'price_unit': division_line.price,
                        'sequence': sequence,
                    })
                    sequence += 10
                    line_count += 1
        
        self.sale_order_id = sale_order.id
        
        self.message_post(
            body=f'Quotation {sale_order.name} has been created from this tender with {line_count} product lines from activated divisions.',
            message_type='notification',
            subtype_xmlid='mail.mt_note'
        )
        return sale_order
    
    def _validate_selected_quotation_total(self):
        """Ensure the chosen quotation total matches the tender total"""
        for tender in self:
            sale_order = tender.sale_order_id
            if not sale_order:
                continue
            
            # Enforce currency alignment before comparing totals
            if sale_order.currency_id and tender.currency_id and sale_order.currency_id != tender.currency_id:
                raise UserError(_('The selected quotation currency (%s) does not match the tender currency (%s).') % (
                    sale_order.currency_id.display_name,
                    tender.currency_id.display_name,
                ))
            
            currency = sale_order.currency_id or tender.currency_id
            precision = (currency.rounding if currency else 0.01)
            if float_compare(sale_order.amount_total, tender.total_amount, precision_rounding=precision):
                raise UserError(_('The selected quotation total (%s) must equal the tender total (%s).') % (
                    sale_order.amount_total,
                    tender.total_amount,
                ))
    
    def _link_existing_project(self, project):
        """Attach an existing project to this tender if needed"""
        if project and project.tender_id != self:
            project.tender_id = self.id
    
    def _link_existing_quotation(self, sale_order):
        """Attach an existing quotation to this tender and sync project"""
        if not sale_order:
            return
        
        vals = {}
        if sale_order.tender_id != self:
            vals['tender_id'] = self.id
        if self.project_id and sale_order.project_id != self.project_id:
            vals['project_id'] = self.project_id.id
        if vals:
            sale_order.write(vals)
    
    def _ensure_project_and_quotation(self):
        """Create missing project/quotation or link the selected ones"""
        for tender in self:
            # Link or create project
            if tender.project_id:
                tender._link_existing_project(tender.project_id)
            else:
                tender._create_project_from_tender()
            
            # Link or create quotation
            if tender.sale_order_id:
                tender._validate_selected_quotation_total()
                tender._link_existing_quotation(tender.sale_order_id)
            else:
                tender._create_quotation_from_tender()
    