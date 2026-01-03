# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import AccessError, UserError
from odoo.tools import format_date


class AccountMove(models.Model):
    _inherit = 'account.move'

    can_reset_invoice_to_draft = fields.Boolean(
        string="Can Reset Invoice to Draft",
        compute="_compute_can_reset_invoice_to_draft",
        help="True if user can reset invoices/bills to draft"
    )
    
    can_reset_journal_to_draft = fields.Boolean(
        string="Can Reset Journal to Draft", 
        compute="_compute_can_reset_journal_to_draft",
        help="True if user can reset journal entries to draft"
    )

    @api.depends()
    def _compute_can_reset_invoice_to_draft(self):
        """Compute if user can reset invoices/bills to draft"""
        for record in self:
            record.can_reset_invoice_to_draft = self.env.user.has_group('nexa_access_rights.group_nexa_invoice_reset_draft')

    @api.depends()
    def _compute_can_reset_journal_to_draft(self):
        """Compute if user can reset journal entries to draft"""
        for record in self:
            record.can_reset_journal_to_draft = self.env.user.has_group('nexa_access_rights.group_nexa_journal_entry_reset_draft')

    def _get_confirmer_users(self, group_xml_id):
        """Get users who have the specified confirmation group"""
        group = self.env.ref(group_xml_id, raise_if_not_found=False)
        if group:
            return group.users.filtered(lambda u: u.active)
        return self.env['res.users']

    def _create_confirmation_activity(self, confirmer_users, activity_type, record_name):
        """Create activity for confirmation request - avoid duplicates"""
        if not confirmer_users:
            return
            
        activity_type_id = self.env['mail.activity.type'].search([
            ('name', '=', activity_type)
        ], limit=1)
        
        if not activity_type_id:
            # Create activity type if it doesn't exist
            activity_type_id = self.env['mail.activity.type'].create({
                'name': activity_type,
                'category': 'default',
            })
        
        for user in confirmer_users:
            # Check if activity already exists for this user and record
            existing_activity = self.env['mail.activity'].search([
                ('activity_type_id', '=', activity_type_id.id),
                ('res_model_id', '=', self.env['ir.model']._get_id('account.move')),
                ('res_id', '=', self.id),
                ('user_id', '=', user.id),
                ('state', 'in', ['planned', 'today'])  # Only active activities
            ], limit=1)
            
            if not existing_activity:
                # Only create if no existing activity
                record_identifier = self.name or f"ID: {self.id}"
                self.env['mail.activity'].create({
                    'activity_type_id': activity_type_id.id,
                    'res_model_id': self.env['ir.model']._get_id('account.move'),
                    'res_id': self.id,
                    'user_id': user.id,
                    'summary': f'Confirmation Required: {record_name}',
                    'note': f'Please confirm the {record_name.lower()} "{record_identifier}" (Amount: {self.currency_id.symbol}{self.amount_total:,.2f})',
                    'date_deadline': fields.Date.today(),
                })

    def _get_confirmer_names(self, group_xml_id):
        """Get formatted names of users with confirmation rights"""
        confirmer_users = self._get_confirmer_users(group_xml_id)
        if len(confirmer_users) == 1:
            return confirmer_users.name
        elif len(confirmer_users) == 2:
            return f"{confirmer_users[0].name} & {confirmer_users[1].name}"
        elif len(confirmer_users) > 2:
            names = [user.name for user in confirmer_users]
            return f"{', '.join(names[:-1])} & {names[-1]}"
        return ""

    def action_post(self):
        # Check permissions based on move type and create activities
        for move in self:
            if move.move_type in ['out_invoice', 'out_refund']:
                # Invoice confirmation
                if not self.env.user.has_group('nexa_access_rights.group_nexa_invoice_confirmer'):
                    confirmer_names = self._get_confirmer_names('nexa_access_rights.group_nexa_invoice_confirmer')
                    if confirmer_names:
                        # Create activity for invoice confirmation
                        self._create_confirmation_activity(
                            self._get_confirmer_users('nexa_access_rights.group_nexa_invoice_confirmer'),
                            'Invoice Confirmation',
                            'Invoice'
                        )
                        return self.env['nexa.confirmation.wizard'].create_warning_wizard(
                            self.id, 'account.move', 'invoice', confirmer_names
                        )
                    else:
                        raise AccessError(_("You don't have permission to confirm invoices. Please contact your administrator."))
                        
            elif move.move_type in ['in_invoice', 'in_refund']:
                # Bill confirmation
                if not self.env.user.has_group('nexa_access_rights.group_nexa_bill_confirmer'):
                    confirmer_names = self._get_confirmer_names('nexa_access_rights.group_nexa_bill_confirmer')
                    if confirmer_names:
                        # Create activity for bill confirmation
                        self._create_confirmation_activity(
                            self._get_confirmer_users('nexa_access_rights.group_nexa_bill_confirmer'),
                            'Bill Confirmation',
                            'Bill'
                        )
                        return self.env['nexa.confirmation.wizard'].create_warning_wizard(
                            self.id, 'account.move', 'bill', confirmer_names
                        )
                    else:
                        raise AccessError(_("You don't have permission to confirm bills. Please contact your administrator."))
                        
            elif move.move_type == 'entry':
                # Journal entry confirmation
                if not self.env.user.has_group('nexa_access_rights.group_nexa_journal_entry_confirmer'):
                    confirmer_names = self._get_confirmer_names('nexa_access_rights.group_nexa_journal_entry_confirmer')
                    if confirmer_names:
                        # Create activity for journal entry confirmation
                        self._create_confirmation_activity(
                            self._get_confirmer_users('nexa_access_rights.group_nexa_journal_entry_confirmer'),
                            'Journal Entry Confirmation',
                            'Journal Entry'
                        )
                        return self.env['nexa.confirmation.wizard'].create_warning_wizard(
                            self.id, 'account.move', 'journal', confirmer_names
                        )
                    else:
                        raise AccessError(_("You don't have permission to confirm journal entries. Please contact your administrator."))
        
        return super(AccountMove, self).action_post()

    def button_draft(self):
        """Override button_draft to check reset to draft permissions"""
        for move in self:
            if move.move_type in ['out_invoice', 'out_refund']:
                # Invoice reset to draft
                if not self.env.user.has_group('nexa_access_rights.group_nexa_invoice_reset_draft'):
                    raise AccessError(_("You don't have permission to reset invoices to draft. Please contact your administrator."))
            elif move.move_type in ['in_invoice', 'in_refund']:
                # Bill reset to draft - using invoice reset group for bills
                if not self.env.user.has_group('nexa_access_rights.group_nexa_invoice_reset_draft'):
                    raise AccessError(_("You don't have permission to reset bills to draft. Please contact your administrator."))
            elif move.move_type == 'entry':
                # Journal entry reset to draft
                if not self.env.user.has_group('nexa_access_rights.group_nexa_journal_entry_reset_draft'):
                    raise AccessError(_("You don't have permission to reset journal entries to draft. Please contact your administrator."))
        
        return super(AccountMove, self).button_draft()


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    can_reset_payment_to_draft = fields.Boolean(
        string="Can Reset Payment to Draft",
        compute="_compute_can_reset_payment_to_draft",
        help="True if user can reset payments to draft"
    )

    @api.depends()
    def _compute_can_reset_payment_to_draft(self):
        """Compute if user can reset payments to draft"""
        for record in self:
            record.can_reset_payment_to_draft = self.env.user.has_group('nexa_access_rights.group_nexa_payment_reset_draft')

    def _get_confirmer_users(self, group_xml_id):
        """Get users who have the specified confirmation group"""
        group = self.env.ref(group_xml_id, raise_if_not_found=False)
        if group:
            return group.users.filtered(lambda u: u.active)
        return self.env['res.users']

    def _create_confirmation_activity(self, confirmer_users, activity_type, record_name):
        """Create activity for confirmation request - avoid duplicates"""
        if not confirmer_users:
            return
            
        activity_type_id = self.env['mail.activity.type'].search([
            ('name', '=', activity_type)
        ], limit=1)
        
        if not activity_type_id:
            # Create activity type if it doesn't exist
            activity_type_id = self.env['mail.activity.type'].create({
                'name': activity_type,
                'category': 'default',
            })
        
        for user in confirmer_users:
            # Check if activity already exists for this user and record
            existing_activity = self.env['mail.activity'].search([
                ('activity_type_id', '=', activity_type_id.id),
                ('res_model_id', '=', self.env['ir.model']._get_id('account.payment')),
                ('res_id', '=', self.id),
                ('user_id', '=', user.id),
                ('state', 'in', ['planned', 'today'])  # Only active activities
            ], limit=1)
            
            if not existing_activity:
                # Only create if no existing activity
                record_identifier = self.name or f"ID: {self.id}"
                self.env['mail.activity'].create({
                    'activity_type_id': activity_type_id.id,
                    'res_model_id': self.env['ir.model']._get_id('account.payment'),
                    'res_id': self.id,
                    'user_id': user.id,
                    'summary': f'Confirmation Required: {record_name}',
                    'note': f'Please confirm the {record_name.lower()} "{record_identifier}" (Amount: {self.currency_id.symbol}{self.amount:,.2f})',
                    'date_deadline': fields.Date.today(),
                })

    def _get_confirmer_names(self, group_xml_id):
        """Get formatted names of users with confirmation rights"""
        confirmer_users = self._get_confirmer_users(group_xml_id)
        if len(confirmer_users) == 1:
            return confirmer_users.name
        elif len(confirmer_users) == 2:
            return f"{confirmer_users[0].name} & {confirmer_users[1].name}"
        elif len(confirmer_users) > 2:
            names = [user.name for user in confirmer_users]
            return f"{', '.join(names[:-1])} & {names[-1]}"
        return ""

    def action_post(self):
        # Check permission for payment confirmation
        if not self.env.user.has_group('nexa_access_rights.group_nexa_payment_confirmer'):
            confirmer_names = self._get_confirmer_names('nexa_access_rights.group_nexa_payment_confirmer')
            if confirmer_names:
                # Create activity for payment confirmation
                self._create_confirmation_activity(
                    self._get_confirmer_users('nexa_access_rights.group_nexa_payment_confirmer'),
                    'Payment Confirmation',
                    'Payment'
                )
                return self.env['nexa.confirmation.wizard'].create_warning_wizard(
                    self.id, 'account.payment', 'payment', confirmer_names
                )
            else:
                raise AccessError(_("You don't have permission to confirm payments. Please contact your administrator."))
        return super(AccountPayment, self).action_post()

    def button_draft(self):
        """Override button_draft to check reset to draft permissions"""
        if not self.env.user.has_group('nexa_access_rights.group_nexa_payment_reset_draft'):
            raise AccessError(_("You don't have permission to reset payments to draft. Please contact your administrator."))
        
        return super(AccountPayment, self).button_draft()


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'

    def action_create_payments(self):
        """Override to ensure confirmation logic is applied when payments are created through register wizard"""
        if self.is_register_payment_on_draft:
            self.payment_difference_handling = 'open'
        
        # Check permission before creating payments
        if not self.env.user.has_group('nexa_access_rights.group_nexa_payment_confirmer'):
            confirmer_names = self._get_confirmer_names('nexa_access_rights.group_nexa_payment_confirmer')
            if confirmer_names:
                # Create activities on the source invoices/bills
                self._create_payment_confirmation_activities()
                
                # Block payment creation and show warning
                return self.env['nexa.confirmation.wizard'].create_warning_wizard(
                    0, 'account.payment', 'payment', confirmer_names
                )
            else:
                raise AccessError(_("You don't have permission to confirm payments. Please contact your administrator."))
        
        return super(AccountPaymentRegister, self).action_create_payments()

    def _create_payment_confirmation_activities(self):
        """Create payment confirmation activities on the source invoices/bills"""
        confirmer_users = self._get_confirmer_users('nexa_access_rights.group_nexa_payment_confirmer')
        if not confirmer_users:
            return
            
        activity_type_id = self.env['mail.activity.type'].search([
            ('name', '=', 'Payment Confirmation')
        ], limit=1)
        
        if not activity_type_id:
            # Create activity type if it doesn't exist
            activity_type_id = self.env['mail.activity.type'].create({
                'name': 'Payment Confirmation',
                'category': 'default',
            })
        
        # Get the source invoices/bills from the context
        active_ids = self.env.context.get('active_ids', [])
        if not active_ids:
            return
            
        # Get the actual source moves that this payment register is working with
        # This ensures we only create activities on the records that are actually being paid
        source_moves = self.env['account.move']
        
        # Try to get source moves from the payment register's line_ids first
        if hasattr(self, 'line_ids') and self.line_ids:
            source_moves = self.line_ids.mapped('move_id')
        else:
            # Fallback: if we can't get from line_ids, use the first active_id
            # This assumes the payment is for the first selected record
            if active_ids:
                source_moves = self.env['account.move'].browse(active_ids[0])
        
        if not source_moves:
            return
        
        for move in source_moves:
            for user in confirmer_users:
                # Check if activity already exists for this user and record
                existing_activity = self.env['mail.activity'].search([
                    ('activity_type_id', '=', activity_type_id.id),
                    ('res_model_id', '=', self.env['ir.model']._get_id('account.move')),
                    ('res_id', '=', move.id),
                    ('user_id', '=', user.id),
                    ('state', 'in', ['planned', 'today'])  # Only active activities
                ], limit=1)
                
                if not existing_activity:
                    # Only create if no existing activity
                    record_identifier = move.name or f"ID: {move.id}"
                    amount = self.amount if hasattr(self, 'amount') else move.amount_residual
                    currency_symbol = move.currency_id.symbol
                    
                    self.env['mail.activity'].create({
                        'activity_type_id': activity_type_id.id,
                        'res_model_id': self.env['ir.model']._get_id('account.move'),
                        'res_id': move.id,
                        'user_id': user.id,
                        'summary': f'Payment Confirmation Required: {move.move_type.title()}',
                        'note': f'Payment confirmation required for {move.move_type.lower()} "{record_identifier}" (Amount: {currency_symbol}{amount:,.2f})',
                        'date_deadline': fields.Date.today(),
                    })

    def _get_confirmer_users(self, group_xml_id):
        """Get users who have the specified confirmation group"""
        group = self.env.ref(group_xml_id, raise_if_not_found=False)
        if group:
            return group.users.filtered(lambda u: u.active)
        return self.env['res.users']

    def _get_confirmer_names(self, group_xml_id):
        """Get formatted names of users with confirmation rights"""
        confirmer_users = self._get_confirmer_users(group_xml_id)
        if len(confirmer_users) == 1:
            return confirmer_users.name
        elif len(confirmer_users) == 2:
            return f"{confirmer_users[0].name} & {confirmer_users[1].name}"
        elif len(confirmer_users) > 2:
            names = [user.name for user in confirmer_users]
            return f"{', '.join(names[:-1])} & {names[-1]}"
        return ""