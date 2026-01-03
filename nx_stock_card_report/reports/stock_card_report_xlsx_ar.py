# Copyright 2019 Ecosoft Co., Ltd. (http://ecosoft.co.th)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

from odoo import models

from odoo.addons.report_xlsx_helper.report.report_xlsx_format import (
    FORMATS,
    XLS_HEADERS,
)

_logger = logging.getLogger(__name__)


class ReportStockCardReportXlsxArabic(models.AbstractModel):
    _name = "report.nx_stock_card_report.report_stock_card_report_xlsx_ar"
    _description = "Stock Card Report XLSX - Arabic"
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
        filter_template = {
            "1_date_from": {
                "header": {"value": "تاريخ البداية"},
                "data": {
                    "value": self._render("date_from"),
                    "format": FORMATS["format_tcell_date_center"],
                },
            },
            "2_date_to": {
                "header": {"value": "تاريخ النهاية"},
                "data": {
                    "value": self._render("date_to"),
                    "format": FORMATS["format_tcell_date_center"],
                },
            },
        }
        initial_template = {
            "1_ref": {
                "data": {"value": "الرصيد الإفتتاحي", "format": FORMATS["format_tcell_center"]},
                "colspan": 4,
            },
            "2_balance": {
                "data": {"value": self._render("balance"), "format": FORMATS["format_tcell_amount_right"]}
            },
        }
        
        # Right-to-left alignment for Arabic
        text_align = 'right'
        num_align = 'left'
        
        dyn_num_fmt = wb.add_format({'num_format': '[>=1]#,##0.00;[<=-1]-#,##0.00;#,##0.00#', 'align': num_align})
        text_fmt_right = wb.add_format({'align': text_align})
        
        stock_card_template = {
            "0_location": {
                "header": {"value": "الموقع"},
                "data": {"value": self._render("location_name"), "format": text_fmt_right},
                "width": 30,
            },
            "1_date": {
                "header": {"value": "التاريخ"},
                "data": {
                    "value": self._render("date"),
                    "format": wb.add_format({'align': text_align, 'num_format': 'yyyy-mm-dd'}),
                },
                "width": 25,
            },
            "2_reference": {
                "header": {"value": "المرجع"},
                "data": {
                    "value": self._render("reference"),
                    "format": text_fmt_right,
                },
                "width": 25,
            },
            "3_source": {
                "header": {"value": "المصدر"},
                "data": {"value": self._render("source"), "format": text_fmt_right},
                "width": 25,
            },
            "4_cost": {
                "header": {"value": "التكلفة"},
                "data": {"value": self._render("cost"), "format": dyn_num_fmt},
                "width": 18,
            },
            "5_input": {
                "header": {"value": "وارد"},
                "data": {"value": self._render("input"), 'format': dyn_num_fmt},
                "width": 25,
            },
            "6_output": {
                "header": {"value": "صادر"},
                "data": {"value": self._render("output"), 'format': dyn_num_fmt},
                "width": 25,
            },
            "7_balance": {
                "header": {"value": "الرصيد"},
                "data": {"value": self._render("balance"), 'format': dyn_num_fmt},
                "width": 25,
            },
            "8_value": {
                "header": {"value": "القيمة"},
                "data": {"value": self._render("value"), 'format': dyn_num_fmt},
                "width": 25,
            },
        }
        next_index = 9
        if objects.show_purchase_price:
            stock_card_template[f"{next_index}_purchase_price"] = {
                "header": {"value": "سعر الشراء"},
                "data": {"value": self._render("purchase_price"), "format": dyn_num_fmt},
                "width": 18,
            }
            next_index += 1
        if objects.show_sale_price:
            stock_card_template[f"{next_index}_sale_price"] = {
                "header": {"value": "سعر البيع"},
                "data": {"value": self._render("sale_price"), "format": dyn_num_fmt},
                "width": 18,
            }

        ordered_cols = [k for k in sorted(stock_card_template.keys(), key=lambda x: int(x.split('_')[0]))]
        ws_params = {
            "ws_name": product.name,
            "generate_ws_method": "_stock_card_report",
            "title": "{} - {}".format("كرت الصنف", product.name),
            "wanted_list_filter": [k for k in sorted(filter_template.keys())],
            "col_specs_filter": filter_template,
            "wanted_list_initial": [k for k in sorted(initial_template.keys())],
            "col_specs_initial": initial_template,
            "wanted_list": ordered_cols,
            "col_specs": stock_card_template,
            "is_rtl": True,
        }
        return [ws_params]

    def _stock_card_report(self, wb, ws, ws_params, data, objects, product):
        ws.set_portrait()
        ws.fit_to_pages(1, 0)
        ws.set_header(XLS_HEADERS["xls_headers"]["standard"])
        ws.set_footer(XLS_HEADERS["xls_footers"]["standard"])
        
        # Set RTL direction for Arabic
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
        
        # Filter Table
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
            child_locations = self.env["stock.location"].search([("id", "child_of", [loc.id])])
            # Stock Card Table (header)
            row_pos = self._write_line(
                ws,
                row_pos,
                ws_params,
                col_specs_section="header",
                default_format=FORMATS["format_theader_blue_center"],
            )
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
                    "date": "الرصيد الإفتتاحي",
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
            
            # Totals row for this location
            if product_lines:
                avg_cost = weighted_cost_sum / total_qty_moved if total_qty_moved else 0
                row_pos = self._write_line(
                    ws,
                    row_pos,
                    ws_params,
                    col_specs_section="data",
                    render_space={
                        "location_name": "الإجمالي",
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
                # Overwrite the just-written row with bold/highlight formats
                totals_row = row_pos - 1
                text_align = 'right'
                num_align = 'left'
                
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
                # Write 'Total' in location column
                ws.write(totals_row, 0, "الإجمالي", totals_text_fmt)
                for col in [1, 2, 3]:
                    ws.write(totals_row, col, '', totals_text_fmt)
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
                'bg_color': '#D3D3D3',
                'border': 0,
            })
            current_col_count = 9 + (1 if objects.show_purchase_price else 0) + (1 if objects.show_sale_price else 0)
            for col in range(current_col_count):
                ws.write(row_pos, col, '', separator_format)
            row_pos += 1

