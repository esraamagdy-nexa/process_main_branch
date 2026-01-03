# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ConfirmationWizard(models.TransientModel):
    _name = 'nexa.confirmation.wizard'
    _description = 'Confirmation Wizard'

    message = fields.Text(string='Message', readonly=True)
    record_id = fields.Integer(string='Record ID')
    record_model = fields.Char(string='Record Model')
    action_type = fields.Selection([
        ('invoice', 'Invoice Confirmation'),
        ('bill', 'Bill Confirmation'),
        ('payment', 'Payment Confirmation'),
        ('journal', 'Journal Entry Confirmation'),
        ('scrap', 'Scrap Validation'),
    ], string='Action Type')

    @api.model
    def create_warning_wizard(self, record_id, record_model, action_type, confirmer_names):
        """Create warning wizard with appropriate message"""
        action_type_labels = {
            'invoice': 'Invoice',
            'bill': 'Bill',
            'payment': 'Payment',
            'journal': 'Journal Entry',
            'scrap': 'Scrap Operation',
        }
        
        record_label = action_type_labels.get(action_type, 'Record')
        
        if action_type == 'scrap':
            message = _(
                "You do not have permission to validate scrap operations.\n"
                "Please contact %s to approve the scrap operation." % confirmer_names
            )
        else:
            message = _(
                "You don't have permission to confirm %s.\n"
                "Please contact %s to confirm the transaction." % (record_label.lower(), confirmer_names)
            )
        
        wizard = self.create({
            'message': message,
            'record_id': record_id,
            'record_model': record_model,
            'action_type': action_type,
        })
        
        return {
            'name': _('Confirmation Required'),
            'type': 'ir.actions.act_window',
            'res_model': 'nexa.confirmation.wizard',
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_message': message},
        }

    @api.model
    def create_scrap_warning(self, record_id, confirmer_names):
        """Create scrap warning wizard - compatibility method"""
        return self.create_warning_wizard(
            record_id=record_id,
            record_model='stock.scrap',
            action_type='scrap',
            confirmer_names=confirmer_names
        )

    @api.model
    def create_tender_stage_warning(self, record_id, stage_name, confirmer_names):
        """Create tender stage warning wizard"""
        message = _(
            "You do not have permission to approve tender %s stage.\n"
            "Please contact %s to approve this tender." % (stage_name.lower(), confirmer_names)
        )
        
        wizard = self.create({
            'message': message,
            'record_id': record_id,
            'record_model': 'tender',
            'action_type': 'scrap',  # Reuse existing type for compatibility
        })
        
        return {
            'name': _('Approval Required'),
            'type': 'ir.actions.act_window',
            'res_model': 'nexa.confirmation.wizard',
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_message': message},
        }

    def action_ok(self):
        """Close the wizard"""
        return {'type': 'ir.actions.act_window_close'}
