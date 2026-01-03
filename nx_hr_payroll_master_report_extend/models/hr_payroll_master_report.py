# -*- coding: utf-8 -*-

import base64
import io
from collections import defaultdict
from datetime import datetime

from odoo import models, api, _
from odoo.addons.l10n_sa_hr_payroll.models.hr_payroll_master_report import (
    HrSaMasterReport as BaseHrSaMasterReport,
    XLSX,
)
from odoo.exceptions import ValidationError
from odoo.tools.misc import xlsxwriter


@api.model
def _default_get_all_countries(self, field_list=None):
    # Remove the SA country restriction - allow for all countries
    return super(models.Model, self).default_get(field_list)


def _action_generate_report_all_countries(self):
    # Remove the SA country restriction - allow for all countries
    company = self.env.company

    labels = [_('Employee ID'), _('Employee Name'), _('Joining Date'), _('Department'), _('Job Designation')]

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output)

    formats = {
        XLSX['TEXT']: workbook.add_format({'border': 1}),
        XLSX['DATE']: workbook.add_format({'border': 1, 'num_format': 'dd/mm/yyyy'}),
        XLSX['LABEL']: workbook.add_format({'border': 1, 'bold': True}),
    }

    payslips = self.env['hr.payslip'].search([
        ('date_from', '>=', self.date_from),
        ('date_to', '<=', self.date_to),
        ('company_id', '=', company.id),
        ('state', 'in', ['done', 'paid'])
    ])
    if not payslips:
        raise ValidationError(_('There are no eligible payslips for that period of time'))
    payslips_data = defaultdict(dict)
    for payslip in payslips:
        payslips_data[payslip.struct_id][payslip.employee_id] = payslip

    for struct in payslips_data:
        worksheet = workbook.add_worksheet(name=struct.name)

        i = 1
        for employee in payslips_data[struct]:
            joining_date = ''
            if employee.contract_id.date_start:
                joining_date = datetime.strptime(employee.contract_id.date_start.strftime('%Y-%m-%d'), '%Y-%m-%d').date()

            row = [
                (XLSX['TEXT'], employee.id),
                (XLSX['TEXT'], employee.name),
                (XLSX['DATE'], joining_date) if joining_date else (XLSX['TEXT'], ''),
                (XLSX['TEXT'], employee.department_id.name or ''),
                (XLSX['TEXT'], employee.job_title or ''),
            ]
            if i == 1:
                labels.extend(payslips_data[struct][employee].line_ids.mapped('name'))
            row.extend((XLSX['TEXT'], company.currency_id.format(t)) for t in payslips_data[struct][employee].line_ids.mapped('total'))
            self._write_row(worksheet, i, row, formats)
            i += 1

        for col, label in enumerate(labels):
            worksheet.write(0, col, label, formats[XLSX['LABEL']])
        worksheet.set_column(0, len(labels) - 1, 20)

    workbook.close()
    xlsx_data = output.getvalue()
    self.xlsx_file = base64.encodebytes(xlsx_data)
    self.xlsx_filename = f'{self.name}.xlsx'


# Monkey patch the original model to remove SA country restriction
BaseHrSaMasterReport.default_get = _default_get_all_countries
BaseHrSaMasterReport.action_generate_report = _action_generate_report_all_countries

