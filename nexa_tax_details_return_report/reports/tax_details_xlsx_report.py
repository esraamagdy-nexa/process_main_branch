import io
import xlsxwriter
from odoo import http
from odoo.http import request
from datetime import datetime, date


class TaxDetailsXlsxReport(http.Controller):

    @http.route('/report/xlsx/tax_details', type='http', auth='user', csrf=False)
    def download_tax_details(self, wizard_id=None, **kw):
        # Validate wizard and fetch
        if not wizard_id:
            return request.not_found()
        try:
            wiz = request.env['tax.details.wizard'].sudo().browse(int(wizard_id))
        except (ValueError, TypeError):
            return request.not_found()
        if not wiz.exists():
            return request.not_found()

        # Helper to convert string to date
        def to_date(val):
            if isinstance(val, date):
                return val
            try:
                return datetime.strptime(val, '%Y-%m-%d').date()
            except Exception:
                return None

        def get_tax_data():
            # Get all tax lines
            tax_lines = request.env['account.move.line'].sudo().search([
                ('date', '>=', wiz.date_from),
                ('date', '<=', wiz.date_to),
                ('company_id', '=', wiz.company_id.id),
                ('move_id.state', '=', 'posted'),
                ('tax_line_id', '!=', False),
            ])

            # Get all base lines
            base_lines = request.env['account.move.line'].sudo().search([
                ('date', '>=', wiz.date_from),
                ('date', '<=', wiz.date_to),
                ('company_id', '=', wiz.company_id.id),
                ('move_id.state', '=', 'posted'),
                ('tax_ids', '!=', False),
                ('tax_line_id', '=', False),
            ])

            # Calculate sales base and tax amount
            sales_tax_amount = sum(abs(line.balance) for line in tax_lines if line.tax_line_id.type_tax_use == 'sale')
            purchase_tax_amount = sum(
                abs(line.balance) for line in tax_lines if line.tax_line_id.type_tax_use == 'purchase')
            sales_net_amount = sum(
                abs(line.balance) for line in base_lines if any(tax.type_tax_use == 'sale' for tax in line.tax_ids))
            purchase_net_amount = sum(
                abs(line.balance) for line in base_lines if any(tax.type_tax_use == 'purchase' for tax in line.tax_ids))

            return sales_net_amount, sales_tax_amount, purchase_net_amount, purchase_tax_amount

        def get_detailed_sales_data():
            # Get sales tax lines
            sales_tax_lines = request.env['account.move.line'].sudo().search([
                ('date', '>=', wiz.date_from),
                ('date', '<=', wiz.date_to),
                ('company_id', '=', wiz.company_id.id),
                ('move_id.state', '=', 'posted'),
                ('tax_line_id', '!=', False),
                ('tax_line_id.type_tax_use', '=', 'sale'),
            ])

            detailed_data = []
            for tax_line in sales_tax_lines:
                # Find base lines for this tax line
                base_lines = request.env['account.move.line'].sudo().search([
                    ('move_id', '=', tax_line.move_id.id),
                    ('tax_ids', 'in', [tax_line.tax_line_id.id]),
                    ('tax_line_id', '=', False),
                ])

                # Calculate base amount for this tax line
                base_amount = sum(abs(line.balance) for line in base_lines)
                detailed_data.append({
                    'invoice_no': tax_line.move_id.name or '',
                    'move_type': tax_line.move_id.journal_id.name or '',
                    'journal_no': tax_line.move_id.name or '',
                    'ref': tax_line.move_id.ref or '',
                    'date': tax_line.date,
                    'customer_name': tax_line.partner_id.name or '',
                    'customer_vat': tax_line.partner_id.vat or '',
                    'amount_ex_vat': base_amount,
                    'vat_amount': abs(tax_line.balance),
                    'total': base_amount + abs(tax_line.balance),
                    'remarks': ''
                })

            return detailed_data

        def get_detailed_purchase_data():
            # Get purchase tax lines
            purchase_tax_lines = request.env['account.move.line'].sudo().search([
                ('date', '>=', wiz.date_from),
                ('date', '<=', wiz.date_to),
                ('company_id', '=', wiz.company_id.id),
                ('move_id.state', '=', 'posted'),
                ('tax_line_id', '!=', False),
                ('tax_line_id.type_tax_use', '=', 'purchase'),
            ])

            detailed_data = []
            for tax_line in purchase_tax_lines:
                # Find base lines for this tax line
                base_lines = request.env['account.move.line'].sudo().search([
                    ('move_id', '=', tax_line.move_id.id),
                    ('tax_ids', 'in', [tax_line.tax_line_id.id]),
                    ('tax_line_id', '=', False),
                ])

                # Calculate base amount for this tax line
                base_amount = sum(abs(line.balance) for line in base_lines)
                detailed_data.append({
                    'invoice_no': tax_line.move_id.name or '',
                    'move_type': tax_line.move_id.journal_id.name or '',
                    'journal_no': tax_line.move_id.name or '',
                    'ref': tax_line.move_id.ref or '',
                    'date': tax_line.date,
                    'vendor_name': tax_line.partner_id.name or '',
                    'vendor_vat': tax_line.partner_id.vat or '',
                    'amount_ex_vat': base_amount,
                    'vat_amount': abs(tax_line.balance),
                    'total': base_amount + abs(tax_line.balance),
                    'remarks': ''
                })
            return detailed_data

        # Get tax data
        sales_net_amount, sales_tax_amount, purchase_net_amount, purchase_tax_amount = get_tax_data()

        # Prepare workbook
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        #  Formats
        bold = workbook.add_format({'bold': True, 'border': 1})
        label_fmt = workbook.add_format({'bold': True, 'align': 'left', 'border': 1})
        table_header_fmt = workbook.add_format({'bold': True, 'align': 'center', 'border': 1})

        date_fmt = workbook.add_format(
            {'num_format': 'yyyy-mm-dd', 'align': 'left', 'color': '#754C00', 'bold': True, 'border': 1})
        sale_header_fmt = workbook.add_format(
            {'bold': True, 'font_size': 11, 'border': 1, 'bg_color': '#8FBC8B', 'valign': 'vcenter',
             'align': 'center', })
        sale_green_cell = workbook.add_format(
            {'font_size': 9, 'rotation': 90, 'bg_color': '#008000', 'color': 'white', 'border': 1, 'bold': True,
             'align': 'center',
             'valign': 'vcenter', })
        sale_currency = workbook.add_format(
            {'num_format': '#,##0.00', 'align': 'center', 'valign': 'vcenter', 'bg_color': '#D0F0C0', 'border': 1})
        sale_table = workbook.add_format({'align': 'center', 'valign': 'vcenter', 'bg_color': '#D0F0C0', 'border': 1})
        #######################################
        pu_header_fmt = workbook.add_format(
            {'bold': True, 'font_size': 11, 'border': 1, 'bg_color': '#B9D9EB', 'valign': 'vcenter',
             'align': 'center', })
        pu_blue_cell = workbook.add_format(
            {'font_size': 9, 'rotation': 90, 'bg_color': '#0000FF', 'color': 'white', 'border': 1, 'bold': True,
             'align': 'center',
             'valign': 'vcenter', })
        pu_currency = workbook.add_format(
            {'num_format': '#,##0.00', 'align': 'center', 'valign': 'vcenter', 'bg_color': '#F0F8FF', 'border': 1})
        pu_table = workbook.add_format({'align': 'center', 'valign': 'vcenter', 'bg_color': '#F0F8FF', 'border': 1})
        #########################################
        ps_header_fmt = workbook.add_format(
            {'bold': True, 'font_size': 11, 'border': 1, 'bg_color': '#FFD68A', 'valign': 'vcenter',
             'align': 'center', })
        ps_orange_cell = workbook.add_format(
            {'font_size': 9, 'rotation': 90, 'bg_color': '#FFB52E', 'color': 'white', 'border': 1, 'bold': True,
             'align': 'center',
             'valign': 'vcenter', })
        ps_currency = workbook.add_format(
            {'num_format': '#,##0.00', 'align': 'center', 'valign': 'vcenter', 'bg_color': '#FFD68A', 'border': 1})
        ps_table = workbook.add_format({'align': 'center', 'valign': 'vcenter', 'bg_color': '#FFD68A', 'border': 1})
        #########################################
        vat_sale_pu_header = workbook.add_format(
            {'bold': True, 'font_size': 11, 'border': 1, 'bg_color': '#367c2b', 'color': 'white', 'valign': 'vcenter',
             'align': 'center', })
        vat_sale_pu_currency = workbook.add_format(
            {'num_format': '#,##0.00', 'align': 'center', 'valign': 'vcenter', 'border': 1})
        vat_sale_pu_currency_total = workbook.add_format(
            {'num_format': '#,##0.00', 'align': 'center', 'valign': 'vcenter', 'bg_color': '#367c2b', 'color': 'white',
             'border': 1})

        # ========================================= SHEET 1 ===================================================
        sheet1 = workbook.add_worksheet('VAT Return')

        sheet1.set_column('A:A', 15)
        sheet1.set_column('B:B', 25)
        sheet1.set_column('C:D', 15)
        sheet1.set_column('E:G', 15)

        for idx in (8, 13, 17):
            sheet1.set_row(idx, 30)

        sheet1.merge_range('A1:C1', 'Entity Name:', label_fmt)
        sheet1.merge_range('D1:E1', wiz.company_id.name or '', bold)
        sheet1.merge_range('A2:C2', 'Vat registration Number /\t الرقم الضريبى :', label_fmt)
        sheet1.merge_range('D2:E2', wiz.company_id.vat or '', bold)
        sheet1.merge_range('A3:C3', 'Month From :', label_fmt)
        sheet1.merge_range('D3:E3', to_date(wiz.date_from), date_fmt)
        sheet1.merge_range('A4:C4', 'Month End :', label_fmt)
        sheet1.merge_range('D4:E4', to_date(wiz.date_to), date_fmt)

        #  VAT on Sales section
        sheet1.merge_range('A7:A9', 'Vat On \nSales', sale_green_cell)
        sheet1.merge_range('A5:D6', 'ضريبة قيمة مضافة على المبيعات', sale_header_fmt)
        sheet1.merge_range('B7:D7', 'ضريبة المبيعات', sale_table)
        sheet1.merge_range('B8:D8', 'Total Sales \tإجمالي المبيعات', sale_table)
        sheet1.merge_range('B9:F9', 'Net Sales Tax \tصافي ضريبة المبيعات', sale_table)

        sheet1.merge_range('E5:E6', 'Amount Exclusive of Vat \nالمبلغ', sale_header_fmt)
        sheet1.write('E7', sales_net_amount, sale_currency)
        sheet1.write('E8', sales_net_amount, sale_currency)

        sheet1.merge_range('F5:F6', 'Adjustments \nالتعديل', sale_header_fmt)
        sheet1.write('F7', 0, sale_currency)
        sheet1.write('F8', 0, sale_currency)

        sheet1.merge_range('G5:G6', 'Vat Amount \nملبغ الضريبة', sale_header_fmt)
        sheet1.write('G7', sales_tax_amount, sale_currency)
        sheet1.write('G8', sales_tax_amount, sale_currency)
        sheet1.write('G9', sales_tax_amount, sale_currency)

        #  VAT on Purchase section
        sheet1.merge_range('A12:A14', 'Vat On \nPurchase', pu_blue_cell)
        sheet1.merge_range('A10:D11', 'ضريبة قيمة مضافة على المشتريات', pu_header_fmt)
        sheet1.merge_range('B12:D12', 'ضريبة المشتريات', pu_table)
        sheet1.merge_range('B13:D13', 'Total Purchase \tإجمالي المشتريات', pu_table)
        sheet1.merge_range('B14:F14', 'Net Purchase Tax \tصافي ضريبة المشتريات', pu_table)

        sheet1.merge_range('E10:E11', 'Amount Exclusive of Vat \nالمبلغ', pu_header_fmt)
        sheet1.write('E12', purchase_net_amount, pu_currency)
        sheet1.write('E13', purchase_net_amount, pu_currency)

        sheet1.merge_range('F10:F11', 'Adjustments \nالتعديل', pu_header_fmt)
        sheet1.write('F12', 0, pu_currency)
        sheet1.write('F13', 0, pu_currency)

        sheet1.merge_range('G10:G11', 'Vat Amount \nملبغ الضريبة', pu_header_fmt)
        sheet1.write('G12', purchase_tax_amount, pu_currency)
        sheet1.write('G13', purchase_tax_amount, pu_currency)
        sheet1.write('G14', purchase_tax_amount, pu_currency)

        #  VAT Payment Summary
        sheet1.merge_range('A15:A18', 'Vat Payment \nSummary', ps_orange_cell)
        sheet1.merge_range('B15:F15', 'Total Vat due to current period \tإجمالى الضريبة المستحقة للفترة', ps_table)
        sheet1.merge_range('B16:F16', 'Correction from previous periods \tالمصححات من فترات سابقة', ps_table)
        sheet1.merge_range('B17:F17',
                           'Vat credit card forward from previous periods \tالرصيد الضريبي للبطاقة الائتمانية من فترات سابقة',
                           ps_table)
        sheet1.merge_range('B18:F18', 'Net Vat Due \tصافى ضريبة القيمة المضافة', ps_header_fmt)

        net_vat_due = sales_tax_amount - purchase_tax_amount
        sheet1.write('G15', net_vat_due, ps_currency)
        sheet1.write('G16', '-', ps_currency)
        sheet1.write('G17', '-', ps_currency)
        sheet1.write('G18', net_vat_due, ps_currency)

        # ========================================= SHEET 2 ===================================================
        sheet2 = workbook.add_worksheet('VAT Sales')

        sheet2.set_column('A:A', 20)
        sheet2.set_column('B:B', 25)
        sheet2.set_column('C:C', 20)
        sheet2.set_column('D:D', 15)
        sheet2.set_column('E:E', 15)
        sheet2.set_column('F:F', 35)
        sheet2.set_column('G:G', 25)
        sheet2.set_column('H:J', 25)
        sheet2.set_column('K:K', 30)

        sheet2.merge_range('A1:B1', 'Entity Name:', label_fmt)
        sheet2.merge_range('C1:E1', wiz.company_id.name or '', bold)
        sheet2.merge_range('A2:B2', 'Vat registration Number /\t الرقم الضريبى :', label_fmt)
        sheet2.merge_range('C2:E2', wiz.company_id.vat or '', bold)
        sheet2.merge_range('A3:B3', 'Month From :', label_fmt)
        sheet2.merge_range('C3:E3', to_date(wiz.date_from), date_fmt)
        sheet2.merge_range('A4:B4', 'Month End :', label_fmt)
        sheet2.merge_range('C4:E4', to_date(wiz.date_to), date_fmt)

        sheet2.merge_range('A6:G6', 'ضريبة المبيعات', table_header_fmt)

        # Table Headers
        sheet2.write(6, 0, 'Invoice No \nرقم الفاتورة', vat_sale_pu_header)
        sheet2.write(6, 1, 'نوع حركة', vat_sale_pu_header)
        sheet2.write(6, 2, 'رقم دفتر يومية', vat_sale_pu_header)
        sheet2.write(6, 3, 'Ref \nرقم فاتورة', vat_sale_pu_header)
        sheet2.write(6, 4, 'Date \nالتاريخ', vat_sale_pu_header)
        sheet2.write(6, 5, 'Customer name \nالعميل ', vat_sale_pu_header)
        sheet2.write(6, 6, 'Customer VAT Registration  \nالرقم الضريبي', vat_sale_pu_header)
        sheet2.write(6, 7, 'Amount exclusive of VAT \nالمبالغ الخاضعة للضريبة الأساسية', vat_sale_pu_header)
        sheet2.write(6, 8, 'VAT Amount \nقيمة الضريبة ', vat_sale_pu_header)
        sheet2.write(6, 9, 'Total \nإجمالي', vat_sale_pu_header)
        sheet2.write(6, 10, 'Remarks \nملاحظات', vat_sale_pu_header)
        sheet2.set_row(6, 30)

        # Get detailed sales data
        detailed_sales_data = get_detailed_sales_data()

        row = 7
        total_amount_ex_vat = 0
        total_vat_amount = 0
        total_total = 0

        for data in detailed_sales_data:
            total_amount_ex_vat += data['amount_ex_vat']
            total_vat_amount += data['vat_amount']
            total_total += data['total']

            sheet2.write(row, 0, data['invoice_no'], label_fmt)
            sheet2.write(row, 1, data['move_type'], label_fmt)
            sheet2.write(row, 2, data['journal_no'], label_fmt)
            sheet2.write(row, 3, data['ref'], label_fmt)
            sheet2.write(row, 4, data['date'], date_fmt)
            sheet2.write(row, 5, data['customer_name'], label_fmt)
            sheet2.write(row, 6, data['customer_vat'], label_fmt)
            sheet2.write(row, 7, data['amount_ex_vat'], vat_sale_pu_currency)
            sheet2.write(row, 8, data['vat_amount'], vat_sale_pu_currency)
            sheet2.write(row, 9, data['total'], vat_sale_pu_currency)
            sheet2.write(row, 10, data['remarks'], label_fmt)
            row += 1

        # Total row
        if row > 7:
            sheet2.merge_range(row, 0, row, 6, 'Total', vat_sale_pu_header)
            sheet2.write(row, 7, total_amount_ex_vat, vat_sale_pu_currency_total)
            sheet2.write(row, 8, total_vat_amount, vat_sale_pu_currency_total)
            sheet2.write(row, 9, total_total, vat_sale_pu_currency_total)
            sheet2.write(row, 10, '', vat_sale_pu_header)

        # =============================== SHEET 3 ===============================
        sheet3 = workbook.add_worksheet('VAT Purchase')

        sheet3.set_column('A:A', 20)
        sheet3.set_column('B:B', 25)
        sheet3.set_column('C:C', 20)
        sheet3.set_column('D:D', 15)
        sheet3.set_column('E:E', 15)
        sheet3.set_column('F:F', 35)
        sheet3.set_column('G:G', 25)
        sheet3.set_column('H:J', 25)
        sheet3.set_column('K:K', 30)

        sheet3.merge_range('A1:B1', 'Entity Name:', label_fmt)
        sheet3.merge_range('C1:E1', wiz.company_id.name or '', bold)
        sheet3.merge_range('A2:B2', 'Vat registration Number /\t الرقم الضريبى :', label_fmt)
        sheet3.merge_range('C2:E2', wiz.company_id.vat or '', bold)
        sheet3.merge_range('A3:B3', 'Month From :', label_fmt)
        sheet3.merge_range('C3:E3', to_date(wiz.date_from), date_fmt)
        sheet3.merge_range('A4:B4', 'Month End :', label_fmt)
        sheet3.merge_range('C4:E4', to_date(wiz.date_to), date_fmt)

        sheet3.merge_range('A6:G6', 'ضريبة المصروفات التشغيلية', table_header_fmt)

        # Table Headers
        sheet3.write(6, 0, 'Invoice No \nرقم الفاتورة', vat_sale_pu_header)
        sheet3.write(6, 1, 'نوع حركة', vat_sale_pu_header)
        sheet3.write(6, 2, 'رقم دفتر يومية', vat_sale_pu_header)
        sheet3.write(6, 3, 'Ref \nرقم فاتورة', vat_sale_pu_header)
        sheet3.write(6, 4, 'Date \nالتاريخ', vat_sale_pu_header)
        sheet3.write(6, 5, 'Customer name \nالعميل ', vat_sale_pu_header)
        sheet3.write(6, 6, 'Customer VAT Registration  \nالرقم الضريبي', vat_sale_pu_header)
        sheet3.write(6, 7, 'Amount exclusive of VAT \nالمبالغ الخاضعة للضريبة الأساسية', vat_sale_pu_header)
        sheet3.write(6, 8, 'VAT Amount \nقيمة الضريبة ', vat_sale_pu_header)
        sheet3.write(6, 9, 'Total \nإجمالي', vat_sale_pu_header)
        sheet3.write(6, 10, 'Remarks \nملاحظات', vat_sale_pu_header)
        sheet3.set_row(6, 30)

        # Get detailed purchase data
        detailed_purchase_data = get_detailed_purchase_data()

        row = 7
        total_amount_ex_vat = 0
        total_vat_amount = 0
        total_total = 0

        for data in detailed_purchase_data:
            total_amount_ex_vat += data['amount_ex_vat']
            total_vat_amount += data['vat_amount']
            total_total += data['total']

            sheet3.write(row, 0, data['invoice_no'], label_fmt)
            sheet3.write(row, 1, data['move_type'], label_fmt)
            sheet3.write(row, 2, data['journal_no'], label_fmt)
            sheet3.write(row, 3, data['ref'], label_fmt)
            sheet3.write(row, 4, data['date'], date_fmt)
            sheet3.write(row, 5, data['vendor_name'], label_fmt)
            sheet3.write(row, 6, data['vendor_vat'], label_fmt)
            sheet3.write(row, 7, data['amount_ex_vat'], vat_sale_pu_currency)
            sheet3.write(row, 8, data['vat_amount'], vat_sale_pu_currency)
            sheet3.write(row, 9, data['total'], vat_sale_pu_currency)
            sheet3.write(row, 10, data['remarks'], label_fmt)
            row += 1

        # Total row
        if row > 7:
            sheet3.merge_range(row, 0, row, 6, 'Total', vat_sale_pu_header)
            sheet3.write(row, 7, total_amount_ex_vat, vat_sale_pu_currency_total)
            sheet3.write(row, 8, total_vat_amount, vat_sale_pu_currency_total)
            sheet3.write(row, 9, total_total, vat_sale_pu_currency_total)
            sheet3.write(row, 10, '', vat_sale_pu_header)

        # --------------------------------------------------------

        workbook.close()
        output.seek(0)
        filename = f'TaxDetails_{wiz.date_from or ""}_to_{wiz.date_to or ""}.xlsx'
        return request.make_response(
            output.read(),
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', f'attachment; filename={filename}')
            ]
        )
