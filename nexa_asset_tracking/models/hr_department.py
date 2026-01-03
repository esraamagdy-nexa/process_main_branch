from odoo import models, fields, api, _


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    asset_ids = fields.One2many('account.asset', 'department_id', string='Assigned Assets')
    asset_count = fields.Integer(string='Asset Count', compute='_compute_asset_count', store=True)

    @api.depends('asset_ids')
    def _compute_asset_count(self):
        for department in self:
            department.asset_count = len(department.asset_ids)

    def action_view_assets(self):
        self.ensure_one()
        return {
            'name': _('Assets Assigned to %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'account.asset',
            'view_mode': 'list,form',
            'domain': [('department_id', '=', self.id), ('state', '!=', 'model')],
            'context': {
                'default_department_id': self.id,
                'default_assigned_to_type': 'department',
                'search_default_assigned_to_department': 1,
            },
            'help': '''
                <p class="o_view_nocontent_smiling_face">
                    No assets assigned to this department!
                </p>
                <p>
                    Assets assigned to this department will appear here.
                </p>
            ''',
        } 