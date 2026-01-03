from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    reminder_period = fields.Integer(
        string='Default Reminder Period (days)',
        default=7,
        help='Default number of days before expiry to send a reminder if not set on the document type.',
    )

    global_reminder_user_ids = fields.Many2many(
        'res.users',
        string='Global Reminder Users',
        help='Users who will receive reminders for expiring documents.',
    )