from odoo import models, fields, api
import re
import logging

_logger = logging.getLogger(__name__)

class EmployeeDocument(models.Model):
    _name = 'employee.document'
    _description = 'Employee Document Type'

    name = fields.Char(string='Document Name', required=True)
    extra_notifier_ids = fields.Many2many('res.users', string='Extra Notifiers')
    reminder_line_ids = fields.One2many(
        'employee.document.reminder.line',
        'document_id',
        string='Reminder Periods',
        help="Set up multiple reminders for different periods before the document expires."
    )
    remind_employee = fields.Boolean(string='Remind Employee')
    remind_manager = fields.Boolean(string='Remind Manager')

class EmployeeDocumentReminderLine(models.Model):
    """
    Model to store multiple reminder periods for a single document type.
    Each record represents a specific number of days before expiry to send a reminder.
    """
    _name = 'employee.document.reminder.line'
    _description = 'Employee Document Reminder Line'
    _order = 'days_before_expiry desc'

    document_id = fields.Many2one(
        'employee.document',
        string='Document',
        required=True,
        ondelete='cascade',
        help="The document type this reminder line belongs to."
    )
    days_before_expiry = fields.Integer(
        string='Remind (Days Before Expiry)',
        required=True,
        default=7,
        help="A reminder email will be sent this many days before the document's expiry date."
    )


