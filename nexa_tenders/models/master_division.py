from odoo import api, fields, models
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)

class MasterDivision(models.Model):
    _name = 'master.division'
    _description = 'Master Division'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Technical code: used for dynamic field/model naming. Locked after creation.
    code = fields.Char(string='Technical Code', required=True, tracking=True, readonly=True)
    # User-facing code: can be edited without impacting technical names.
    display_code = fields.Char(string='Display Code', required=True, tracking=True)
    name_ar = fields.Char(string='Name (Arabic)', required=True, tracking=True)
    name_en = fields.Char(string='Name (English)', required=True, tracking=True)
    description_ar = fields.Text(string='Description (Arabic)', tracking=True)
    description_en = fields.Text(string='Description (English)', tracking=True)
    subdivision_ids = fields.One2many('sub.division', 'master_division_id', string='Subdivisions')
    display_name = fields.Char(string='Display Name', compute='_compute_display_name', store=False)
    
    # Dynamic publishing fields
    is_published = fields.Boolean(string='Published', default=False, help='When checked, this division will appear as a notebook page in tender forms', tracking=True)
    dynamic_field_name = fields.Char(string='Dynamic Field Name', help='Technical field name for the tender model (e.g., nx_05_checkbox)', tracking=True)
    dynamic_model_name = fields.Char(string='Dynamic Model Name', help='Technical model name for the dynamic model (e.g., nx.05.page)', tracking=True)
    
    # Dynamic view tracking fields
    dynamic_view_ids = fields.One2many('ir.ui.view', 'master_division_id', string='Dynamic Views', 
                                      help='All dynamic views created for this division')
    
    # Computed field for dynamic views summary
    dynamic_views_summary = fields.Char(string='Dynamic Views Summary', compute='_compute_dynamic_views_summary', store=False)
    
    @api.depends('name_ar', 'name_en', 'display_code')
    def _compute_display_name(self):
        lang = self.env.user.lang or 'en_US'
        is_arabic = lang.startswith('ar_')
        for record in self:
            name = record.name_ar if is_arabic else record.name_en
            display_code = record.display_code or record.code
            record.display_name = f"{name} ({display_code})"
    
    def get_translated_name(self):
        """Get the division name based on the current user's language"""
        lang = self.env.user.lang or 'en_US'
        is_arabic = lang.startswith('ar_')
        return self.name_ar if is_arabic else self.name_en
    
    def _create_page_string_translations(self, division, view_id):
        """Create translation entries for division page strings in views"""
        # Get Arabic language code
        arabic_lang = self.env['res.lang'].search([('code', 'like', 'ar_%')], limit=1)
        if not arabic_lang:
            return
        
        # Get the view
        view = self.env['ir.ui.view'].browse(view_id)
        if not view.exists():
            return
        
        # Use Odoo's update_field_translations method to set translations
        # This properly handles the arch_db JSON field translations
        translations = {
            arabic_lang.code: {
                division.name_en: division.name_ar,
                f"{division.name_en} Lines": f"{division.name_ar} البنود",
                f"{division.name_en} Totals": f"{division.name_ar} الإجماليات",
                "Master Division Details": "تفاصيل القسم الرئيسي",
                "Code": "الكود",
                "Name": "الاسم",
                "Description": "الوصف",
                "Lines": "البنود",
                "Totals": "الإجماليات",
                "Total Amount": "المبلغ الإجمالي",
                "Total": "الإجمالي",
                "Unit Cost": "تكلفة الوحدة",
                "Unit Price": "سعر الوحدة",
                "Computed Unit Price": "سعر الوحدة المحسوب",
                "Price": "السعر",
                "Computed Price": "السعر المحسوب",
                "Margin (%)": "الهامش (%)",
                "Margin": "الهامش",
                "Estimation Lines": "خطوط التقدير",
                "Quantity": "الكمية",
                "Cost": "التكلفة",
                "Total Cost": "التكلفة الإجمالية",
                "Item Name": "اسم العنصر",
                "Unit": "الوحدة",
            }
        }
        
        try:
            view.update_field_translations('arch_db', translations)
            _logger.info(f"Created translations for division page view: {division.name_en}")
        except Exception as e:
            _logger.error(f"Failed to create translations for division {division.name_en}: {str(e)}")
    
    def _create_checkbox_field_translations(self, division):
        """Create translation entries for checkbox field labels (field descriptions)"""
        # Get Arabic language code
        arabic_lang = self.env['res.lang'].search([('code', 'like', 'ar_%')], limit=1)
        if not arabic_lang:
            return
        
        # Get the checkbox field
        tender_model = self.env['ir.model'].search([('model', '=', 'tender')])
        checkbox_field = self.env['ir.model.fields'].search([
            ('model_id', '=', tender_model.id),
            ('name', '=', division.dynamic_field_name)
        ], limit=1)
        
        if checkbox_field:
            # Update field description translations using update_field_translations
            try:
                checkbox_field.update_field_translations('field_description', {
                    arabic_lang.code: division.name_ar
                })
                _logger.info(f"Created translation for checkbox field: {division.name_en}")
            except Exception as e:
                _logger.error(f"Failed to create translation for checkbox field {division.name_en}: {str(e)}")
    
    def _create_static_field_translations(self, division):
        """Create translation entries for static field labels (Code, Name, Description field descriptions)"""
        # Get Arabic language code
        arabic_lang = self.env['res.lang'].search([('code', 'like', 'ar_%')], limit=1)
        if not arabic_lang:
            return
        
        # Get the static fields
        tender_model = self.env['ir.model'].search([('model', '=', 'tender')])
        code_field = self.env['ir.model.fields'].search([
            ('model_id', '=', tender_model.id),
            ('name', '=', f"{division.dynamic_field_name}_code")
        ], limit=1)
        name_field = self.env['ir.model.fields'].search([
            ('model_id', '=', tender_model.id),
            ('name', '=', f"{division.dynamic_field_name}_name")
        ], limit=1)
        desc_field = self.env['ir.model.fields'].search([
            ('model_id', '=', tender_model.id),
            ('name', '=', f"{division.dynamic_field_name}_description")
        ], limit=1)
        
        # Translate field descriptions using update_field_translations
        field_translations = [
            (code_field, f'{division.name_ar} - الكود'),
            (name_field, f'{division.name_ar} - الاسم'),
            (desc_field, f'{division.name_ar} - الوصف'),
        ]
        
        for field, value in field_translations:
            if field:
                try:
                    field.update_field_translations('field_description', {
                        arabic_lang.code: value
                    })
                except Exception as e:
                    _logger.error(f"Failed to create translation for field {field.name}: {str(e)}")
        
        _logger.info(f"Created translations for static fields: {division.name_en}")
    
    @api.depends('dynamic_view_ids', 'is_published')
    def _compute_dynamic_views_summary(self):
        """Compute summary of dynamic views for this division"""
        for record in self:
            if not record.is_published:
                record.dynamic_views_summary = "Not published"
            elif not record.dynamic_view_ids:
                record.dynamic_views_summary = "No dynamic views created"
            else:
                view_count = len(record.dynamic_view_ids)
                view_types = []
                for view in record.dynamic_view_ids:
                    if 'checkbox' in view.name:
                        view_types.append('Checkbox')
                    elif 'page' in view.name:
                        view_types.append('Page')
                    else:
                        view_types.append('Other')
                
                record.dynamic_views_summary = f"{view_count} view(s): {', '.join(set(view_types))}"
    
    @api.model_create_multi
    def create(self, vals_list):
        # Restrict manual creation to install/post-init flows
        if not (self.env.context.get('allow_master_division_creation') or self.env.context.get('install_mode')):
            raise ValidationError('Creation of master divisions is restricted to predefined data.')

        # Handle batch creation properly
        for vals in vals_list:
            if vals.get('code') and not vals.get('display_code'):
                vals['display_code'] = vals['code']

            # Generate dynamic field name if not provided
            if not vals.get('dynamic_field_name') and vals.get('code'):
                field_name = vals['code'].lower().replace(' ', '_').replace('-', '_')
                vals['dynamic_field_name'] = f"nx_{field_name}_checkbox"
            
            # Generate dynamic model name if not provided
            if not vals.get('dynamic_model_name') and vals.get('code'):
                model_name = vals['code'].lower().replace(' ', '.').replace('-', '.')
                vals['dynamic_model_name'] = f"nx_{model_name}_page"
        
        return super(MasterDivision, self).create(vals_list)
    
    def action_publish(self):
        """Publish the division using predefined models instead of dynamic creation"""
        for record in self:
            # Get the predefined model name for this division
            predefined_model = self._get_predefined_model_name(record)
            if not predefined_model:
                raise ValidationError(f"No predefined model found for division {record.name_en}. Please create a division model mapping first.")
            
            # Create dynamic boolean field in tender model
            self._create_dynamic_boolean_field(record)
            
            # COMMENTED OUT: Dynamic model creation - now using predefined models
            # self._create_dynamic_model(record)
            
            # Create static One2many field in tender model using predefined model
            self._create_static_one2many_field_predefined(record, predefined_model)
            
            # Create dynamic views
            self._create_dynamic_checkboxes_view(record)
            self._create_dynamic_pages_view_predefined(record, predefined_model)
            # COMMENTED OUT: Dynamic line views - predefined models already have their views
            # self._create_dynamic_line_views(record)
            
            # Mark as published
            record.is_published = True
            
            # Clear cache to make changes immediately visible
            self.env.registry.clear_cache()
            _logger.info(f"Cleared cache after publishing division {record.name_en}")
            
            _logger.info(f"Published division {record.name_en} using predefined model {predefined_model}")
    
    def action_unpublish(self):
        """Unpublish the division to remove dynamic fields and models"""
        for record in self:
            # First remove dynamic views
            self._remove_dynamic_checkboxes_view(record)
            self._remove_dynamic_pages_view(record)
            # COMMENTED OUT: Dynamic line views removal - predefined models keep their views
            # self._remove_dynamic_line_views(record)
            
            # Then remove static One2many field
            self._remove_static_one2many_field(record)
            
            # COMMENTED OUT: Dynamic model removal - predefined models are not removed
            # try:
            #     self._remove_dynamic_model(record)
            # except Exception as e:
            #     _logger.warning(f"Could not remove dynamic model {record.dynamic_model_name}: {str(e)}")
            #     _logger.info(f"Dynamic model {record.dynamic_model_name} may contain data and cannot be removed")
            
            # Then remove dynamic field
            self._remove_dynamic_field(record)
            
            # Mark as unpublished
            record.is_published = False
            
            # Clear cache to make changes immediately visible
            self.env.registry.clear_cache()
            _logger.info(f"Cleared cache after unpublishing division {record.name_en}")
            
            _logger.info(f"Unpublished division {record.name_en}")
    
    def _get_predefined_model_name(self, division):
        """Get the predefined model name for a division from the mapping"""
        mapping = self.env['division.model.mapping'].search([
            ('master_division_id', '=', division.id),
            ('is_active', '=', True)
        ], limit=1)
        return mapping.model_name if mapping else False
    
    def _create_static_one2many_field_predefined(self, division, predefined_model):
        """Verify static One2many field exists in tender model using predefined model"""
        static_field_name = f"{predefined_model}_line_ids"
        
        # Check if the static field exists in tender model
        tender_model = self.env['tender']
        if hasattr(tender_model, static_field_name):
            _logger.info(f"Static field {static_field_name} exists in tender model for division {division.name_en}")
        else:
            _logger.warning(f"Static field {static_field_name} not found in tender model for division {division.name_en}")
            _logger.info(f"Please ensure the field {static_field_name} is defined in the tender model")
        
        # The static fields are already defined in tender.py, so no dynamic creation needed
        _logger.info(f"Using static One2many field: {static_field_name} -> {predefined_model}")
    
    def _create_dynamic_pages_view_predefined(self, division, predefined_model):
        """Create individual page view for this specific division using predefined model"""
        view_name = f"tender.dynamic_page_{division.id}.form"
        existing_view = self.env['ir.ui.view'].search([
            ('name', '=', view_name)
        ])
        
        # Build the XML for this specific division page with static fields
        checkbox_field = division.dynamic_field_name
        code_field = f"{division.dynamic_field_name}_code"
        name_field = f"{division.dynamic_field_name}_name"
        description_field = f"{division.dynamic_field_name}_description"
        # Use the static predefined model field name
        line_field = f"{predefined_model}_line_ids"
        
        # Total field for this division
        total_amount_field = f"{predefined_model}_total_amount"
        
        # Use English name as the source string (will be translated via ir.translation)
        division_name_en = division.name_en
        division_name_ar = division.name_ar
        
        pages_xml = f'''<page string="{division_name_en}" invisible="not {checkbox_field}">
            <group string="Master Division Details">
                <field name="{code_field}" readonly="1" string="Code"/>
                <field name="{name_field}" readonly="1" string="Name"/>
                <field name="{description_field}" readonly="1" string="Description"/>
            </group>
            <group string="{division_name_en} Lines">
                <field name="{line_field}" context="{{'default_master_division_id': {division.id}}}" nolabel="1">
                    <list string="{division_name_en} Lines" editable="bottom">
                        <field name="sequence" readonly="1" optional="hide" column_invisible="1"/>
                        <field name="code" readonly="1" optional="show"/>
                        <field name="division_item_id" domain="[('sub_division_id.master_division_id', '=', master_division_id)]" readonly="parent.state == 'confirmed'" optional="show"/>
                        <field name="item_name" readonly="1" optional="show"/>
                        <field name="unit" readonly="1" optional="show"/>
                        <field name="quantity" readonly="parent.state == 'confirmed'" optional="show"/>
                        <field name="cost" readonly="1" optional="show"/>
                        <field name="unit_cost" readonly="1" optional="show"/>
                        <field name="margin" readonly="parent.state == 'confirmed' or parent.state == 'draft'" optional="show"/>
                        <field name="price" readonly="parent.state == 'confirmed' or parent.state == 'draft'" optional="show"/>
                        <field name="total_amount" readonly="1" sum="Total"/>
                        <button name="action_open_estimation_lines_wizard" string="Estimation Lines" type="object" icon="fa-list" class="btn-sm" invisible="parent.state == 'draft'"/>
                        <field name="master_division_id" optional="hide"/>
                    </list>
                </field>
            </group>
            <group string="{division.name_en} Totals" class="o_group o_label_nowrap">
                <field name="{total_amount_field}" string="Total Amount" readonly="1" widget="monetary" class="text-end font-weight-bold"/>
            </group>
        </page>'''
        
        # Create the view architecture
        view_arch = f'<xpath expr="//notebook" position="inside">{pages_xml}</xpath>'
        
        try:
            inherit_id = self.env.ref('nexa_tenders.view_tender_form').id
            
            if existing_view:
                # Update existing view - force update to fix field references
                existing_view.write({
                    'arch': view_arch,
                })
                # Invalidate the view cache
                existing_view.invalidate_recordset(['arch'])
                # Clear view cache
                self.env.registry.clear_cache()
                # Update translations for the view
                self._create_page_string_translations(division, existing_view.id)
                
                # Update translations for checkbox and static field labels
                self._create_checkbox_field_translations(division)
                self._create_static_field_translations(division)
                
                _logger.info(f"Updated dynamic page view for division: {division.name_en}")
            else:
                # Create new view
                new_view = self.env['ir.ui.view'].create({
                    'name': view_name,
                    'model': 'tender',
                    'inherit_id': inherit_id,
                    'arch': view_arch,
                    'priority': 11,
                    'master_division_id': division.id,
                })
                _logger.info(f"Created dynamic page view for division: {division.name_en}")
                
                # Create translations for the page strings
                self._create_page_string_translations(division, new_view.id)
                
                # Create translations for checkbox and static field labels
                self._create_checkbox_field_translations(division)
                self._create_static_field_translations(division)
                
                # Update the division record to reference the created view
                division.write({
                    'dynamic_view_ids': [(4, new_view.id)]
                })
        except Exception as e:
            _logger.error(f"Failed to create/update dynamic page view for division {division.name_en}: {str(e)}")
    
    def _create_dynamic_boolean_field(self, division):
        """Create dynamic boolean field in tender model"""
        field_name = division.dynamic_field_name
        
        # Check if field already exists
        tender_model = self.env['ir.model'].search([('model', '=', 'tender')])
        existing_field = self.env['ir.model.fields'].search([
            ('model_id', '=', tender_model.id),
            ('name', '=', field_name)
        ])
        
        if not existing_field:
            # Create the boolean field
            self.env['ir.model.fields'].create({
                'name': field_name,
                'model_id': tender_model.id,
                'field_description': division.name_en,
                'ttype': 'boolean',
                'store': True,
                'state': 'manual',
            })
            _logger.info(f"Created dynamic boolean field: {field_name}")
            # Create translation for the new field
            self._create_checkbox_field_translations(division)
        else:
            _logger.info(f"Field {field_name} already exists")
            # Update translation if field already exists
            self._create_checkbox_field_translations(division)
        
        # Create static fields for division details
        self._create_static_division_fields(division)
    
    def _create_static_division_fields(self, division):
        """Create static fields for division details with actual values"""
        tender_model = self.env['ir.model'].search([('model', '=', 'tender')])
        
        # Create static fields for code, name_en, and description_en
        static_fields = [
            {
                'name': f"{division.dynamic_field_name}_code",
                'field_description': f'{division.name_en} - Code',
                'ttype': 'char',
                'store': True,
                'state': 'manual',
            },
            {
                'name': f"{division.dynamic_field_name}_name",
                'field_description': f'{division.name_en} - Name',
                'ttype': 'char',
                'store': True,
                'state': 'manual',
                'translate': True,
            },
            {
                'name': f"{division.dynamic_field_name}_description",
                'field_description': f'{division.name_en} - Description',
                'ttype': 'text',
                'store': True,
                'state': 'manual',
                'translate': True,
            }
        ]
        
        for field_data in static_fields:
            existing_field = self.env['ir.model.fields'].search([
                ('model_id', '=', tender_model.id),
                ('name', '=', field_data['name'])
            ])
            
            if not existing_field:
                self.env['ir.model.fields'].create({
                    'model_id': tender_model.id,
                    **field_data
                })
                _logger.info(f"Created static field: {field_data['name']}")
            else:
                # Update existing field to enable translation if needed
                if 'translate' in field_data and field_data.get('translate') and not existing_field.translate:
                    existing_field.write({'translate': True})
                    _logger.info(f"Updated field {field_data['name']} to enable translation")
                _logger.info(f"Field {field_data['name']} already exists")
        
        # Update all existing tender records to populate these fields
        self._populate_static_division_fields(division)
    
    def _populate_static_division_fields(self, division):
        """Populate static division fields for all existing tender records"""
        tender_model = self.env['tender']
        tenders = tender_model.search([])
        
        # Get Arabic language code
        arabic_lang = self.env['res.lang'].search([('code', 'like', 'ar_%')], limit=1)
        
        name_field = f"{division.dynamic_field_name}_name"
        desc_field = f"{division.dynamic_field_name}_description"
        
        # Use sudo() to bypass write restrictions for system-level operations
        for tender in tenders:
            # Use write with sudo to properly bypass access controls
            tender.sudo().write({
                f"{division.dynamic_field_name}_code": division.display_code or division.code,
                name_field: division.name_en,
                desc_field: division.description_en or '',
            })
            
            # Set Arabic translations for name and description fields
            if arabic_lang and name_field in tender._fields:
                try:
                    tender.sudo().update_field_translations(name_field, {
                        arabic_lang.code: division.name_ar
                    })
                except Exception as e:
                    _logger.warning(f"Failed to set translation for {name_field}: {str(e)}")
            
            if arabic_lang and desc_field in tender._fields:
                try:
                    tender.sudo().update_field_translations(desc_field, {
                        arabic_lang.code: division.description_ar or ''
                    })
                except Exception as e:
                    _logger.warning(f"Failed to set translation for {desc_field}: {str(e)}")
        
        _logger.info(f"Populated static fields for division {division.name_en} in {len(tenders)} tender records")
    
    def write(self, vals):
        """Override write to update static fields and translations when division details change"""
        if 'code' in vals and not (self.env.context.get('allow_master_division_code_edit') or self.env.context.get('install_mode')):
            raise ValidationError('Technical Code is immutable; use Display Code for user-facing changes.')

        result = super(MasterDivision, self).write(vals)

        # If division details changed and it's published, update static fields and translations (multi-record safe)
        if any(field in vals for field in ['code', 'display_code', 'name_en', 'description_en', 'name_ar', 'description_ar']):
            for rec in self.filtered(lambda r: r.is_published):
                rec._update_static_division_fields()
                # Update checkbox and static field translations
                rec._create_checkbox_field_translations(rec)
                rec._create_static_field_translations(rec)

        return result
    
    def _update_static_division_fields(self):
        """Update static division fields for all existing tender records"""
        tender_model = self.env['tender']
        tenders = tender_model.search([])
        
        # Get Arabic language code
        arabic_lang = self.env['res.lang'].search([('code', 'like', 'ar_%')], limit=1)
        
        name_field = f"{self.dynamic_field_name}_name"
        desc_field = f"{self.dynamic_field_name}_description"
        
        # Use sudo() to bypass write restrictions for system-level operations
        for tender in tenders:
            # Use write with sudo to properly bypass access controls
            tender.sudo().write({
                f"{self.dynamic_field_name}_code": self.display_code or self.code,
                name_field: self.name_en,
                desc_field: self.description_en or '',
            })
            
            # Update Arabic translations for name and description fields
            if arabic_lang and name_field in tender._fields:
                try:
                    tender.sudo().update_field_translations(name_field, {
                        arabic_lang.code: self.name_ar
                    })
                except Exception as e:
                    _logger.warning(f"Failed to update translation for {name_field}: {str(e)}")
            
            if arabic_lang and desc_field in tender._fields:
                try:
                    tender.sudo().update_field_translations(desc_field, {
                        arabic_lang.code: self.description_ar or ''
                    })
                except Exception as e:
                    _logger.warning(f"Failed to update translation for {desc_field}: {str(e)}")
        
        _logger.info(f"Updated static fields for division {self.name_en} in {len(tenders)} tender records")
    
    
    def _create_dynamic_checkboxes_view(self, division):
        """Create individual checkbox view for this specific division"""
        view_name = f"tender.dynamic_checkbox_{division.id}.form"
        existing_view = self.env['ir.ui.view'].search([
            ('name', '=', view_name)
        ])
        
        # Build the XML for this specific division checkbox
        checkbox_field = division.dynamic_field_name
        checkboxes_xml = f'''<field name="{checkbox_field}" widget="checkbox" readonly="state == 'confirmed'"/>'''
        
        # Create the view architecture
        # Use @name instead of @string because @string gets translated and breaks in other languages
        view_arch = f'<xpath expr="//page[@name=\'divisions\']//group[2]" position="inside">{checkboxes_xml}</xpath>'
        
        try:
            inherit_id = self.env.ref('nexa_tenders.view_tender_form').id
            
            if existing_view:
                # Check if the view has the old XPath and needs updating
                old_xpath = "//page[@string='Divisions']"
                if old_xpath in existing_view.arch:
                    # Update existing view with new XPath
                    existing_view.write({
                        'arch': view_arch,
                    })
                    # Invalidate cache to ensure changes take effect
                    existing_view.invalidate_recordset(['arch'])
                    self.env.registry.clear_cache()
                    _logger.info(f"Updated dynamic checkbox view XPath for division: {division.name_en}")
                else:
                    # Update existing view (field might have changed)
                    existing_view.write({'arch': view_arch})
                    _logger.info(f"Updated dynamic checkbox view for division: {division.name_en}")
            else:
                # Create new view
                new_view = self.env['ir.ui.view'].create({
                    'name': view_name,
                    'model': 'tender',
                    'inherit_id': inherit_id,
                    'arch': view_arch,
                    'priority': 10,
                    'master_division_id': division.id,
                })
                _logger.info(f"Created dynamic checkbox view for division: {division.name_en}")
                
                # Update the division record to reference the created view
                division.write({
                    'dynamic_view_ids': [(4, new_view.id)]
                })
        except Exception as e:
            _logger.error(f"Failed to create/update dynamic checkbox view for division {division.name_en}: {str(e)}")
    
    @api.model
    def update_all_checkbox_views_xpath(self):
        """Update all existing checkbox views to use @name instead of @string in XPath
        This method is called automatically from data file on module upgrade"""
        _logger.info("Starting update of all checkbox views XPath...")
        updated_count = 0
        
        # Find all published divisions
        published_divisions = self.search([('is_published', '=', True)])
        
        for division in published_divisions:
            view_name = f"tender.dynamic_checkbox_{division.id}.form"
            existing_view = self.env['ir.ui.view'].search([
                ('name', '=', view_name)
            ], limit=1)
            
            if existing_view:
                # Update the view with new XPath (always update on upgrade)
                checkbox_field = division.dynamic_field_name
                checkboxes_xml = f'''<field name="{checkbox_field}" widget="checkbox" readonly="state == 'confirmed'"/>'''
                view_arch = f'<xpath expr="//page[@name=\'divisions\']//group[2]" position="inside">{checkboxes_xml}</xpath>'
                
                existing_view.write({
                    'arch': view_arch,
                })
                existing_view.invalidate_recordset(['arch'])
                updated_count += 1
                _logger.info(f"Updated checkbox view XPath for division: {division.name_en}")
        
        # Clear cache after all updates
        self.env.registry.clear_cache()
        _logger.info(f"Completed update of {updated_count} checkbox views XPath")
    
    @api.model
    def update_all_page_views_translations(self):
        """Update translations for all existing division page views
        This method is called automatically from data file on module upgrade"""
        try:
            _logger.info("Starting update of all page view translations...")
            updated_count = 0
            
            # Find all published divisions
            published_divisions = self.search([('is_published', '=', True)])
            
            for division in published_divisions:
                view_name = f"tender.dynamic_page_{division.id}.form"
                existing_view = self.env['ir.ui.view'].search([
                    ('name', '=', view_name)
                ], limit=1)
                
                if existing_view:
                    # Update translations for the view
                    # Call on the division record itself (self will be division)
                    division._create_page_string_translations(division, existing_view.id)
                    
                    # Update translations for checkbox and static field labels
                    division._create_checkbox_field_translations(division)
                    division._create_static_field_translations(division)
                    
                    updated_count += 1
                    _logger.info(f"Updated translations for page view: {division.name_en}")
            
            # Also update translations for all divisions (even if views don't exist yet)
            # This ensures checkbox field translations are created
            for division in published_divisions:
                division._create_checkbox_field_translations(division)
                division._create_static_field_translations(division)
            
            # Clear cache after all updates
            self.env.registry.clear_cache()
            _logger.info(f"Completed update of {updated_count} page view translations")
        except Exception as e:
            _logger.error(f"Error in update_all_page_views_translations: {str(e)}")
            raise
    

    def _remove_static_one2many_field(self, division):
        """Note: Static One2many fields are not removed, just marked as unused"""
        # Get the predefined model name for this division
        predefined_model = self._get_predefined_model_name(division)
        if predefined_model:
            static_field_name = f"{predefined_model}_line_ids"
            _logger.info(f"Division {division.name_en} unpublished. Static field {static_field_name} remains in tender model but will not be used in views")
        else:
            _logger.info(f"No predefined model found for division {division.name_en}, no static field to handle")
    
                
    def _remove_dynamic_field(self, division):
        """Remove dynamic field from tender model"""
        field_name = division.dynamic_field_name
        tender_model = self.env['ir.model'].search([('model', '=', 'tender')])
        
        if tender_model:
            # Remove the main checkbox field
            existing_field = self.env['ir.model.fields'].search([
                ('model_id', '=', tender_model.id),
                ('name', '=', field_name)
            ])
            
            if existing_field:
                existing_field.unlink()
            
            # Remove static division fields
            static_field_names = [
                f"{division.dynamic_field_name}_code",
                f"{division.dynamic_field_name}_name",
                f"{division.dynamic_field_name}_description"
            ]
            
            for static_field_name in static_field_names:
                existing_static_field = self.env['ir.model.fields'].search([
                    ('model_id', '=', tender_model.id),
                    ('name', '=', static_field_name)
                ])
                
                if existing_static_field:
                    existing_static_field.unlink()
    
    
    def _remove_dynamic_checkboxes_view(self, division):
        """Remove individual checkbox view for this specific division"""
        view_name = f"tender.dynamic_checkbox_{division.id}.form"
        existing_view = self.env['ir.ui.view'].search([
            ('name', '=', view_name)
        ])
        
        if existing_view:
            existing_view.unlink()
            division.write({
                'dynamic_view_ids': [(3, existing_view.id)]
            })
            _logger.info(f"Removed dynamic checkbox view for division: {division.name_en}")
    
    def _remove_dynamic_pages_view(self, division):
        """Remove individual page view for this specific division"""
        view_name = f"tender.dynamic_page_{division.id}.form"
        existing_view = self.env['ir.ui.view'].search([
            ('name', '=', view_name)
        ])
        
        if existing_view:
            existing_view.unlink()
            division.write({
                'dynamic_view_ids': [(3, existing_view.id)]
            })
            _logger.info(f"Removed dynamic page view for division: {division.name_en}")

    def _remove_dynamic_line_views(self, division):
        """Remove dynamic line views for the division line model"""
        model_name = division.dynamic_model_name
        
        view_names = [
            f'{division.name_en} Lines list',
            f'{division.name_en} Lines Form', 
            f'{division.name_en} Lines Search'
        ]
        
        for view_name in view_names:
            existing_view = self.env['ir.ui.view'].search([
                ('name', '=', view_name),
                ('model', '=', model_name)
            ])
            
            if existing_view:
                existing_view.unlink()
                _logger.info(f"Removed dynamic line view: {view_name}")
            else:
                _logger.info(f"Dynamic line view {view_name} not found")

    def unlink(self):
        """Clean up dynamic views when master division is deleted"""
        for record in self:
            if record.is_published:
                self.action_unpublish()
        
        return super(MasterDivision, self).unlink()
    
    def has_dynamic_views(self):
        """Check if this division has dynamic views created"""
        return bool(self.dynamic_view_ids)
    
    def get_dynamic_views_info(self):
        """Get information about dynamic views for this division"""
        info = {
            'division_name': self.name_en,
            'division_code': self.code,
            'has_checkbox_view': bool(self.env['ir.ui.view'].search([('name', '=', f"tender.dynamic_checkbox_{self.id}.form")]).id),
            'has_page_view': bool(self.env['ir.ui.view'].search([('name', '=', f"tender.dynamic_page_{self.id}.form")]).id),
            'checkbox_view_name': self.env['ir.ui.view'].search([('name', '=', f"tender.dynamic_checkbox_{self.id}.form")]).name if self.env['ir.ui.view'].search([('name', '=', f"tender.dynamic_checkbox_{self.id}.form")]).id else None,
            'page_view_name': self.env['ir.ui.view'].search([('name', '=', f"tender.dynamic_page_{self.id}.form")]).name if self.env['ir.ui.view'].search([('name', '=', f"tender.dynamic_page_{self.id}.form")]).id else None,
            'dynamic_field_name': self.dynamic_field_name,
        }
        return info
    
    @api.model
    def get_all_dynamic_views_info(self):
        """Get information about all master divisions with dynamic views"""
        divisions_with_views = self.search([
            ('dynamic_view_ids', '!=', False)
        ])
        
        return [division.get_dynamic_views_info() for division in divisions_with_views]
    
    @api.model
    def get_all_dynamic_views(self):
        """Get all dynamic views across all divisions"""
        return self.env['ir.ui.view'].search([
            ('master_division_id', '!=', False)
        ])
    
    @api.model
    def find_by_dynamic_view(self, view_id):
        """Find master division by dynamic view ID"""
        return self.search([
            ('dynamic_view_ids', 'in', view_id)
        ])
    
    def get_checkbox_views(self):
        """Get all checkbox views for this division"""
        return self.dynamic_view_ids.filtered(lambda v: 'checkbox' in v.name)
    
    def get_page_views(self):
        """Get all page views for this division"""
        return self.dynamic_view_ids.filtered(lambda v: 'page' in v.name)
    
    def get_view_by_type(self, view_type):
        """Get views by type (checkbox, page, etc.)"""
        if view_type == 'checkbox':
            return self.get_checkbox_views()
        elif view_type == 'page':
            return self.get_page_views()
        else:
            return self.dynamic_view_ids.filtered(lambda v: view_type in v.name)
    
    @api.model
    def sync_existing_dynamic_views(self):
        """Sync existing dynamic views with their master divisions"""
        published_divisions = self.search([('is_published', '=', True)])
        
        for division in published_divisions:
            checkbox_view_name = f"tender.dynamic_checkbox_{division.id}.form"
            existing_checkbox_view = self.env['ir.ui.view'].search([
                ('name', '=', checkbox_view_name)
            ])
            
            if existing_checkbox_view and existing_checkbox_view not in division.dynamic_view_ids:
                existing_checkbox_view.write({
                    'master_division_id': division.id
                })
                division.write({
                    'dynamic_view_ids': [(4, existing_checkbox_view.id)]
                })
                _logger.info(f"Synced existing checkbox view for division: {division.name_en}")
            
            page_view_name = f"tender.dynamic_page_{division.id}.form"
            existing_page_view = self.env['ir.ui.view'].search([
                ('name', '=', page_view_name)
            ])
            
            if existing_page_view and existing_page_view not in division.dynamic_view_ids:
                existing_page_view.write({
                    'master_division_id': division.id
                })
                division.write({
                    'dynamic_view_ids': [(4, existing_page_view.id)]
                })
                _logger.info(f"Synced existing page view for division: {division.name_en}")
    
    @api.model
    def refresh_all_published_views(self):
        """Refresh all views for published divisions to update field references"""
        published_divisions = self.search([('is_published', '=', True)])
        for division in published_divisions:
            predefined_model = self._get_predefined_model_name(division)
            if predefined_model:
                try:
                    self._create_dynamic_pages_view_predefined(division, predefined_model)
                    _logger.info(f"Refreshed view for division: {division.name_en}")
                except Exception as e:
                    _logger.error(f"Failed to refresh view for division {division.name_en}: {str(e)}")
        # Clear cache after refreshing all views
        self.env.registry.clear_cache()
        _logger.info(f"Refreshed {len(published_divisions)} published division views")
        return True
    
    @api.model
    def create_default_csi_divisions(self):
        """Create default CSI divisions with their mappings"""
        # First create the mappings which will also create the divisions
        self.env['division.model.mapping'].with_context(allow_master_division_creation=True).create_default_mappings()
        _logger.info("Created default CSI divisions and mappings")
        return True

    @api.model
    def fill_missing_display_codes(self):
        """Populate display_code for existing records if empty (non-destructive)."""
        divisions = self.search([('display_code', '=', False)])
        for division in divisions:
            division.with_context(allow_master_division_code_edit=True).sudo().write({
                'display_code': division.code,
            })
        _logger.info("Filled display_code for %s master divisions", len(divisions))
        return True