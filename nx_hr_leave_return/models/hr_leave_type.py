from odoo import models, fields


class HrLeaveType(models.Model):
    _inherit = 'hr.leave.type'

    require_return = fields.Boolean(string='Require Return', default=False,
                                             help='If checked, a return record will be automatically created when leave is approved')
