from odoo import api, fields, models


class DocumentsDocument(models.Model):
    _inherit = 'documents.document'

    expiry_date = fields.Date(
        string='Expiry Date',
        help='Expiry date of the underlying business document (e.g., employee document).',
    )

    def _get_linked_employee_line(self):
        """Get the linked employee.document.line if this document is linked to one."""
        self.ensure_one()
        if self.res_model == 'employee.document.line' and self.res_id:
            return self.env['employee.document.line'].browse(self.res_id).exists()
        return False

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if not self.env.context.get('skip_sync_to_employee_line'):
            records._sync_to_employee_document_line()
        return records

    def write(self, vals):
        res = super().write(vals)
        if self.env.context.get('skip_sync_to_employee_line'):
            return res

        # Sync relevant changes to linked employee.document.line
        sync_fields = {'expiry_date', 'type', 'attachment_id', 'url', 'res_model', 'res_id'}
        if sync_fields & set(vals.keys()):
            self._sync_to_employee_document_line()

        return res

    def _sync_to_employee_document_line(self):
        """Sync document data to the linked employee.document.line."""
        for doc in self:
            line = doc._get_linked_employee_line()
            if not line:
                continue

            vals = {'document_document_id': doc.id}

            # Sync file content
            if doc.type == 'binary' and doc.attachment_id:
                vals.update({
                    'document_file': doc.attachment_id.datas,
                    'document_filename': doc.attachment_id.name,
                })
            # Sync URL
            elif doc.type == 'url' and doc.url:
                vals['drive_url'] = doc.url

            # Sync expiry_date (document → line)
            if doc.expiry_date != line.expiry_date:
                vals['expiry_date'] = doc.expiry_date

            if vals:
                line.with_context(skip_sync_to_documents=True).write(vals)
