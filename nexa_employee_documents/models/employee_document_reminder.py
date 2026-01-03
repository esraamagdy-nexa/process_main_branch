from odoo import models, api

class EmployeeDocumentReminder(models.AbstractModel):
    _name = 'employee.document.reminder'
    _description = 'Multi-Company Employee Document Reminder Cron Wrapper'

    @api.model
    def run_expiry_reminder_for_all_companies(self):
        """
        Loop over all companies and trigger the employee document expiry reminder logic
        in the context of each company.
        """
        companies = self.env['res.company'].search([])
        for company in companies:
            # Change context to the company
            self.env.company = company
            # Call the actual logic in the proper context
            self.env['employee.document.line'].with_company(company).send_expiry_reminders()