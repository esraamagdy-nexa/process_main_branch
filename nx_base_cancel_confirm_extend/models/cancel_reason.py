# -*- coding: utf-8 -*-

from odoo import models, fields, api


class CancelReason(models.Model):
    _name = "cancel.reason"
    _description = "Cancel Reason"

    name = fields.Char(required=True)