from odoo import models, fields, api, _
from odoo.exceptions import UserError


class TenderSetToDraftWizard(models.TransientModel):
    _name = 'tender.set.to.draft.wizard'
    _description = 'Set Tender to Draft Wizard'

    tender_id = fields.Many2one('tender', string='Tender', required=True)
    reason = fields.Text(string='Reason', required=True, help='Please provide a reason for setting this tender back to draft.')

    def action_set_to_draft(self):
        """Set tender to draft with reason"""
        self.ensure_one()
        tender = self.tender_id
        
        # Prevent setting to draft if project or quotation exists
        if tender.project_id or tender.sale_order_id:
            raise UserError(_('Cannot set tender to draft when project or quotation has been created. Please delete them first.'))
        
        # Get the previous state for the message
        previous_state = tender.state
        
        # Set to draft
        tender.write({'state': 'draft'})
        
        # Post message to chatter with reason and state change
        tender.message_post(
            body=_('Tender set to Draft from %s.\n\nReason: %s') % (
                dict(tender._fields['state'].selection)[previous_state],
                self.reason
            ),
            message_type='notification',
            subtype_xmlid='mail.mt_note'
        )
        
        return {'type': 'ir.actions.act_window_close'}

