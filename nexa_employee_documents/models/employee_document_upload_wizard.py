# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class EmployeeDocumentUploadWizard(models.TransientModel):
    _name = 'employee.document.upload.wizard'
    _description = 'Upload Document Wizard'

    document_file = fields.Binary(string='Document')
    document_filename = fields.Char(string='Filename')
    drive_url = fields.Char(
        string='Drive URL',
        help='URL link to document in Google Drive or other cloud storage'
    )
    document_line_id = fields.Many2one('employee.document.line', string='Document Line')

    def action_upload_document(self):
        # Validate that at least one is provided
        if not self.document_file and not self.drive_url:
            raise ValidationError('Please provide either a document file or a Drive URL.')
        
        vals = {}
        if self.document_file:
            vals.update({
                'document_file': self.document_file,
                'document_filename': self.document_filename,
            })
        if self.drive_url:
            vals['drive_url'] = self.drive_url

        # Write triggers automatic sync to documents.document
        if vals:
            self.document_line_id.write(vals)