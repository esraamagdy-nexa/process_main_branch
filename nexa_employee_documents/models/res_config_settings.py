# -*- coding: utf-8 -*-
from odoo import models, fields, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    reminder_period = fields.Integer(
        string='Default Reminder Period (days)',
        related='company_id.reminder_period',
        readonly=False,
        help='Default number of days before expiry to send a reminder if not set on the document type.',
    )

    global_reminder_user_ids = fields.Many2many(
        'res.users',
        related='company_id.global_reminder_user_ids',
        readonly=False,
        string='Global Reminder Users',
        help='Users who will receive reminders for expiring documents.',
    )