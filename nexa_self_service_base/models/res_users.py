# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResUsers(models.Model):
    _inherit = 'res.users'

    portal_employee_id = fields.Many2one(comodel_name='hr.employee', string="Portal Employee")



