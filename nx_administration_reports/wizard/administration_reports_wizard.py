from odoo import models, fields, api, _


class AdministrationReportsWizard(models.TransientModel):
    _name = 'administration.reports.wizard'
    _description = 'Administration Reports Wizard'

    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True)
    job_id = fields.Many2one(comodel_name='hr.job', string='Job', related='employee_id.job_id', store=True)
    department_id = fields.Many2one(comodel_name='hr.department', string='Department',
                                    related='employee_id.department_id', store=True)
    barcode = fields.Char(string='Barcode', related='employee_id.barcode', store=True)
    model_type = fields.Selection(selection=[
        ('appointment', 'Appointment Letter'),
        ('commencement', 'Work Commencement Advice'),
        ('acknowledgment', 'Acknowledgment'),
        ('penalty', 'Penalty Notice'),
        ('warning', 'Warning Letter'),
        ('warning_deduction', 'Warning Letter with Deduction'),
        ('final_warning', 'Final Warning with Termination'),
        ('to_whom_concern', 'To Whom It May Concern'),
        ('experience_certificate', 'Experience Certificate'),
        ('vacation_request', 'Vacation Request'),
        ('salary_continuity', 'Salary Continuity Certificate'),
        ('business_trip', 'Business Trip Application'),
        ('business_trip_form', 'Business Trip Form'),
        ('return_vacation', 'Return from Vacation Declaration'),
        ('annual_leave_summary', 'Annual Leave Summary'),
        ('sick_leave_summary', 'Sick Leave Summary'),
        ('loan_application', 'Loan Application'),
        ('asset_receipt', 'Asset Receipt Form'),
        ('vehicle_receipt', 'Vehicle Receipt Declaration'),
        ('resignation_acceptance', 'Resignation Acceptance'),
        ('end_of_service', 'End of Service'),
        ('notice_period_exemption', 'Notice Period Exemption'),
        ('clearance_form', 'Clearance Form'),
        ('salary_transfer', 'Salary Transfer Form'),
        ('special_working_hours_policy', 'Special Working Hours Policy'),
        ('penalties_table', 'Penalties and Violations Table'),
        ('comprehensive_penalties', 'Comprehensive Penalties Report'),
    ], string='Model Type', required=True)

    def action_print_report(self):
        if self.model_type == 'appointment':
            return self.env.ref('nx_administration_reports.action_appointment_letter_report').report_action(self)
        elif self.model_type == 'commencement':
            return self.env.ref('nx_administration_reports.action_commencement_advice_report').report_action(self)
        elif self.model_type == 'acknowledgment':
            return self.env.ref('nx_administration_reports.action_acknowledgment_report').report_action(self)
        elif self.model_type == 'penalty':
            return self.env.ref('nx_administration_reports.action_penalty_notice_report').report_action(self)
        elif self.model_type == 'warning':
            return self.env.ref('nx_administration_reports.action_warning_letter_report').report_action(self)
        elif self.model_type == 'warning_deduction':
            return self.env.ref('nx_administration_reports.action_warning_letter_deduction_report').report_action(self)
        elif self.model_type == 'final_warning':
            return self.env.ref('nx_administration_reports.action_final_warning_termination_report').report_action(self)
        elif self.model_type == 'to_whom_concern':
            return self.env.ref('nx_administration_reports.action_to_whom_it_may_concern_report').report_action(self)
        elif self.model_type == 'experience_certificate':
            return self.env.ref('nx_administration_reports.action_experience_certificate_report').report_action(self)
        elif self.model_type == 'vacation_request':
            return self.env.ref('nx_administration_reports.action_vacation_request_report').report_action(self)
        elif self.model_type == 'salary_continuity':
            return self.env.ref('nx_administration_reports.action_salary_continuity_certificate_report').report_action(self)
        elif self.model_type == 'business_trip':
            return self.env.ref('nx_administration_reports.action_business_trip_application_report').report_action(self)
        elif self.model_type == 'business_trip_form':
            return self.env.ref('nx_administration_reports.action_business_trip_form_report').report_action(self)
        elif self.model_type == 'return_vacation':
            return self.env.ref('nx_administration_reports.action_return_vacation_report').report_action(self)
        elif self.model_type == 'annual_leave_summary':
            return self.env.ref('nx_administration_reports.action_annual_leave_summary_report').report_action(self)
        elif self.model_type == 'sick_leave_summary':
            return self.env.ref('nx_administration_reports.action_sick_leave_summary_report').report_action(self)
        elif self.model_type == 'loan_application':
            return self.env.ref('nx_administration_reports.action_loan_application_report').report_action(self)
        elif self.model_type == 'asset_receipt':
            return self.env.ref('nx_administration_reports.action_asset_receipt_report').report_action(self)
        elif self.model_type == 'vehicle_receipt':
            return self.env.ref('nx_administration_reports.action_vehicle_receipt_report').report_action(self)
        elif self.model_type == 'resignation_acceptance':
            return self.env.ref('nx_administration_reports.action_resignation_acceptance_report').report_action(self)
        elif self.model_type == 'end_of_service':
            return self.env.ref('nx_administration_reports.action_end_of_service_report').report_action(self)
        elif self.model_type == 'notice_period_exemption':
            return self.env.ref('nx_administration_reports.action_notice_period_exemption_report').report_action(self)
        elif self.model_type == 'clearance_form':
            return self.env.ref('nx_administration_reports.action_clearance_form_report').report_action(self)
        elif self.model_type == 'salary_transfer':
            return self.env.ref('nx_administration_reports.action_salary_transfer_report').report_action(self)
        elif self.model_type == 'special_working_hours_policy':
            return self.env.ref('nx_administration_reports.action_special_working_hours_policy_report').report_action(self)
        elif self.model_type == 'penalties_table':
            return self.env.ref('nx_administration_reports.action_penalties_table_report').report_action(self)
        elif self.model_type == 'comprehensive_penalties':
            return self.env.ref('nx_administration_reports.action_comprehensive_penalties_report').report_action(self)