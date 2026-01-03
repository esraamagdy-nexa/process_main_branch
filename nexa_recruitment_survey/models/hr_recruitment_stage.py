from odoo import models, fields, api, _


class HrRecruitmentStage(models.Model):
    _inherit = 'hr.recruitment.stage'

    recruitment_survey_id = fields.Many2one(
        'survey.survey',
        string='Recruitment Survey',
        domain=[('survey_type', '=', 'recruitment')],
        help='Select a recruitment survey to be linked to this stage'
    )


