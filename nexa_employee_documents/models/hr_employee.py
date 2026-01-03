from odoo import models, fields, _
from odoo.osv import expression

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    document_line_ids = fields.One2many('employee.document.line', 'employee_id')

    def action_open_documents(self):
        """
        Override documents_hr action_open_documents to match Contacts view style.
        Opens documents in kanban view, same as Contacts module.
        """
        self.ensure_one()
        if not self.work_contact_id:
            # Prevent opening documents if the employee's address is not set or no user is linked.
            from odoo.exceptions import ValidationError
            raise ValidationError(_('You must set a work contact address on the Employee in order to use Document\'s features.'))
        
        # Load the base action first to preserve all configuration
        action = self.env['ir.actions.act_window']._for_xml_id('documents.document_action')
        
        # Match Contacts module view style - explicit kanban view
        # Override views to ensure kanban is the primary and only view
        action['views'] = [(False, 'kanban')]
        action['view_mode'] = 'kanban'
        
        # Set the domain to filter documents for this employee only (same as Contacts module)
        action['domain'] = [('partner_id', '=', self.work_contact_id.id)]
        
        # Set context for document creation (same as Contacts module)
        action['context'] = {
            'default_partner_id': self.work_contact_id.id,
            'searchpanel_default_folder_id': False,
            'default_res_id': self.id,
            'default_res_model': 'hr.employee',
        }
        
        return action