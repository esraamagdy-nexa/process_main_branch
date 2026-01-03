from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    rental_days = fields.Integer(string='Number of Days', compute='_compute_rental_days', store=True, readonly=True,
                                 tracking=True)
    returned_qty = fields.Float(string='Returned Quantity', compute='_compute_returned_qty', store=True, copy=False)

    # Calculate rental days from billing dates
    @api.depends('order_id.billing_start_date', 'order_id.rental_end_date', 'order_id.is_lease_agreement')
    def _compute_rental_days(self):
        for line in self:
            if line.order_id.is_lease_agreement and line.order_id.billing_start_date and line.order_id.rental_end_date:
                delta = line.order_id.rental_end_date - line.order_id.billing_start_date
                line.rental_days = delta.days + 1
            else:
                line.rental_days = 0

    # Validate rental days are within acceptable range
    @api.constrains('rental_days', 'order_id')
    def _check_rental_days(self):
        for line in self:
            if not line.order_id.is_lease_agreement:
                continue

            # if line.rental_days <= 0:
            #     raise ValidationError(
            #         _("Number of days must be greater than 0 for lease agreements.\nProduct: %s") % line.product_id.name)
            if line.order_id.rental_end_date and line.order_id.billing_start_date:
                contract_days = (line.order_id.rental_end_date - line.order_id.billing_start_date).days + 1
                if line.rental_days > contract_days:
                    raise ValidationError(
                        _("Rental days (%s) cannot exceed contract duration (%s days).\nProduct: %s") % (
                            line.rental_days, contract_days, line.product_id.name))

    # Calculate total returned quantity
    @api.depends('move_ids.quantity', 'move_ids.state', 'move_ids.location_id', 'move_ids.location_dest_id')
    def _compute_returned_qty(self):
        for line in self:
            returned = 0.0
            for move in line.move_ids.filtered(lambda m: m.state == 'done'):
                if move.location_id.usage == 'internal' and move.location_dest_id.usage != 'internal':
                    returned += move.quantity
            line.returned_qty = returned

    # Calculate line totals, handling rental cost for lease agreements
    @api.depends('product_qty', 'price_unit', 'taxes_id', 'discount', 'rental_days', 'order_id.is_lease_agreement')
    def _compute_amount(self):
        super()._compute_amount()
        for line in self.filtered(lambda l: l.order_id.is_lease_agreement and l.rental_days > 0):
            # Get base line with rental cost calculation
            base_line = line._prepare_base_line_for_taxes_computation()
            self.env['account.tax']._add_tax_details_in_base_line(base_line, line.company_id)
            line.price_subtotal = base_line['tax_details']['raw_total_excluded_currency']
            line.price_total = base_line['tax_details']['raw_total_included_currency']
            line.price_tax = line.price_total - line.price_subtotal

    # Prepare data for tax calculation, handling rental cost
    def _prepare_base_line_for_taxes_computation(self):
        self.ensure_one()
        if self.order_id.is_lease_agreement and self.rental_days > 0:
            # Calculate total rental cost
            rental_cost = self.rental_days * self.price_unit

            return self.env['account.tax']._prepare_base_line_for_taxes_computation(
                self,
                tax_ids=self.taxes_id,
                price_unit=rental_cost,
                quantity=self.product_qty,
                partner_id=self.order_id.partner_id,
                currency_id=self.order_id.currency_id or self.order_id.company_id.currency_id,
                rate=self.order_id.currency_rate,
            )
        else:
            return super()._prepare_base_line_for_taxes_computation()

    # Onchange when quantity, days, or unit price changes
    @api.onchange('rental_days', 'price_unit', 'product_qty')
    def _onchange_rental_calculation(self):
        if self.order_id.is_lease_agreement and self.rental_days > 0:
            self._compute_amount()

    # Get receipt moves grouped by date
    def _get_receipts_by_date(self, period_end):
        self.ensure_one()
        receipts = {}

        for move in self.move_ids.filtered(lambda m: m.state == 'done' and m.picking_id.custom_date):
            # Receipt move from vendor to warehouse
            if move.location_id.usage != 'internal' and move.location_dest_id.usage == 'internal':
                receipt_date = move.picking_id.custom_date
                if receipt_date <= period_end:
                    # Group quantities by same receipt date
                    receipts.setdefault(receipt_date, 0.0)
                    receipts[receipt_date] += move.quantity

        return receipts

    # Get all return moves within a billing period
    def _get_return_moves_in_period(self, period_start, period_end):
        self.ensure_one()
        return_moves = []
        # Find all completed return moves in this period
        for move in self.move_ids.filtered(lambda m: m.state == 'done'):
            # Return move from warehouse back to vendor
            if move.location_id.usage == 'internal' and move.location_dest_id.usage != 'internal':
                if move.picking_id and move.picking_id.custom_date:
                    move_date = move.picking_id.custom_date
                    # Check if return occurred during billing period
                    if period_start <= move_date <= period_end:
                        # Get original receipt date from the returned move
                        receipt_date = None
                        if move.origin_returned_move_id and move.origin_returned_move_id.picking_id:
                            receipt_date = move.origin_returned_move_id.picking_id.custom_date

                        return_moves.append({
                            'quantity': move.quantity,
                            'date': move_date,
                            'move': move,
                            'receipt_date': receipt_date
                        })
        return sorted(return_moves, key=lambda x: x['date'])

    # Create vendor bill line data for a rental period
    def _prepare_bill_line(self, quantity, days, period_start, period_end):
        self.ensure_one()

        # Create description with rental details
        description = _("Unit Price = %s days × %s/Price (%s to %s)") % (
            days,
            self.price_unit,
            period_start,
            period_end
        )

        # Return bill line values
        return (0, 0, {
            'product_id': self.product_id.id,
            'name': description,
            'quantity': quantity,
            'price_unit': self.price_unit * days,
            'product_uom_id': self.product_uom.id,
            'purchase_line_id': self.id,
            'rental_days': days,
            'rental_unit_price': self.price_unit,
        })
