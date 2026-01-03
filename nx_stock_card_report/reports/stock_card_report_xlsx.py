# Copyright 2019 Ecosoft Co., Ltd. (http://ecosoft.co.th)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from odoo import models
from odoo.tools.translate import _

from odoo.addons.report_xlsx_helper.report.report_xlsx_format import (
    FORMATS,
    XLS_HEADERS,
)

_logger = logging.getLogger(__name__)


class ReportStockCardReportXlsx(models.AbstractModel):
    _name = "report.nx_stock_card_report.report_stock_card_report_xlsx"
    _description = "Stock Card Report XLSX"
    _inherit = "report.report_xlsx.abstract"

    def generate_xlsx_report(self, workbook, data, objects):
        self._define_formats(workbook)
        for product in objects.product_ids:
            for ws_params in self._get_ws_params(workbook, data, product, objects):
                ws_name = ws_params.get("ws_name")
                ws_name = self._check_ws_name(ws_name)
                ws = workbook.add_worksheet(ws_name)
                generate_ws_method = getattr(self, ws_params["generate_ws_method"])
                generate_ws_method(workbook, ws, ws_params, data, objects, product)

    def _get_ws_params(self, wb, data, product, objects):
        # Get the report language and set it in context
        report_lang = objects._get_report_lang()
        
        # Get translations with the correct language context  
        IrTranslation = self.env['ir.translation'].with_context(lang=report_lang)
        
        def translate(text):
            # Search for translation in the database
            translation = IrTranslation.search([
                ('type', '=', 'code'),
                ('name', '=', 'addons/nx_stock_card_report/reports/stock_card_report_xlsx.py'),
                ('src', '=', text),
                ('lang', '=', report_lang)
            ], limit=1)
            return translation.value if translation else text
        
        filter_template = {
            "1_date_from": {
                "header": {"value": translate("Date From")},
                "data": {
                    "value": self._render("date_from"),
                    "format": FORMATS["format_tcell_date_center"],
                },
            },
            "2_date_to": {
                "header": {"value": translate("Date To")},
                "data": {
                    "value": self._render("date_to"),
                    "format": FORMATS["format_tcell_date_center"],
                },
            },
        }
        initial_template = {
            "1_ref": {
                "data": {"value": translate("Initial"), "format": FORMATS["format_tcell_center"]},
                "colspan": 4,
            },
            "2_balance": {
                "data": {"value": self._render("balance"), "format": FORMATS["format_tcell_amount_right"]}
            },
        }
        # Dynamic numeric format applied to all numeric columns
        # Detect RTL language and adjust alignment
        report_lang = objects._get_report_lang()
        is_rtl = report_lang.startswith('ar')
        text_align = 'right' if is_rtl else 'left'
        num_align = 'left' if is_rtl else 'right'
        
        dyn_num_fmt = wb.add_format({'num_format': '[>=1]#,##0.00;[<=-1]-#,##0.00;#,##0.00#', 'align': num_align})
        text_fmt_left = wb.add_format({'align': text_align})
        
        stock_card_template = {
            "0_location": {
                "header": {"value": translate("Location")},
                "data": {"value": self._render("location_name"), "format": text_fmt_left},
                "width": 30,
            },
            "1_date": {
                "header": {"value": translate("Date")},
                "data": {
                    "value": self._render("date"),
                    "format": wb.add_format({'align': text_align, 'num_format': 'yyyy-mm-dd'}),
                },
                "width": 25,
            },
            "2_reference": {
                "header": {"value": translate("Reference")},
                "data": {
                    "value": self._render("reference"),
                    "format": text_fmt_left,
                },
                "width": 25,
            },
            "3_source": {
                "header": {"value": translate("Source")},
                "data": {"value": self._render("source"), "format": text_fmt_left},
                "width": 25,
            },
            "4_cost": {
                "header": {"value": translate("Cost")},
                "data": {"value": self._render("cost"), "format": dyn_num_fmt},
                "width": 18,
            },
            "5_input": {
                "header": {"value": translate("In")},
                "data": {"value": self._render("input"), 'format': dyn_num_fmt},
                "width": 25,
            },
            "6_output": {
                "header": {"value": translate("Out")},
                "data": {"value": self._render("output"), 'format': dyn_num_fmt},
                "width": 25,
            },
            "7_balance": {
                "header": {"value": translate("Balance")},
                "data": {"value": self._render("balance"), 'format': dyn_num_fmt},
                "width": 25,
            },
            "8_value": {
                "header": {"value": translate("Value")},
                "data": {"value": self._render("value"), 'format': dyn_num_fmt},
                "width": 25,
            },
        }
        next_index = 9
        if objects.show_purchase_price:
            stock_card_template[f"{next_index}_purchase_price"] = {
                "header": {"value": translate("Purchase Price")},
                "data": {"value": self._render("purchase_price"), "format": dyn_num_fmt},
                "width": 18,
            }
            next_index += 1
        if objects.show_sale_price:
            stock_card_template[f"{next_index}_sale_price"] = {
                "header": {"value": translate("Sales Price")},
                "data": {"value": self._render("sale_price"), "format": dyn_num_fmt},
                "width": 18,
            }

        # Ensure columns keep numeric order even when indexes exceed 9
        ordered_cols = [k for k in sorted(stock_card_template.keys(), key=lambda x: int(x.split('_')[0]))]
        ws_params = {
            "ws_name": product.name,
            "generate_ws_method": "_stock_card_report",
            "title": "{} - {}".format(translate("Stock Card"), product.name),
            "wanted_list_filter": [k for k in sorted(filter_template.keys())],
            "col_specs_filter": filter_template,
            "wanted_list_initial": [k for k in sorted(initial_template.keys())],
            "col_specs_initial": initial_template,
            "wanted_list": ordered_cols,
            "col_specs": stock_card_template,
            "is_rtl": is_rtl,
        }
        return [ws_params]

    def _stock_card_report(self, wb, ws, ws_params, data, objects, product):
        # Get the report language and create translate function
        report_lang = objects._get_report_lang()
        IrTranslation = self.env['ir.translation'].with_context(lang=report_lang)
        
        def translate(text):
            translation = IrTranslation.search([
                ('type', '=', 'code'),
                ('name', '=', 'addons/nx_stock_card_report/reports/stock_card_report_xlsx.py'),
                ('src', '=', text),
                ('lang', '=', report_lang)
            ], limit=1)
            return translation.value if translation else text
        
        ws.set_portrait()
        ws.fit_to_pages(1, 0)
        ws.set_header(XLS_HEADERS["xls_headers"]["standard"])
        ws.set_footer(XLS_HEADERS["xls_footers"]["standard"])
        
        # Set RTL direction if Arabic language
        if ws_params.get('is_rtl'):
            ws.right_to_left()
        
        self._set_column_width(ws, ws_params)
        # Company Header
        row_pos = 0
        company = self.env.company
        title_fmt = wb.add_format({
            'bold': True,
            'align': 'center',
            'valign': 'vcenter',
            'font_size': 16,
        })
        sub_fmt = wb.add_format({
            'align': 'center',
            'valign': 'vcenter',
            'font_size': 11,
        })
        ws.merge_range(row_pos, 0, row_pos, 8, company.name or '', title_fmt); row_pos += 1
        address_line = ' '.join(filter(None, [company.street or '', company.city or '']))
        ws.merge_range(row_pos, 0, row_pos, 8, address_line, sub_fmt); row_pos += 1
        ws.merge_range(row_pos, 0, row_pos, 8, company.phone or '', sub_fmt); row_pos += 1
        row_pos += 1

        # Title
        row_pos = self._write_ws_title(ws, row_pos, ws_params, True)
        
        # Filter Table (only once per product)
        row_pos = self._write_line(
            ws,
            row_pos,
            ws_params,
            col_specs_section="header",
            default_format=FORMATS["format_theader_blue_center"],
            col_specs="col_specs_filter",
            wanted_list="wanted_list_filter",
        )
        row_pos = self._write_line(
            ws,
            row_pos,
            ws_params,
            col_specs_section="data",
            render_space={
                "date_from": objects.date_from or "",
                "date_to": objects.date_to or "",
            },
            col_specs="col_specs_filter",
            wanted_list="wanted_list_filter",
        )
        row_pos += 1
        
        # Render a section per selected location
        for loc in objects.location_ids:
            # Compute child locations of current location
            child_locations = self.env["stock.location"].search([("id", "child_of", [loc.id])])
            # Stock Card Table (header)
            row_pos = self._write_line(
                ws,
                row_pos,
                ws_params,
                col_specs_section="header",
                default_format=FORMATS["format_theader_blue_center"],
            )
            # Do not freeze panes (per user request)
            # Initial balance for this location subtree
            balance = objects._get_initial(
                objects.results.filtered(
                    lambda l: l.product_id == product
                    and l.is_initial
                    and (l.location_id in child_locations or l.location_dest_id in child_locations)
                )
            )
            # Initial row aligned with table columns
            row_pos = self._write_line(
                ws,
                row_pos,
                ws_params,
                col_specs_section="data",
                render_space={
                    "location_name": loc.display_name or "",
                    "date": translate("Initial"),
                    "reference": "",
                    "source": "",
                    "cost": "",
                    "input": 0,
                    "output": 0,
                    "balance": balance,
                    "value": 0,
                    "purchase_price": objects.show_purchase_price and product.standard_price or "",
                    "sale_price": objects.show_sale_price and product.lst_price or "",
                },
                col_specs="col_specs",
                wanted_list="wanted_list",
            )
            # Lines for this location subtree
            product_lines = objects.results.filtered(
                lambda l: l.product_id == product
                and not l.is_initial
                and (l.location_id in child_locations or l.location_dest_id in child_locations)
            )
            total_in = total_out = total_value = 0
            total_qty_moved = 0
            weighted_cost_sum = 0
            for line in product_lines:
                balance += line.product_in - line.product_out
                line_value = balance * (line.move_cost or 0)
                total_in += line.product_in or 0
                total_out += line.product_out or 0
                total_value += line_value
                moved_qty = (line.product_in or 0) + (line.product_out or 0)
                total_qty_moved += moved_qty
                weighted_cost_sum += (line.move_cost or 0) * moved_qty
                row_pos = self._write_line(
                    ws,
                    row_pos,
                    ws_params,
                    col_specs_section="data",
                    render_space={
                        "location_name": "",
                        "date": line.date or "",
                        "reference": line.reference or "",
                        "source": line.picking_id.origin or "",
                        "cost": line.move_cost or 0,
                        "input": line.product_in or 0,
                        "output": line.product_out or 0,
                        "balance": balance,
                        "value": line_value,
                        "purchase_price": objects.show_purchase_price and product.standard_price or "",
                        "sale_price": objects.show_sale_price and product.lst_price or "",
                    },
                    default_format=FORMATS["format_tcell_amount_right"],
                )
                # keep location blank for all subsequent rows in this section
            
            # Totals row for this location (only if there are transaction lines)
            if product_lines:
                # Compute weighted average cost for totals row (Cost column)
                avg_cost = weighted_cost_sum / total_qty_moved if total_qty_moved else 0
                row_pos = self._write_line(
                    ws,
                    row_pos,
                    ws_params,
                    col_specs_section="data",
                    render_space={
                        "location_name": translate("Total"),
                        "date": "",
                        "reference": "",
                        "source": "",
                        "cost": avg_cost,
                        "input": total_in,
                        "output": total_out,
                        "balance": balance,
                        "value": total_value,
                        "purchase_price": objects.show_purchase_price and "" or "",
                        "sale_price": objects.show_sale_price and "" or "",
                    },
                )
                # Overwrite the just-written row with bold/highlight formats, preserving values
                totals_row = row_pos - 1
                # Detect RTL for alignment
                is_rtl = ws_params.get('is_rtl', False)
                text_align = 'right' if is_rtl else 'left'
                num_align = 'left' if is_rtl else 'right'
                
                totals_num_fmt = wb.add_format({
                    'bold': True,
                    'bg_color': '#E6E6FA',
                    'border': 1,
                    'align': num_align,
                    'num_format': '[>=1]#,##0.00;[<=-1]-#,##0.00;#,##0.00#'
                })
                totals_text_fmt = wb.add_format({
                    'bold': True,
                    'bg_color': '#E6E6FA',
                    'border': 1,
                    'align': text_align
                })
                # Write 'Total' in location column and blanks for non-numeric columns
                ws.write(totals_row, 0, translate("Total"), totals_text_fmt)
                for col in [1, 2, 3]:
                    ws.write(totals_row, col, '', totals_text_fmt)
                # Cost column (index 4) already written; rewrite with number format
                ws.write(totals_row, 4, avg_cost, totals_num_fmt)
                ws.write(totals_row, 5, total_in, totals_num_fmt)
                ws.write(totals_row, 6, total_out, totals_num_fmt)
                ws.write(totals_row, 7, balance, totals_num_fmt)
                ws.write(totals_row, 8, total_value, totals_num_fmt)
                # Clear any optional price columns on total row
                current_col_count = 9 + (1 if objects.show_purchase_price else 0) + (1 if objects.show_sale_price else 0)
                for opt_col in range(9, current_col_count):
                    ws.write(totals_row, opt_col, '', totals_text_fmt)
            
            # Add separator line between location tables
            separator_format = wb.add_format({
                'bg_color': '#D3D3D3',  # Light gray background
                'border': 0,
            })
            current_col_count = 9 + (1 if objects.show_purchase_price else 0) + (1 if objects.show_sale_price else 0)
            for col in range(current_col_count):
                ws.write(row_pos, col, '', separator_format)
            row_pos += 1
