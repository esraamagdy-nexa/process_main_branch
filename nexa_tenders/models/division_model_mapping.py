from odoo import api, fields, models
import logging

_logger = logging.getLogger(__name__)

class DivisionModelMapping(models.Model):
    """Mapping between master divisions and their predefined models"""
    _name = 'division.model.mapping'
    _description = 'Division Model Mapping'
    _rec_name = 'master_division_id'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    master_division_id = fields.Many2one('master.division', string='Master Division', required=True, tracking=True)
    model_name = fields.Char(string='Model Name', required=True, tracking=True)
    model_description = fields.Char(string='Model Description', tracking=True)
    is_active = fields.Boolean(string='Active', default=True, tracking=True)
    
    # Computed fields for comprehensive information
    access_rights_info = fields.Html(string='Access Rights Information', compute='_compute_access_rights_info')
    model_details_info = fields.Html(string='Model Details', compute='_compute_model_details_info')

    @api.depends('model_name', 'is_active')
    def _compute_access_rights_info(self):
        """Compute access rights information for the model"""
        for record in self:
            if not record.model_name or not record.is_active:
                record.access_rights_info = '<p>No access rights information available.</p>'
                continue
                
            # Get access rights for this model
            model_record = self.env['ir.model'].search([('model', '=', record.model_name)])
            if not model_record:
                record.access_rights_info = f'<p><strong>Warning:</strong> Model "{record.model_name}" not found in ir.model</p>'
                continue
                
            access_rights = self.env['ir.model.access'].search([
                ('model_id', '=', model_record.id)
            ])
            
            if not access_rights:
                record.access_rights_info = f'<p><strong>Warning:</strong> No access rights found for model "{record.model_name}"</p>'
                continue
                
            html = f'''
            <div class="o_field_html">
                <h4>Access Rights for {record.model_name}</h4>
                <table class="table table-sm">
                    <thead>
                        <tr>
                            <th>Group</th>
                            <th>Read</th>
                            <th>Write</th>
                            <th>Create</th>
                            <th>Delete</th>
                        </tr>
                    </thead>
                    <tbody>
            '''
            
            for access in access_rights:
                html += f'''
                        <tr>
                            <td>{access.group_id.name}</td>
                            <td>{'✓' if access.perm_read else '✗'}</td>
                            <td>{'✓' if access.perm_write else '✗'}</td>
                            <td>{'✓' if access.perm_create else '✗'}</td>
                            <td>{'✓' if access.perm_unlink else '✗'}</td>
                        </tr>
                '''
            
            html += '''
                    </tbody>
                </table>
            </div>
            '''
            
            record.access_rights_info = html

    @api.depends('model_name', 'master_division_id')
    def _compute_model_details_info(self):
        """Compute model details information"""
        for record in self:
            if not record.model_name:
                record.model_details_info = '<p>No model information available.</p>'
                continue
                
            # Get model information
            model_record = self.env['ir.model'].search([('model', '=', record.model_name)])
            if not model_record:
                record.model_details_info = f'<p><strong>Warning:</strong> Model "{record.model_name}" not found in ir.model</p>'
                continue
                
            # Get model fields
            fields = self.env['ir.model.fields'].search([('model_id', '=', model_record.id)])
            
            html = f'''
            <div class="o_field_html">
                <h4>Model Information</h4>
                <table class="table table-sm">
                    <tr><td><strong>Model Name:</strong></td><td>{record.model_name}</td></tr>
                    <tr><td><strong>Model Description:</strong></td><td>{model_record.name or 'N/A'}</td></tr>
                    <tr><td><strong>Model ID:</strong></td><td>{model_record.id}</td></tr>
                    <tr><td><strong>Master Division:</strong></td><td>{record.master_division_id.name_en if record.master_division_id else 'N/A'}</td></tr>
                </table>
                
                <h4>Model Fields ({len(fields)} fields)</h4>
                <table class="table table-sm">
                    <thead>
                        <tr>
                            <th>Field Name</th>
                            <th>Description</th>
                            <th>Type</th>
                            <th>Required</th>
                        </tr>
                    </thead>
                    <tbody>
            '''
            
            for field in fields:
                html += f'''
                        <tr>
                            <td>{field.name}</td>
                            <td>{field.field_description or 'N/A'}</td>
                            <td>{field.ttype}</td>
                            <td>{'✓' if field.required else '✗'}</td>
                        </tr>
                '''
            
            html += '''
                    </tbody>
                </table>
            </div>
            '''
            
            record.model_details_info = html

    def toggle_active(self):
        """Toggle the active status of the mapping"""
        for record in self:
            old_status = record.is_active
            record.is_active = not record.is_active
            status_text = "activated" if record.is_active else "deactivated"
            
            # Log the change
            _logger.info(f"Toggled active status for mapping {record.id}: {record.is_active}")
            
            # Post message to chatter
            record.message_post(
                body=f"Model mapping has been {status_text}",
                message_type='notification',
                subtype_xmlid='mail.mt_note'
            )

    @api.model
    def get_model_for_division(self, division_id):
        """Get the predefined model name for a given division"""
        mapping = self.search([
            ('master_division_id', '=', division_id),
            ('is_active', '=', True)
        ], limit=1)
        return mapping.model_name if mapping else False

    @api.model
    def get_division_for_model(self, model_name):
        """Get the division for a given model name"""
        mapping = self.search([
            ('model_name', '=', model_name),
            ('is_active', '=', True)
        ], limit=1)
        return mapping.master_division_id if mapping else False

    @api.model
    def create_default_mappings(self):
        """Create default mappings for CSI divisions"""
        default_mappings = [
            # Division 00 - Procurement and Contracting Requirements
            {'code': '00', 
            'name_en': 'Procurement and Contracting Requirements', 
            'name_ar': 'متطلبات المشتريات والتعاقد', 
            'description_ar': 'قسم CSI 00 - متطلبات المشتريات والتعاقد', 
            'model_name': 'div00'
            },
            # Division 01 - General Requirements
            {'code': '01', 'name_en': 'General Requirements', 'name_ar': 'المتطلبات العامة', 'description_ar': 'قسم CSI 01 - المتطلبات العامة', 'model_name': 'div01'},
            # Division 02 - Existing Conditions
            {'code': '02', 'name_en': 'Existing Conditions', 'name_ar': 'الظروف الموجودة', 'description_ar': 'قسم CSI 02 - الظروف الموجودة', 'model_name': 'div02'},
            # Division 03 - Concrete
            {'code': '03', 'name_en': 'Concrete', 'name_ar': 'الخرسانة', 'description_ar': 'قسم CSI 03 - الخرسانة', 'model_name': 'div03'},
            # Division 04 - Masonry
            {'code': '04', 'name_en': 'Masonry', 'name_ar': 'البناء', 'description_ar': 'قسم CSI 04 - البناء', 'model_name': 'div04'},
            # Division 05 - Metals
            {'code': '05', 'name_en': 'Metals', 'name_ar': 'المعادن', 'description_ar': 'قسم CSI 05 - المعادن', 'model_name': 'div05'},
            # Division 06 - Wood, Plastics, and Composites
            {'code': '06', 'name_en': 'Wood, Plastics, and Composites', 'name_ar': 'الخشب والبلاستيك والمواد المركبة', 'description_ar': 'قسم CSI 06 - الخشب والبلاستيك والمواد المركبة', 'model_name': 'div06'},
            # Division 07 - Thermal and Moisture Protection
            {'code': '07', 'name_en': 'Thermal and Moisture Protection', 'name_ar': 'الحماية الحرارية والحماية من الرطوبة', 'description_ar': 'قسم CSI 07 - الحماية الحرارية والحماية من الرطوبة', 'model_name': 'div07'},
            # Division 08 - Openings
            {'code': '08', 'name_en': 'Openings', 'name_ar': 'الفتحات', 'description_ar': 'قسم CSI 08 - الفتحات', 'model_name': 'div08'},
            # Division 09 - Finishes
            {'code': '09', 'name_en': 'Finishes', 'name_ar': 'النهاءات', 'description_ar': 'قسم CSI 09 - النهايةات', 'model_name': 'div09'},
            # Division 10 - Specialties
            {'code': '10', 'name_en': 'Specialties', 'name_ar': 'التخصصات', 'description_ar': 'قسم CSI 10 - التخصصات', 'model_name': 'div10'},
            # Division 11 - Equipment
            {'code': '11', 'name_en': 'Equipment', 'name_ar': 'المعدات', 'description_ar': 'قسم CSI 11 - المعدات', 'model_name': 'div11'},
            # Division 12 - Furnishings
            {'code': '12', 'name_en': 'Furnishings', 'name_ar': 'الأثاث', 'description_ar': 'قسم CSI 12 - الأثاث', 'model_name': 'div12'},
            # Division 13 - Special Construction
            {'code': '13', 'name_en': 'Special Construction', 'name_ar': 'البناء الخاص', 'description_ar': 'قسم CSI 13 - البناء الخاص', 'model_name': 'div13'},
            # Division 14 - Conveying Equipment
            {'code': '14', 'name_en': 'Conveying Equipment', 'name_ar': 'معدات النقل', 'description_ar': 'قسم CSI 14 - معدات النقل', 'model_name': 'div14'},
            # Division 21 - Fire Suppression
            {'code': '21', 'name_en': 'Fire Suppression', 'name_ar': 'إطفاء الحرائق', 'description_ar': 'قسم CSI 21 - إطفاء الحرائق', 'model_name': 'div21'},
            # Division 22 - Plumbing
            {'code': '22', 'name_en': 'Plumbing', 'name_ar': 'السباكة', 'description_ar': 'قسم CSI 22 - السباكة', 'model_name': 'div22'},
            # Division 23 - HVAC
            {'code': '23', 'name_en': 'HVAC', 'name_ar': 'التدفئة والتهوية وتكييف الهواء', 'description_ar': 'قسم CSI 23 - التدفئة والتهوية وتكييف الهواء', 'model_name': 'div23'},
            # Division 25 - Integrated Automation
            {'code': '25', 'name_en': 'Integrated Automation', 'name_ar': 'الأتمتة المتكاملة', 'description_ar': 'قسم CSI 25 - الأتمتة المتكاملة', 'model_name': 'div25'},
            # Division 26 - Electrical
            {'code': '26', 'name_en': 'Electrical', 'name_ar': 'الكهرباء', 'description_ar': 'قسم CSI 26 - الكهرباء', 'model_name': 'div26'},
            # Division 27 - Communications
            {'code': '27', 'name_en': 'Communications', 'name_ar': 'الاتصالات', 'description_ar': 'قسم CSI 27 - الاتصالات', 'model_name': 'div27'},
            # Division 28 - Electronic Safety and Security
            {'code': '28', 'name_en': 'Electronic Safety and Security', 'name_ar': 'السلامة والأمن الإلكتروني', 'description_ar': 'قسم CSI 28 - السلامة والأمن الإلكتروني', 'model_name': 'div28'},
            # Division 31 - Earthwork
            {'code': '31', 'name_en': 'Earthwork', 'name_ar': 'أعمال الحفر', 'description_ar': 'قسم CSI 31 - أعمال الحفر', 'model_name': 'div31'},
            # Division 32 - Exterior Improvements
            {'code': '32', 'name_en': 'Exterior Improvements', 'name_ar': 'تحسينات خارجية', 'description_ar': 'قسم CSI 32 - تحسينات خارجية', 'model_name': 'div32'},
            # Division 33 - Utilities
            {'code': '33', 'name_en': 'Utilities', 'name_ar': 'المرافق', 'description_ar': 'قسم CSI 33 - المرافق', 'model_name': 'div33'},
            # Division 34 - Transportation
            {'code': '34', 'name_en': 'Transportation', 'name_ar': 'النقل', 'description_ar': 'قسم CSI 34 - النقل', 'model_name': 'div34'},
            # Division 35 - Waterway and Marine Construction
            {'code': '35', 'name_en': 'Waterway and Marine Construction', 'name_ar': 'الممرات المائية والبناء البحري', 'description_ar': 'قسم CSI 35 - الممرات المائية والبناء البحري', 'model_name': 'div35'},
            # Division 40 - Process Integration
            {'code': '40', 'name_en': 'Process Integration', 'name_ar': 'تكامل العمليات', 'description_ar': 'قسم CSI 40 - تكامل العمليات', 'model_name': 'div40'},
            # Division 41 - Material Processing and Handling Equipment
            {'code': '41', 'name_en': 'Material Processing and Handling Equipment', 'name_ar': 'معدات معالجة وتداول المواد', 'description_ar': 'قسم CSI 41 - معدات معالجة وتداول المواد', 'model_name': 'div41'},
            # Division 42 - Process Heating, Cooling, and Drying Equipment
            {'code': '42', 'name_en': 'Process Heating, Cooling, and Drying Equipment', 'name_ar': 'معدات التسخين والتبريد والتجفيف للعمليات', 'description_ar': 'قسم CSI 42 - معدات التسخين والتبريد والتجفيف للعمليات', 'model_name': 'div42'},
            # Division 43 - Process Gas and Liquid Handling, Purification and Storage Equipment
            {'code': '43', 'name_en': 'Process Gas and Liquid Handling, Purification and Storage Equipment', 'name_ar': 'معدات معالجة وتنقية وتخزين الغازات والسوائل للعمليات', 'description_ar': 'قسم CSI 43 - معدات معالجة وتنقية وتخزين الغازات والسوائل للعمليات', 'model_name': 'div43'},
            # Division 44 - Pollution Control Equipment
            {'code': '44', 'name_en': 'Pollution Control Equipment', 'name_ar': 'معدات مكافحة التلوث', 'description_ar': 'قسم CSI 44 - معدات مكافحة التلوث', 'model_name': 'div44'},
            # Division 45 - Industry-Specific Manufacturing Equipment
            {'code': '45', 'name_en': 'Industry-Specific Manufacturing Equipment', 'name_ar': 'معدات التصنيع الخاصة بالصناعة', 'description_ar': 'قسم CSI 45 - معدات التصنيع الخاصة بالصناعة', 'model_name': 'div45'},
            # Division 46 - Water and Wastewater Equipment
            {'code': '46', 'name_en': 'Water and Wastewater Equipment', 'name_ar': 'معدات المياه ومياه الصرف الصحي', 'description_ar': 'قسم CSI 46 - معدات المياه ومياه الصرف الصحي', 'model_name': 'div46'},
            # Division 48 - Electrical Power Generation
            {'code': '48', 'name_en': 'Electrical Power Generation', 'name_ar': 'توليد الطاقة الكهربائية', 'description_ar': 'قسم CSI 48 - توليد الطاقة الكهربائية', 'model_name': 'div48'},
            # Division 49 - Testing, Adjusting, and Balancing
            {'code': '49', 'name_en': 'Testing, Adjusting, and Balancing', 'name_ar': 'الاختبار والضبط والموازنة', 'description_ar': 'قسم CSI 49 - الاختبار والضبط والموازنة', 'model_name': 'div49'},
            # Division 50 - Basic Material Sciences and Methods
            {'code': '50', 'name_en': 'Basic Material Sciences and Methods', 'name_ar': 'علوم المواد الأساسية والطرق', 'description_ar': 'قسم CSI 50 - علوم المواد الأساسية والطرق', 'model_name': 'div50'},
        ]

        for mapping_data in default_mappings:
            # Find or create master division
            division = self.env['master.division'].search([
                ('code', '=', mapping_data['code'])
            ], limit=1)
            
            if not division:
                division = self.env['master.division'].with_context(
                    allow_master_division_creation=True,
                    allow_master_division_code_edit=True,
                ).create({
                    'code': mapping_data['code'],
                    'display_code': mapping_data['code'],
                    'name_en': mapping_data['name_en'],
                    'name_ar': mapping_data['name_ar'],
                    'description_en': f"CSI Division {mapping_data['code']} - {mapping_data['name_en']}",
                    'description_ar': mapping_data.get('description_ar', f"قسم CSI {mapping_data['code']} - {mapping_data['name_ar']}"),
                })
                _logger.info(f"Created master division: {mapping_data['name_en']}")
            else:
                # Update Arabic name and description if needed
                update_vals = {}
                if division.name_ar == division.name_en or not division.name_ar:
                    update_vals['name_ar'] = mapping_data['name_ar']
                if not division.description_ar or division.description_ar == division.description_en:
                    update_vals['description_ar'] = mapping_data.get('description_ar', f"قسم CSI {mapping_data['code']} - {mapping_data['name_ar']}")
                if not division.display_code:
                    update_vals['display_code'] = mapping_data['code']
                
                if update_vals:
                    division.with_context(allow_master_division_code_edit=True).write(update_vals)
                    _logger.info(f"Updated Arabic name/description for division: {mapping_data['name_en']}")

            # Create mapping if it doesn't exist
            existing_mapping = self.search([
                ('master_division_id', '=', division.id),
                ('model_name', '=', mapping_data['model_name'])
            ])
            
            if not existing_mapping:
                self.create({
                    'master_division_id': division.id,
                    'model_name': mapping_data['model_name'],
                    'model_description': f"Line items for {mapping_data['name_en']}",
                })
                _logger.info(f"Created mapping: {mapping_data['name_en']} -> {mapping_data['model_name']}")

        return True
    
    @api.model
    def create_access_rights_for_predefined_models(self):
        """Create access rights for all predefined division models"""
        _logger.info("Starting to create access rights for predefined division models...")
        
        # Get all predefined model names from division model mapping
        mappings = self.search([('is_active', '=', True)])
        created_count = 0
        skipped_count = 0
        created_models = []
        skipped_models = []
        invalid_models = []
        
        for mapping in mappings:
            model_name = mapping.model_name
            model_record = self.env['ir.model'].search([('model', '=', model_name)])
            
            if model_record:
                # Check if access rights already exist
                existing_access = self.env['ir.model.access'].search([
                    ('model_id', '=', model_record.id),
                    ('group_id', '=', self.env.ref('base.group_user').id)
                ])
                
                if not existing_access:
                    # Create access rights
                    new_access = self.env['ir.model.access'].create({
                        'name': f'access_{model_name}',
                        'model_id': model_record.id,
                        'group_id': self.env.ref('base.group_user').id,
                        'perm_read': True,
                        'perm_write': True,
                        'perm_create': True,
                        'perm_unlink': True,
                    })
                    created_count += 1
                    created_models.append({
                        'division': mapping.master_division_id.display_name or mapping.master_division_id.name_en or str(mapping.master_division_id),
                        'model': model_name,
                        'model_display': model_record.name,
                        'access_name': new_access.name
                    })
                    _logger.info(f"Created access rights for predefined model: {model_name}")
                else:
                    skipped_count += 1
                    skipped_models.append({
                        'division': mapping.master_division_id.display_name or mapping.master_division_id.name_en or str(mapping.master_division_id),
                        'model': model_name,
                        'model_display': model_record.name,
                        'access_name': existing_access[0].name
                    })
                    _logger.info(f"Access rights already exist for model: {model_name}")
            else:
                invalid_models.append({
                    'division': mapping.master_division_id.display_name or mapping.master_division_id.name_en or str(mapping.master_division_id),
                    'model': model_name
                })
                _logger.warning(f"Model {model_name} not found in ir.model")
        
        _logger.info(f"Access rights creation completed: {created_count} created, {skipped_count} skipped")
        
        # Return detailed results for display
        return {
            'created_count': created_count,
            'created_models': created_models,
            'skipped_count': skipped_count,
            'skipped_models': skipped_models,
            'invalid_count': len(invalid_models),
            'invalid_models': invalid_models,
            'total_mappings': len(mappings)
        }
    
    
    @api.model
    def get_all_predefined_models(self):
        """Get all predefined model names"""
        mappings = self.search([('is_active', '=', True)])
        return [mapping.model_name for mapping in mappings]
    
    @api.model
    def validate_model_access_rights(self):
        """Validate that all predefined models have proper access rights"""
        _logger.info("Validating access rights for predefined division models...")
        
        mappings = self.search([('is_active', '=', True)])
        missing_access = []
        valid_access = []
        invalid_models = []
        
        for mapping in mappings:
            model_name = mapping.model_name
            model_record = self.env['ir.model'].search([('model', '=', model_name)])
            
            if model_record:
                existing_access = self.env['ir.model.access'].search([
                    ('model_id', '=', model_record.id),
                    ('group_id', '=', self.env.ref('base.group_user').id)
                ])
                
                if not existing_access:
                    missing_access.append({
                        'division': mapping.master_division_id.display_name or mapping.master_division_id.name_en or str(mapping.master_division_id),
                        'model': model_name,
                        'model_display': model_record.name
                    })
                else:
                    valid_access.append({
                        'division': mapping.master_division_id.display_name or mapping.master_division_id.name_en or str(mapping.master_division_id),
                        'model': model_name,
                        'model_display': model_record.name,
                        'access_name': existing_access[0].name
                    })
            else:
                invalid_models.append({
                    'division': mapping.master_division_id.display_name or mapping.master_division_id.name_en or str(mapping.master_division_id),
                    'model': model_name
                })
        
        result = {
            'missing_count': len(missing_access),
            'missing_access': missing_access,
            'valid_count': len(valid_access),
            'valid_access': valid_access,
            'invalid_count': len(invalid_models),
            'invalid_models': invalid_models,
            'total_mappings': len(mappings)
        }
        
        if missing_access or invalid_models:
            _logger.warning(f"Validation failed: {len(missing_access)} missing access rights, {len(invalid_models)} invalid models")
            return result
        else:
            _logger.info("All predefined models have proper access rights")
            return result
    
    @api.model
    def cleanup_orphaned_access_rights(self):
        """Remove access rights for models that are no longer active"""
        _logger.info("Cleaning up orphaned access rights...")
        
        # Get all active model names
        active_models = set(self.get_all_predefined_models())
        
        # Find access rights for division models that are no longer active
        division_access_rights = self.env['ir.model.access'].search([
            ('name', 'like', 'access_div%'),
            ('group_id', '=', self.env.ref('base.group_user').id)
        ])
        
        removed_count = 0
        removed_models = []
        skipped_models = []
        
        for access_right in division_access_rights:
            model_name = access_right.model_id.model
            if model_name not in active_models:
                # Store info before deletion
                removed_models.append({
                    'name': access_right.name,
                    'model': model_name,
                    'model_display': access_right.model_id.name
                })
                access_right.unlink()
                removed_count += 1
                _logger.info(f"Removed orphaned access rights for model: {model_name}")
            else:
                skipped_models.append({
                    'name': access_right.name,
                    'model': model_name,
                    'model_display': access_right.model_id.name
                })
        
        _logger.info(f"Cleanup completed: {removed_count} orphaned access rights removed")
        
        # Return detailed results for display
        return {
            'removed_count': removed_count,
            'removed_models': removed_models,
            'skipped_count': len(skipped_models),
            'skipped_models': skipped_models,
            'active_models_count': len(active_models)
        }
    
    # Instance methods for individual model operations
    def button_create_this_model_access_rights(self):
        """Create access rights for this specific model only"""
        if not self.model_name:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': 'No model name specified',
                    'type': 'danger',
                }
            }
        
        model_record = self.env['ir.model'].search([('model', '=', self.model_name)])
        if not model_record:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Model Not Found',
                    'message': f'Model "{self.model_name}" not found in ir.model',
                    'type': 'warning',
                }
            }
        
        # Check if access rights already exist
        existing_access = self.env['ir.model.access'].search([
            ('model_id', '=', model_record.id),
            ('group_id', '=', self.env.ref('base.group_user').id)
        ])
        
        if existing_access:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Already Exists',
                    'message': f'Access rights already exist for model "{self.model_name}"',
                    'type': 'info',
                }
            }
        
        # Create access rights for this model
        self.env['ir.model.access'].create({
            'name': f'access_{self.model_name}',
            'model_id': model_record.id,
            'group_id': self.env.ref('base.group_user').id,
            'perm_read': True,
            'perm_write': True,
            'perm_create': True,
            'perm_unlink': True,
        })
        
        # Post message to chatter
        self.message_post(
            body=f'Access rights created for model "{self.model_name}"',
            message_type='notification',
            subtype_xmlid='mail.mt_note'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Success',
                'message': f'Access rights created for model "{self.model_name}"',
                'type': 'success',
            }
        }
    
    def button_validate_this_model_access_rights(self):
        """Validate access rights for this specific model only"""
        if not self.model_name:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Error',
                    'message': 'No model name specified',
                    'type': 'danger',
                }
            }
        
        model_record = self.env['ir.model'].search([('model', '=', self.model_name)])
        if not model_record:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Model Not Found',
                    'message': f'Model "{self.model_name}" not found in ir.model',
                    'type': 'warning',
                }
            }
        
        existing_access = self.env['ir.model.access'].search([
            ('model_id', '=', model_record.id),
            ('group_id', '=', self.env.ref('base.group_user').id)
        ])
        
        if existing_access:
            # Post success message to chatter
            self.message_post(
                body=f'Access rights validation passed for model "{self.model_name}"',
                message_type='notification',
                subtype_xmlid='mail.mt_note'
            )
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Validation Passed',
                    'message': f'Access rights exist and are valid for model "{self.model_name}"',
                    'type': 'success',
                }
            }
        else:
            # Post warning message to chatter
            self.message_post(
                body=f'Access rights validation failed for model "{self.model_name}" - missing access rights',
                message_type='notification',
                subtype_xmlid='mail.mt_note'
            )
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Validation Failed',
                    'message': f'Missing access rights for model "{self.model_name}"',
                    'type': 'warning',
                }
            }
    
    def action_open_system_management_dashboard(self):
        """Open the system management dashboard for bulk operations"""
        return self.env.ref('nexa_tenders.action_system_management_dashboard').read()[0]
    
    # Legacy wrapper methods for backward compatibility (kept for XML data loading)
    def button_create_access_rights_for_predefined_models(self):
        """Legacy wrapper - redirects to system management"""
        return self.action_open_system_management_dashboard()
    
    def button_validate_model_access_rights(self):
        """Legacy wrapper - redirects to system management"""
        return self.action_open_system_management_dashboard()
    
    def button_cleanup_orphaned_access_rights(self):
        """Legacy wrapper - redirects to system management"""
        return self.action_open_system_management_dashboard()
    
    def button_get_all_predefined_models(self):
        """Legacy wrapper - redirects to system management"""
        return self.action_open_system_management_dashboard()
    
    def action_view_access_rights(self):
        """Action to view related access rights"""
        return {
            'name': 'Access Rights',
            'type': 'ir.actions.act_window',
            'res_model': 'ir.model.access',
            'view_mode': 'kanban,list,form',
            'domain': [('model_id.model', '=', self.model_name)],
            'context': {'default_model_id': self.env['ir.model'].search([('model', '=', self.model_name)]).id}
        }
    
    def action_view_model_details(self):
        """Action to view model details"""
        model_record = self.env['ir.model'].search([('model', '=', self.model_name)])
        if model_record:
            return {
                'name': 'Model Details',
                'type': 'ir.actions.act_window',
                'res_model': 'ir.model',
                'view_mode': 'form',
                'res_id': model_record.id,
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Model Not Found',
                    'message': f'Model "{self.model_name}" not found in ir.model',
                    'type': 'warning',
                }
            }