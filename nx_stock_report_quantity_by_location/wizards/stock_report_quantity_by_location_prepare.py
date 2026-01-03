# Copyright 2019-25 ForgeFlow, S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class StockReportByLocationPrepare(models.TransientModel):
    _name = "stock.report.quantity.by.location.prepare"
    _description = "Stock Report Quantity By Location Prepare"

    location_type = fields.Selection(
        selection=lambda self: self.env['stock.location']._fields['usage'].selection,
        string="Location Type",
        help="Filter locations by type",
    )
    location_ids = fields.Many2many(
        comodel_name="stock.location", string="Locations", required=False
    )
    availability = fields.Selection(
        selection=[("on_hand", "On Hand"), ("unreserved", "Unreserved")],
        default="on_hand",
        help="Unreserved is the Stock On Hand minus the reservations",
    )
    min_quantity = fields.Float(
        string="Min Quantity",
        default=0.0,
        help="Show only products with quantity greater than this threshold",
    )
    aggregate_by_location_type = fields.Boolean(
        string="Sum by Location Type",
        help="If a location type is selected, sum quantities for all locations of that type",
    )

    @api.onchange("location_type")
    def _onchange_location_type(self):
        self.location_ids = False

    def open(self):
        self.ensure_one()
        if not self.aggregate_by_location_type and not self.location_ids:
            raise ValidationError(_("Please select at least one location or enable 'Sum by Location Type'."))
        if self.aggregate_by_location_type and not self.location_type:
            raise ValidationError(_("Please select a location type when using 'Sum by Location Type'."))
        self._compute_stock_report_by_location()
        action = {
            "type": "ir.actions.act_window",
            "view_mode": "pivot,list",
            "name": _("Stock Report by Location"),
            "context": {
                "group_by_no_leaf": 1,
                "group_by": [],
                "display_default_code": True,
            },
            "res_model": "stock.report.quantity.by.location",
            "domain": [("wiz_id", "=", self.id)],
        }
        return action

    def _compute_stock_report_by_location(self):
        self.ensure_one()
        vals_list = []
        Product = self.env["product.product"]
        Quant = self.env["stock.quant"]

        def _add_line(product, qty_on_hand, qty_reserved, location_id=False):
            qty_unreserved = qty_on_hand - qty_reserved
            if self.availability == "on_hand":
                passes = qty_on_hand > self.min_quantity
            else:
                passes = qty_unreserved > self.min_quantity
            if not passes:
                return
            cost = product.standard_price or 0.0
            base_qty = qty_on_hand if self.availability == "on_hand" else qty_unreserved
            value = base_qty * cost
            vals_list.append(
                {
                    "product_id": product.id,
                    "product_name": product.name,
                    "product_category_id": product.categ_id.id,
                    "uom_id": product.uom_id.id,
                    "quantity_on_hand": qty_on_hand,
                    "quantity_reserved": qty_reserved,
                    "quantity_unreserved": qty_unreserved,
                    "location_id": location_id,
                    "wiz_id": self.id,
                    "default_code": product.default_code,
                    "barcode": product.barcode,
                    "cost": cost,
                    "value": value,
                }
            )

        if self.aggregate_by_location_type and self.location_type:
            # Sum for all locations of the selected type
            all_locs = self.env["stock.location"].search([("usage", "=", self.location_type)])
            if all_locs:
                quant_groups = Quant.read_group(
                    [("location_id", "child_of", all_locs.ids)],
                    ["quantity", "reserved_quantity", "product_id"],
                    ["product_id"],
                )
                mapping = {q["product_id"][0]: q for q in quant_groups if q.get("product_id")}
                products = Product.browse(list(mapping.keys()))
                for product in products:
                    q = mapping.get(product.id, {})
                    qty_on_hand = q.get("quantity", 0.0)
                    qty_reserved = q.get("reserved_quantity", 0.0)
                    _add_line(product, qty_on_hand, qty_reserved, location_id=False)
        else:
            # Per selected locations
            for loc in self.location_ids:
                quant_groups = Quant.read_group(
                    [("location_id", "child_of", [loc.id])],
                    ["quantity", "reserved_quantity", "product_id"],
                    ["product_id"],
                )
                mapping = {q["product_id"][0]: q for q in quant_groups if q.get("product_id")}
                # Keep the product domain consistent with previous behavior
                products = Product.search([("type", "=", "consu")])
                for product in products:
                    q = mapping.get(product.id, {})
                    qty_on_hand = q.get("quantity", 0.0)
                    qty_reserved = q.get("reserved_quantity", 0.0)
                    _add_line(product, qty_on_hand, qty_reserved, location_id=loc.id)

        self.env["stock.report.quantity.by.location"].create(vals_list)
