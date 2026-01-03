# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import http
from odoo.http import request
from odoo.addons.survey.controllers import main


class ApplicantSurvey(main.Survey):
    """Override survey controller to handle applicant context in recruitment surveys"""
    
    def _prepare_retry_additional_values(self, answer):
        """Override to include applicant_id when retrying surveys"""
        result = super()._prepare_retry_additional_values(answer)
        if answer.applicant_id:
            result["applicant_id"] = answer.applicant_id.id
        return result
    
    def survey_start(self, survey_token, answer_token=None, email=False, **post):
        """Override survey_start to handle applicant context"""
        # Get applicant_id from URL parameters
        applicant_id = post.get('applicant_id')
        
        # Call the parent method first
        result = super().survey_start(survey_token, answer_token, email, **post)
        
        # If we have an applicant_id and no answer_token, we need to link the applicant
        # to the newly created user input
        if applicant_id and not answer_token:
            try:
                # Find the most recent user input for this survey
                survey_sudo = request.env['survey.survey'].sudo().search([
                    ('access_token', '=', survey_token)
                ], limit=1)
                
                if survey_sudo:
                    # Get the most recent user input for this survey
                    user_input = request.env['survey.user_input'].sudo().search([
                        ('survey_id', '=', survey_sudo.id),
                        ('applicant_id', '=', False)  # Not already linked
                    ], order='create_date desc', limit=1)
                    
                    if user_input:
                        # Link the applicant to the user input
                        user_input.applicant_id = int(applicant_id)
                        user_input.email = user_input.applicant_id.email_from
                        user_input.nickname = user_input.applicant_id.partner_name or user_input.applicant_id.name
                        
                        # Redirect to the survey with the answer token
                        return request.redirect(f'/survey/start/{survey_token}?answer_token={user_input.access_token}')
                        
            except Exception as e:
                import logging
                _logger = logging.getLogger(__name__)
                _logger.warning(f"Error linking applicant to survey: {e}")
        
        return result
    
    def _prepare_survey_data(self, survey_sudo, answer_sudo, **post):
        """Override to ensure applicant context is available in survey data"""
        data = super()._prepare_survey_data(survey_sudo, answer_sudo, **post)
        
        # Add applicant context for recruitment surveys
        if survey_sudo.survey_type == 'recruitment' and answer_sudo.applicant_id:
            data['applicant'] = answer_sudo.applicant_id
            data['applicant_context'] = {
                'name': answer_sudo.applicant_id.partner_name or answer_sudo.applicant_id.name,
                'email': answer_sudo.applicant_id.email_from,
                'phone': answer_sudo.applicant_id.partner_phone,
                'job_position': answer_sudo.applicant_id.job_id.name if answer_sudo.applicant_id.job_id else '',
                'stage': answer_sudo.applicant_id.stage_id.name if answer_sudo.applicant_id.stage_id else '',
                'company': answer_sudo.applicant_id.company_id.name if answer_sudo.applicant_id.company_id else '',
            }
        
        return data
    
