# Copyright 2019 Ecosoft Co., Ltd. (http://ecosoft.co.th)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.tools.safe_eval import safe_eval


class StockCardReportWizard(models.TransientModel):
    _name = "stock.card.report.wizard"
    _description = "Stock Card Report Wizard"

    date_range_id = fields.Many2one(comodel_name="date.range", string="Period")
    date_from = fields.Date(string="Start Date")
    date_to = fields.Date(string="End Date")
    location_type = fields.Selection(
        selection=lambda self: self.env['stock.location']._fields['usage'].selection,
        string="Location Type",
        help="Filter locations by type",
    )
    location_ids = fields.Many2many(
        comodel_name="stock.location", string="Locations", required=True
    )
    product_ids = fields.Many2many(
        comodel_name="product.product", string="Products", required=True
    )
    show_purchase_price = fields.Boolean(string="Show Purchase Price", default=False)
    show_sale_price = fields.Boolean(string="Show Sales Price", default=False)

    @api.onchange("date_range_id")
    def _onchange_date_range_id(self):
        self.date_from = self.date_range_id.date_start
        self.date_to = self.date_range_id.date_end

    @api.onchange("location_type")
    def _onchange_location_type(self):
        self.location_ids = False

    def button_export_html(self):
        self.ensure_one()
        action = self.env.ref("nx_stock_card_report.action_report_stock_card_report_html")
        vals = action.sudo().read()[0]
        context = vals.get("context", {})
        if context:
            context = safe_eval(context)
        model = self.env["report.stock.card.report"]
        report = model.create(self._prepare_stock_card_report())
        context["active_id"] = report.id
        context["active_ids"] = report.ids
        vals["context"] = context
        return vals

    def button_export_pdf(self):
        self.ensure_one()
        report_type = "qweb-pdf"
        return self._export(report_type)

    def button_export_xlsx(self):
        self.ensure_one()
        report_type = "xlsx"
        return self._export(report_type)

    def button_export_xlsx_english(self):
        """Export XLSX report in English"""
        self.ensure_one()
        return self._export_with_template('xlsx_en')

    def button_export_xlsx_arabic(self):
        """Export XLSX report in Arabic"""
        self.ensure_one()
        return self._export_with_template('xlsx_ar')

    def _prepare_stock_card_report(self):
        self.ensure_one()
        return {
            "date_from": self.date_from,
            "date_to": self.date_to or fields.Date.context_today(self),
            "product_ids": [(6, 0, self.product_ids.ids)],
            "location_ids": [(6, 0, self.location_ids.ids)],
            "show_purchase_price": self.show_purchase_price,
            "show_sale_price": self.show_sale_price,
        }

    def _export(self, report_type, lang=None):
        """
        Export report with optional language override
        :param report_type: Type of report ('xlsx', 'qweb-pdf')
        :param lang: Language code (e.g., 'en_US', 'ar_001'). If None, uses current user's language
        """
        model = self.env["report.stock.card.report"]
        if lang:
            model = model.with_context(lang=lang)
        report = model.create(self._prepare_stock_card_report())
        return report.print_report(report_type)

    def _export_with_template(self, template_type):
        """
        Export report using a specific template
        :param template_type: Template type ('xlsx_en' for English, 'xlsx_ar' for Arabic)
        """
        model = self.env["report.stock.card.report"]
        report = model.create(self._prepare_stock_card_report())
        
        # Get the appropriate report action based on template type
        if template_type == 'xlsx_en':
            action = self.env.ref("nx_stock_card_report.action_stock_card_report_xlsx_en")
        elif template_type == 'xlsx_ar':
            action = self.env.ref("nx_stock_card_report.action_stock_card_report_xlsx_ar")
        else:
            raise ValueError(f"Unknown template type: {template_type}")
        
        return action.report_action(report, config=False)
