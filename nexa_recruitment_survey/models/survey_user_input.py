from odoo import models, fields, api, _


class SurveyUserInput(models.Model):
    _inherit = 'survey.user_input'

    applicant_id = fields.Many2one(
        'hr.applicant',
        string='Applicant',
        help='Related applicant for recruitment surveys'
    )
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to trigger recomputation of survey count"""
        records = super().create(vals_list)
        # Trigger recomputation for affected applicants
        for record in records:
            if record.applicant_id:
                record.applicant_id._compute_completed_surveys_count()
        return records
    
    def write(self, vals):
        """Override write to trigger recomputation when state changes"""
        result = super().write(vals)
        # If state changed to 'done', trigger recomputation
        if 'state' in vals and vals['state'] == 'done':
            for record in self:
                if record.applicant_id:
                    record.applicant_id._compute_completed_surveys_count()
        return result
    
    def _mark_done(self):
        """Override _mark_done to handle applicant notification and recomputation"""
        result = super()._mark_done()
        for record in self:
            if record.applicant_id:
                # Trigger recomputation of survey count
                record.applicant_id._compute_completed_surveys_count()
                # Post a message to the applicant record
                record.applicant_id.message_post(
                    body=_('Survey "%s" has been completed with a score of %s%%') % (
                        record.survey_id.title,
                        record.scoring_percentage
                    ),
                    message_type='notification'
                )
        return result
    
    def action_view_survey(self):
        """Action to view the survey form"""
        self.ensure_one()
        return {
            'name': _('Survey: %s') % self.survey_id.title,
            'type': 'ir.actions.act_window',
            'res_model': 'survey.survey',
            'res_id': self.survey_id.id,
            'view_mode': 'form',
            'target': 'new',
        }