from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ProjectProject(models.Model):
    _inherit = 'project.project'

    tender_id = fields.Many2one('tender', string='Related Tender', readonly=True, copy=False)

    def action_view_tender(self):
        """Open the related tender"""
        self.ensure_one()
        if not self.tender_id:
            raise UserError(_('No tender is linked to this project.'))
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Tender',
            'res_model': 'tender',
            'res_id': self.tender_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

