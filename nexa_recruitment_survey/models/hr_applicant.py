import logging
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class HrApplicant(models.Model):
    _inherit = 'hr.applicant'

    stage_survey_id = fields.Many2one(
        'survey.survey',
        string='Stage Survey',
        related='stage_id.recruitment_survey_id',
        store=False,
        readonly=True,
        help='Survey linked to the current stage'
    )
    
    completed_surveys_count = fields.Integer(
        string='Completed Surveys',
        compute='_compute_completed_surveys_count',
        store=False,
        help='Number of completed surveys for this applicant'
    )
    
    def _compute_completed_surveys_count(self):
        for applicant in self:
            if applicant.id:
                # Count completed surveys for this applicant
                applicant.completed_surveys_count = self.env['survey.user_input'].search_count([
                    ('applicant_id', '=', applicant.id),
                    ('state', '=', 'done')
                ])
            else:
                applicant.completed_surveys_count = 0

    def action_view_stage_survey(self):
        """Smart button action to view completed surveys and interview results for this applicant"""
        self.ensure_one()
        # Refresh the count before showing the view
        self._compute_completed_surveys_count()
        return {
            'name': _('Interview Results - %s') % (self.partner_name or self.name),
            'type': 'ir.actions.act_window',
            'res_model': 'survey.user_input',
            'view_mode': 'list,form',
            'domain': [('applicant_id', '=', self.id)],
            'context': {
                'default_applicant_id': self.id,
                'search_default_applicant_id': self.id,
                'search_default_completed': 1,
            },
            'target': 'current',
        }
    
    # def action_view_all_surveys(self):
    #     """Action to view all survey results for debugging"""
    #     self.ensure_one()
    #     return {
    #         'name': _('All Survey Results'),
    #         'type': 'ir.actions.act_window',
    #         'res_model': 'survey.user_input',
    #         'view_mode': 'list,form',
    #         'domain': [],
    #         'context': {
    #             'default_applicant_id': self.id,
    #         },
    #         'target': 'new',
    #     }

    def action_start_stage_survey(self):
        """Action to start the survey linked to the current stage with applicant info"""
        self.ensure_one()
        if not self.stage_id or not self.stage_id.recruitment_survey_id:
            raise UserError(_('No survey is configured for the current stage.'))
        
        survey = self.stage_id.recruitment_survey_id
        if not survey.access_token:
            raise UserError(_('Survey is not properly configured.'))
        
        # Ensure survey is configured for recruitment
        if survey.survey_type != 'recruitment':
            raise UserError(_('Survey must be configured for recruitment type.'))
        
        # Ensure survey is active
        if not survey.active:
            raise UserError(_('Survey is not active.'))
        
        # Log the survey start for debugging
        _logger = logging.getLogger(__name__)
        _logger.info(f"Starting survey {survey.title} for applicant {self.partner_name or self.name}")
        
        # Instead of creating user input here, let the survey system handle it
        # We'll link the applicant in the controller when the survey starts
        return {
            'name': _('Interview Survey'),
            'type': 'ir.actions.act_url',
            'url': f'/survey/start/{survey.access_token}?applicant_id={self.id}',
            'target': 'new',
        }

