from odoo import models, fields, api, _


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    asset_ids = fields.One2many('account.asset', 'employee_id', string='Assigned Assets')
    asset_count = fields.Integer(string='Asset Count', compute='_compute_asset_count', store=True)

    @api.depends('asset_ids')
    def _compute_asset_count(self):
        for employee in self:
            employee.asset_count = len(employee.asset_ids)

    def action_view_assets(self):
        self.ensure_one()
        return {
            'name': _('Assets Assigned to %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'account.asset',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.id), ('state', '!=', 'model')],
            'context': {
                'default_employee_id': self.id,
                'default_assigned_to_type': 'employee',
                'search_default_assigned_to_employee': 1,
            },
            'help': '''
                <p class="o_view_nocontent_smiling_face">
                    No assets assigned to this employee!
                </p>
                <p>
                    Assets assigned to this employee will appear here.
                </p>
            ''',
        } 