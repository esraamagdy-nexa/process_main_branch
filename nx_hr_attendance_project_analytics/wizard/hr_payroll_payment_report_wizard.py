import base64
import csv

from io import StringIO

from odoo import api, fields, models, _
from odoo.tools.misc import format_date
from odoo.addons.hr_payroll.wizard.hr_payroll_payment_report_wizard import HrPayrollPaymentReportWizard as HPPRW


def _create_csv_binary(self):
    output = StringIO()
    report_data = csv.writer(output)
    report_data.writerow(
        [_('Badge ID'), _('Report Date'), _('Payslip Period'), _('Employee name'), _('Identification No'), _('Employee address'), _('Bank account'),
         _('Amount to pay')])
    rows = []
    for slip in self.payslip_ids:
        private_address = ' '.join((
            slip.employee_id.private_street or '',
            slip.employee_id.private_street2 or '',
            slip.employee_id.private_zip or '',
            slip.employee_id.private_city or '',
            slip.employee_id.country_id.name or '',
        ))
        rows.append((
            slip.employee_id.barcode,
            format_date(self.env, fields.Date.today()),
            format_date(self.env, slip.date_from) + ' - ' + format_date(self.env, slip.date_to),
            slip.employee_id.name_english,
            slip.employee_id.identification_id,
            private_address,
            slip.employee_id.bank_account_id.acc_number,
            str(slip.net_wage)
        ))
    report_data.writerows(rows)
    return base64.encodebytes(output.getvalue().encode())

HPPRW._create_csv_binary = _create_csv_binary
