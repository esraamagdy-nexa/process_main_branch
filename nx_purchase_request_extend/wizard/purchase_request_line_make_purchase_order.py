from datetime import datetime

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import get_lang
from odoo.addons.purchase_request.wizard.purchase_request_line_make_purchase_order import \
    PurchaseRequestLineMakePurchaseOrder as PRLMPO


class PurchaseRequestLineMakePurchaseOrder(models.TransientModel):
    _inherit = "purchase.request.line.make.purchase.order"

    @api.model
    def _default_rfq_picking_type(self):
        type_obj = self.env["stock.picking.type"]
        company_id = self.env.context.get("company_id") or self.env.company.id
        types = type_obj.search(
            [("code", "=", "incoming"), ("warehouse_id.company_id", "=", company_id)]
        )
        if not types:
            types = type_obj.search(
                [("code", "=", "incoming"), ("warehouse_id", "=", False)]
            )
        return types[:1]

    @api.model
    def _default_transfer_picking_type(self):
        type_obj = self.env["stock.picking.type"]
        company_id = self.env.context.get("company_id") or self.env.company.id
        types = type_obj.search(
            [("code", "=", "internal"), ("warehouse_id.company_id", "=", company_id)]
        )
        if not types:
            types = type_obj.search(
                [("code", "=", "incoming"), ("warehouse_id", "=", False)]
            )
        return types[:1]

    create_rfq = fields.Boolean(
        string=_("Create RFQ?"),
        default=True,
        # compute="_compute_create_rfq",
        help=_("If true it will create RFQ, if not it will create Internal Transfer"),
    )

    update_existing_rfq = fields.Boolean(string="Existing RFQ To Update:", default=False)

    rfq_picking_type_id = fields.Many2one(
        comodel_name="stock.picking.type",
        string=_("RFQ Picking type"),
        help=_("Choose A picking Type for the RFQ"),
        default=_default_rfq_picking_type,
    )
    transfer_picking_type_id = fields.Many2one(
        comodel_name="stock.picking.type",
        string=_("Internal Transfer Picking type"),
        help=_("Choose A picking Type for the Transfer"),
        default=_default_transfer_picking_type,
    )
    show_error = fields.Boolean()
    error_message = fields.Char()
    supplier_id = fields.Many2one(
        required=False,
    )

    @api.depends("item_ids")
    def _compute_create_rfq(self):
        for rec in self:
            for product in rec.item_ids:
                available_qty = (
                    self.env["stock.quant"]
                    .search(
                        [
                            ("product_id", "=", product.product_id.id),
                            (
                                "location_id",
                                "=",
                                self.transfer_picking_type_id.default_location_src_id.id,
                            ),
                        ]
                    )
                    .available_quantity
                )
                if available_qty < product.product_qty:
                    result = True
                else:
                    result = False
            rec.create_rfq = result

    @api.onchange("create_rfq", "transfer_picking_type_id", "rfq_picking_type_id")
    def check_qty(self):
        self.show_error = False
        self.error_message = ""

        errors = []
        for product in self.item_ids:
            if not self.create_rfq:
                available_qty = self.env['stock.quant']._get_available_quantity(
                    product.product_id,
                    self.transfer_picking_type_id.default_location_src_id
                )
                if available_qty < product.product_qty:
                    errors.append(
                        _("Product '%s': Available quantity (%.2f) is less than required (%.2f). Please consider creating RFQ.")
                        % (product.product_id.display_name, available_qty, product.product_qty)
                    )
            else:
                available_qty = self.env['stock.quant']._get_available_quantity(
                    product.product_id,
                    self.rfq_picking_type_id.default_location_src_id
                )
                if available_qty > product.product_qty:
                    errors.append(
                        _("Product '%s': Surplus quantity available (%.2f) exceeds required (%.2f). Please consider creating transfer.")
                        % (product.product_id.display_name, available_qty, product.product_qty)
                    )
        if errors:
            self.show_error = True
            self.error_message = "\n".join(errors)

    def _prepare_purchase_order(self, picking_type, group_id, company, origin):
        res = super()._prepare_purchase_order(picking_type, group_id, company, origin)

        if self.item_ids:
            purchase_requests = self.item_ids.mapped('request_id')
            if purchase_requests and purchase_requests[0].project_id:
                res['project_id'] = purchase_requests[0].project_id.id

            if purchase_requests and purchase_requests[0].buyer_id:
                res['user_id'] = purchase_requests[0].buyer_id.id

            pr_names = list(set(self.item_ids.mapped("request_id.name")))
            if pr_names:
                res['origin'] = ", ".join(sorted(pr_names))

        return res

    def make_purchase_order(self):
        res = []
        user_tz = pytz.timezone(self.env.user.tz or "UTC")
        parent_pr = self.item_ids.mapped("request_id")
        if self.create_rfq:
            purchase_obj = self.env["purchase.order"]
            po_line_obj = self.env["purchase.order.line"]
            pr_line_obj = self.env["purchase.request.line"]
            purchase = False

            for item in self.item_ids:
                line = item.line_id
                if item.product_qty <= 0.0:
                    raise UserError(_("Enter a positive quantity."))
                if self.purchase_order_id:
                    purchase = self.purchase_order_id
                if not purchase:
                    po_data = self._prepare_purchase_order(
                        self.rfq_picking_type_id,
                        line.request_id.group_id,
                        line.company_id,
                        line.origin,
                    )
                    purchase = purchase_obj.create(po_data)

                # Look for any other PO line in the selected PO with same
                # product and UoM to sum quantities instead of creating a new
                # po line
                domain = self._get_order_line_search_domain(purchase, item)
                available_po_lines = po_line_obj.search(domain)
                new_pr_line = True
                # If Unit of Measure is not set, update from wizard.
                if not line.product_uom_id:
                    line.product_uom_id = item.product_uom_id
                # Allocation UoM has to be the same as PR line UoM
                alloc_uom = line.product_uom_id
                wizard_uom = item.product_uom_id
                if available_po_lines and not item.keep_description:
                    new_pr_line = False
                    po_line = available_po_lines[0]
                    po_line.purchase_request_lines = [(4, line.id)]
                    po_line.move_dest_ids |= line.move_dest_ids
                    po_line_product_uom_qty = po_line.product_uom._compute_quantity(
                        po_line.product_uom_qty, alloc_uom
                    )
                    wizard_product_uom_qty = wizard_uom._compute_quantity(
                        item.product_qty, alloc_uom
                    )
                    all_qty = min(po_line_product_uom_qty, wizard_product_uom_qty)
                    self.create_allocation(po_line, line, all_qty, alloc_uom)
                else:
                    po_line_data = self._prepare_purchase_order_line(purchase, item)
                    if item.keep_description:
                        po_line_data["name"] = item.name
                    po_line = po_line_obj.create(po_line_data)
                    po_line_product_uom_qty = po_line.product_uom._compute_quantity(
                        po_line.product_uom_qty, alloc_uom
                    )
                    wizard_product_uom_qty = wizard_uom._compute_quantity(
                        item.product_qty, alloc_uom
                    )
                    all_qty = min(po_line_product_uom_qty, wizard_product_uom_qty)
                    self.create_allocation(po_line, line, all_qty, alloc_uom)
                # TODO: Check propagate_uom compatibility:
                new_qty = pr_line_obj._calc_new_qty(
                    line, po_line=po_line, new_pr_line=new_pr_line
                )
                po_line.product_qty = new_qty
                # The quantity update triggers a compute method that alters the
                # unit price (which is what we want, to honor graduate pricing)
                # but also the scheduled date which is what we don't want.
                date_required = item.line_id.date_required
                # we enforce to save the datetime value in the current tz of the user
                po_line.date_planned = (
                    user_tz.localize(
                        datetime(
                            date_required.year, date_required.month, date_required.day
                        )
                    )
                    .astimezone(pytz.utc)
                    .replace(tzinfo=None)
                )
                res.append(purchase.id)

            mark_done = [pr.button_done() for pr in parent_pr]  # noqa
            return {
                "domain": [("id", "in", res)],
                "name": _("RFQ"),
                "view_mode": "list,form",
                "res_model": "purchase.order",
                "view_id": False,
                "context": False,
                "type": "ir.actions.act_window",
            }
        else:
            context = {"restricted_picking_type_code": "internal"}
            picking_object = self.env["stock.picking"]
            lines = []
            for item in self.item_ids:
                line = item.line_id
                if item.product_qty <= 0.0:
                    raise UserError(_("Enter a positive quantity."))
                lines.append(
                    (
                        0,
                        0,
                        {
                            "product_id": item.product_id.id,
                            "product_uom_qty": item.product_qty,
                            "product_uom": item.product_uom_id.id,
                            "location_id": self.transfer_picking_type_id.default_location_src_id.id,
                            "location_dest_id": self.transfer_picking_type_id.default_location_dest_id.id,
                            "name": "",
                        },
                    )
                )
            transfer = picking_object.with_context(context).create(
                {
                    "move_ids_without_package": lines,
                    "picking_type_id": self.transfer_picking_type_id.id,
                    "location_id": self.transfer_picking_type_id.default_location_src_id.id,
                    "location_dest_id": self.transfer_picking_type_id.default_location_dest_id.id,
                }
            )
            res.append(transfer.id)
            mark_done = [pr.button_done() for pr in parent_pr]  # noqa
            return {
                "domain": [("id", "in", res)],
                "name": _("Internal Transfer"),
                "view_mode": "list,form",
                "res_model": "stock.picking",
                "view_id": False,
                "context": False,
                "type": "ir.actions.act_window",
            }

    @api.model
    def _check_valid_request_line(self, request_line_ids):
        picking_type = False
        company_id = False

        for line in self.env["purchase.request.line"].browse(request_line_ids):
            if line.request_id.state == "done":
                raise UserError(_("The purchase has already been completed."))
            if line.request_id.state not in ["approved", "in_progress"]:
                raise UserError(
                    _("Purchase Request %s is not approved or in progress")
                    % line.request_id.name
                )

            if line.purchase_state:
                raise UserError(_("The purchase has already been created for this line."))

            if line.purchase_state == "done":
                raise UserError(_("The purchase has already been completed."))

            line_company_id = line.company_id and line.company_id.id or False
            if company_id is not False and line_company_id != company_id:
                raise UserError(_("You have to select lines from the same company."))
            else:
                company_id = line_company_id

            line_picking_type = line.request_id.picking_type_id or False
            if not line_picking_type:
                raise UserError(_("You have to enter a Picking Type."))
            if picking_type is not False and line_picking_type != picking_type:
                raise UserError(
                    _("You have to select lines from the same Picking Type.")
                )
            else:
                picking_type = line_picking_type

    PRLMPO._check_valid_request_line = _check_valid_request_line
