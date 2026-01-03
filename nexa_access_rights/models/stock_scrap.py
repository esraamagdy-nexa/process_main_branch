# -*- coding: utf-8 -*-

from odoo import models, api, fields, _
from odoo.exceptions import UserError


class StockScrap(models.Model):
    _name = 'stock.scrap'
    _inherit = ['stock.scrap', 'mail.activity.mixin']


    def action_validate(self):
        """Override to check approval before validation and create approval activity if needed"""
        for scrap in self:
            # If user is not in scrap approver group, create approval activity and prevent validation
            if not self.env.user.has_group('nexa_access_rights.group_nexa_scrap_approver'):
                # Get approver names for better error message
                approver_names = scrap._get_approver_names('nexa_access_rights.group_nexa_scrap_approver') or _('your administrator')

                # Create approval activity for scrap approvers
                scrap._create_scrap_approval_activity()

                # Open confirmation wizard (modal) like nexa_access_rights pattern
                return self.env['nexa.confirmation.wizard'].create_scrap_warning(
                    record_id=scrap.id,
                    confirmer_names=approver_names,
                )
        
        # Call parent validation first
        result = super(StockScrap, self).action_validate()
        
        # If a wizard action is returned (e.g., insufficient qty wizard), do NOT complete activities yet
        if isinstance(result, dict):
            return result
        
        # Otherwise, the operation completed; complete any pending approval activities now
        self._complete_scrap_approval_activities()
        return result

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

    def _create_scrap_approval_activity(self):
        """Create activity for scrap approval for all approver users - avoid duplicates"""
        self.ensure_one()
        approver_users = self._get_approver_users('nexa_access_rights.group_nexa_scrap_approver')
        if not approver_users:
            return
            
        # Use standard "To Do" activity type
        activity_type = self.env.ref('mail.mail_activity_data_todo')
        
        # Create activities for ALL approver users using activity_schedule (mail module pattern)
        for user in approver_users:
            # Check if activity already exists for this user and record
            existing_activity = self.env['mail.activity'].search([
                ('activity_type_id', '=', activity_type.id),
                ('res_model', '=', 'stock.scrap'),
                ('res_id', '=', self.id),
                ('user_id', '=', user.id),
                ('summary', 'ilike', 'Approve Scrap Operation'),
                ('active', '=', True),
                ('date_deadline', '>=', fields.Date.today()),
            ], limit=1)
            
            if not existing_activity:
                # Use activity_schedule method (from mail.activity.mixin) - following mail module pattern
                self.activity_schedule(
                    activity_type_id=activity_type.id,
                    user_id=user.id,
                    summary=f'Approve Scrap Operation: {self.product_id.name}',
                    note=self._get_scrap_approval_note(),
                    date_deadline=fields.Date.today(),
                    automated=False  # Manual activity, not automated
                )
        
        # Add message to chatter for all approver users
        if approver_users:
            approver_names = self._get_approver_names('nexa_access_rights.group_nexa_scrap_approver')
            self.message_post(
                body=f'Scrap operation approval requested. Please contact {approver_names} to approve this operation.',
                message_type='notification',
                subtype_xmlid='mail.mt_note',
                partner_ids=approver_users.partner_id.ids
            )


    def _get_scrap_approval_note(self):
        """Generate note for scrap approval activity"""
        return f"Please approve scrap of {self.scrap_qty} {self.product_uom_id.name} {self.product_id.name} requested by {self.env.user.name}"

    def _complete_scrap_approval_activities(self):
        """Mark ALL scrap approval activities as done when any user validates (handles multi-record)."""
        activity_type = self.env.ref('mail.mail_activity_data_todo')
        if not activity_type:
            return
        for scrap in self:
            activities = self.env['mail.activity'].search([
                ('res_model', '=', 'stock.scrap'),
                ('res_id', '=', scrap.id),
                ('activity_type_id', '=', activity_type.id),
                ('summary', 'ilike', 'Approve Scrap Operation'),
                ('active', '=', True),
            ])
            if activities:
                activities.action_done()
                scrap.message_post(
                    body=f'Scrap operation (ID: {scrap.name or scrap.id}) approved by {self.env.user.name}. All approval activities have been completed.',
                    message_type='notification',
                    subtype_xmlid='mail.mt_note'
                )
