# -*- coding: utf-8 -*-

from odoo import models, fields, api


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    # Employee barcode integer for display
    employee_barcode_int = fields.Integer(
        string='Employee Badge ID',
        related='employee_id.barcode_int',
        store=True,
        help='Employee badge ID as integer for sorting and display'
    )