class EmployeeDocumentLine(models.Model):
    """
    Represents an instance of a document for a specific employee, including
    the expiry date and the attached file. Can also be linked with the
    Odoo Documents application via ``documents.document``.
    """
    _name = 'employee.document.line'
    _description = 'Employee Document Line'

    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='cascade'
    )
    document_id = fields.Many2one(
        'employee.document',
        string='Document Type',
        required=True
    )
    expiry_date = fields.Date(string='Expiry Date', required=True)

    document_file = fields.Binary(string='Uploaded Document', attachment=True)
    document_filename = fields.Char(string='Document Filename')
    drive_url = fields.Char(
        string='Drive URL',
        help='URL link to document in Google Drive or other cloud storage'
    )
    document_document_id = fields.Many2one(
        'documents.document',
        string='Documents Record',
        help='Linked record in the Documents app representing this employee document.'
    )

    def action_view_document(self):
        """Open the document file in a new window/tab"""
        self.ensure_one()
        # If linked to Documents, open the Documents record for a richer experience
        if self.document_document_id:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'documents.document',
                'view_mode': 'form',
                'res_id': self.document_document_id.id,
                'target': 'current',
            }

        # Fallback: open the stored binary directly if available
        if self.document_file:
            return {
                'type': 'ir.actions.act_url',
                'url': f'/web/content?model={self._name}&id={self.id}&field=document_file&filename_field=document_filename&download=true',
                'target': 'new',
            }
        return False

    def action_download_document(self):
        """Download the document file"""
        self.ensure_one()
        # If linked to Documents, download from the related attachment when possible
        if self.document_document_id and self.document_document_id.attachment_id:
            attachment = self.document_document_id.attachment_id
            return {
                'type': 'ir.actions.act_url',
                'url': f'/web/content/{attachment.id}?download=true',
                'target': 'self',
            }

        # Fallback: serve from the binary field on this model
        if self.document_file:
            return {
                'type': 'ir.actions.act_url',
                'url': f'/web/content?model={self._name}&id={self.id}&field=document_file&filename_field=document_filename&download=true',
                'target': 'self',
            }
        return False

    @api.depends('employee_id.name', 'document_id.name', 'expiry_date')
    def _compute_display_name(self):
        """Friendly display name used in Documents 'Linked To' section."""
        for line in self:
            parts = []
            if line.employee_id:
                parts.append(line.employee_id.name)
            if line.document_id:
                parts.append(line.document_id.name)
            if line.expiry_date:
                parts.append(fields.Date.to_string(line.expiry_date))
            line.display_name = " - ".join(parts) if parts else "Employee Document Line"

    # -------------------------------------------------------------------------
    # CRUD with sync to documents.document
    # -------------------------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        # Collect all changed fields from all vals
        all_fields = set()
        for vals in vals_list:
            all_fields.update(vals.keys())
        records._sync_to_documents(changed_fields=all_fields)
        return records

    def write(self, vals):
        res = super().write(vals)
        if self.env.context.get('skip_sync_to_documents'):
            return res

        # Sync when relevant fields change
        sync_fields = {'document_file', 'document_filename', 'drive_url', 'expiry_date', 'employee_id', 'document_id'}
        changed = sync_fields & set(vals.keys())
        if changed:
            self._sync_to_documents(changed_fields=set(vals.keys()))
        return res

    def _sync_to_documents(self, changed_fields=None):
        """Create or update linked documents.document records."""
        Documents = self.env['documents.document']
        Attachment = self.env['ir.attachment']
        changed_fields = changed_fields or set()

        for line in self:
            # Build document values
            doc_vals = {
                'name': line.document_filename or (line.document_id.name if line.document_id else 'Employee Document'),
                'owner_id': self.env.user.id,
                'res_model': 'employee.document.line',
                'res_id': line.id,
                'res_name': line.display_name,
                'expiry_date': line.expiry_date or False,
            }

            # Optional fields
            if line.employee_id:
                doc_vals['company_id'] = line.employee_id.company_id.id if line.employee_id.company_id else False
                doc_vals['partner_id'] = line.employee_id.work_contact_id.id if line.employee_id.work_contact_id else False

            # Handle file attachment - create new if file changed or no attachment exists
            if line.document_file:
                needs_new_attachment = (
                    'document_file' in changed_fields or  # File was just uploaded/changed
                    not line.document_document_id or      # No linked document yet
                    not line.document_document_id.attachment_id  # Document has no attachment
                )
                if needs_new_attachment:
                    attachment = Attachment.create({
                        'name': doc_vals['name'],
                        'datas': line.document_file,
                        'res_model': 'employee.document.line',
                        'res_id': line.id,
                        'company_id': doc_vals.get('company_id', False),
                    })
                    doc_vals.update({'type': 'binary', 'attachment_id': attachment.id})
            # Handle URL
            elif line.drive_url:
                doc_vals.update({'type': 'url', 'url': line.drive_url})

            # Create or update document
            if line.document_document_id:
                line.document_document_id.with_context(skip_sync_to_employee_line=True).write(doc_vals)
            else:
                doc = Documents.with_context(skip_sync_to_employee_line=True).create(doc_vals)
                line.with_context(skip_sync_to_documents=True).write({'document_document_id': doc.id})

    expiry_status = fields.Selection([
        ('valid', 'Valid'),
        ('near', 'Near Expiry'),
        ('expired', 'Expired')
    ], string='Expiry Status', compute='_compute_expiry_status', store=True)

    @api.depends('expiry_date', 'document_id.reminder_line_ids.days_before_expiry')
    def _compute_expiry_status(self):
        """
        Computes the status of the document based on its expiry date.
        - 'expired': The expiry date is in the past.
        - 'near': The expiry date is approaching, within the largest reminder period.
        - 'valid': The document is not expired or near expiry.
        """
        today = fields.Date.today()
        for record in self:
            if not record.expiry_date:
                record.expiry_status = 'valid'
                continue

            delta = (record.expiry_date - today).days
            reminder_days = record.document_id.reminder_line_ids.mapped('days_before_expiry')

            if delta < 0:
                record.expiry_status = 'expired'
            elif reminder_days and delta <= max(reminder_days):
                record.expiry_status = 'near'
            else:
                record.expiry_status = 'valid'

    @api.model
    def send_expiry_reminders(self):
        today = fields.Date.today()

        # Load per-company configuration
        company = self.env.company
        default_reminder_period = company.reminder_period or 7
        global_users = company.global_reminder_user_ids

        # Search for documents with an expiry date
        document_lines = self.search([
            ('expiry_date', '!=', False)
        ])

        # Load email template
        template = self.env.ref('nexa_employee_documents.employee_document_expiry_email_template',
                                raise_if_not_found=False)
        if not template:
            _logger.warning("Employee document expiry email template not found. Cannot send reminders.")
            return

        # Email validation helper
        def is_valid_email(email):
            email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            return re.match(email_regex, email) is not None

        for doc_line in document_lines:
            # Determine reminder period per document (fallback to global default)
            days_to_expiry = (doc_line.expiry_date - today).days

            # Use specific reminder lines if they exist, otherwise use the company default
            reminder_days_list = doc_line.document_id.reminder_line_ids.mapped('days_before_expiry')
            if not reminder_days_list:
                reminder_days_list = [default_reminder_period]

            # Check if today is one of the designated reminder days
            if days_to_expiry in reminder_days_list:
                recipients = []

                # Employee email
                if doc_line.document_id.remind_employee and doc_line.employee_id.work_email:
                    recipients.append(doc_line.employee_id.work_email)

                # Manager email
                if doc_line.document_id.remind_manager and doc_line.employee_id.parent_id:
                    manager_email = doc_line.employee_id.parent_id.work_email
                    if manager_email:
                        recipients.append(manager_email)

                # Extra notifiers from the document definition
                recipients += doc_line.document_id.extra_notifier_ids.mapped('email')

                # Add Global Reminder Users (company-wide)
                recipients += global_users.mapped('email')

                # Remove duplicates and invalid emails
                recipients = list(set(filter(None, recipients)))
                valid_recipients = [email for email in recipients if is_valid_email(email)]

                if not valid_recipients:
                    _logger.info(
                        f"No valid recipients found for document {doc_line.document_id.name} for employee {doc_line.employee_id.name}.")
                    continue

                # Send emails
                for email in valid_recipients:
                    template.send_mail(
                        doc_line.id,
                        email_values={'email_to': email},
                        force_send=True
                    )
                    _logger.info(f"Sent expiry reminder for document {doc_line.document_id.name} to {email}.")