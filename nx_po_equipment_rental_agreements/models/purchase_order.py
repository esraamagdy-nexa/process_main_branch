from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import timedelta
import logging
from dateutil.relativedelta import relativedelta

_logger = logging.getLogger(__name__)


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    is_lease_agreement = fields.Boolean(string='Is Lease Agreement', related='order_type.is_lease_agreement',
                                        store=True, readonly=True)
    billing_frequency = fields.Selection([
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('semi_annually', 'Semi-Annually'),
        ('annually', 'Annually'),
    ], string='Billing Frequency', tracking=True)
    billing_start_date = fields.Date(string='Billing Start Date', tracking=True)
    rental_end_date = fields.Date(string='Rental End Date', tracking=True)
    # allow_partial_returns = fields.Boolean(string='Allow Partial Returns', default=True)
    next_bill_date = fields.Date(string='Next Bill Date', compute='_compute_next_bill_date', store=True, copy=False)
    last_bill_date = fields.Date(string='Last Bill Date', copy=False)
    bills_created = fields.Integer(string='Bills Created', compute='_compute_bills_created', store=True, copy=False)
    rental_bill_status = fields.Selection([
        ('pending', 'Pending Billing'),
        ('nothing_to_bill', 'Nothing to Bill'),
        ('completed', 'Completed')
    ], string='Rental Bill Status', compute='_compute_rental_bill_status', store=True, copy=False)
    average_monthly_amount = fields.Monetary(string='Average Monthly Payment',
                                             compute='_compute_average_monthly_amount', store=True,
                                             currency_field='currency_id')
    actual_billing_start_date = fields.Date(string='Actual First Bill Start Date',
                                            compute='_compute_actual_billing_start_date', store=True, copy=False)
    invoice_status = fields.Selection(selection_add=[('rental', 'Rental')])

    @api.depends('state', 'order_line.qty_to_invoice', 'is_lease_agreement')
    def _get_invoiced(self):
        super(PurchaseOrder, self)._get_invoiced()

        # Update invoice_status for lease agreements
        for order in self.filtered(lambda o: o.is_lease_agreement):
            order.invoice_status = 'rental'

    # Compute Posted bills
    @api.depends('invoice_ids', 'invoice_ids.state')
    def _compute_bills_created(self):
        for order in self:
            if order.is_lease_agreement:
                posted_bills = order.invoice_ids.filtered(
                    lambda inv: inv.move_type == 'in_invoice' and inv.state == 'posted'
                )
                order.bills_created = len(posted_bills)
            else:
                order.bills_created = 0

    # Compute last bill date from the last posted bill period end
    @api.depends('invoice_ids', 'invoice_ids.state', 'invoice_ids.rental_period_end')
    def _compute_last_bill_date(self):
        for order in self:
            if not order.is_lease_agreement:
                order.last_bill_date = False
                continue

            # Find the last posted bill
            posted_bills = order.invoice_ids.filtered(
                lambda inv: inv.move_type == 'in_invoice' and inv.state == 'posted').sorted(
                lambda inv: (inv.invoice_date, inv.id), reverse=True)
            if posted_bills:
                order.last_bill_date = posted_bills[0].rental_period_end
            else:
                order.last_bill_date = False

    @api.depends('amount_total', 'billing_start_date', 'rental_end_date', 'is_lease_agreement')
    def _compute_average_monthly_amount(self):
        for order in self:
            if order.is_lease_agreement and order.billing_start_date and order.rental_end_date:
                total_days = (order.rental_end_date - order.billing_start_date).days + 1
                total_months = total_days / 30.0
                order.average_monthly_amount = order.amount_total / total_months if total_months > 0 else 0.0
            else:
                order.average_monthly_amount = 0.0

    @api.depends('billing_start_date', 'picking_ids.custom_date', 'picking_ids.state')
    def _compute_actual_billing_start_date(self):
        for record in self:
            if not record.is_lease_agreement or not record.billing_start_date:
                record.actual_billing_start_date = False
                continue

            # Use custom_date from completed pickings
            receipt_dates = record.picking_ids.filtered(lambda p: p.state == 'done' and p.custom_date).mapped(
                'custom_date')

            if receipt_dates:
                earliest_receipt = min(receipt_dates)
                # Use the receipt date
                record.actual_billing_start_date = earliest_receipt
            else:
                # No receipts yet, no actual billing start date
                record.actual_billing_start_date = False

    # Validate that required fields are set for lease agreements
    @api.constrains('order_type', 'billing_frequency', 'billing_start_date', 'rental_end_date')
    def _check_lease_agreement_fields(self):
        for record in self:
            if not record.is_lease_agreement:
                continue
            if not record.billing_frequency:
                raise ValidationError(_("Billing frequency is required for lease agreements."))
            if not record.billing_start_date:
                raise ValidationError(_("Billing start date is required for lease agreements."))
            # if record.billing_start_date < fields.Date.today():
            #     raise ValidationError(_("Billing start date cannot be in the past."))
            if record.rental_end_date and record.rental_end_date < record.billing_start_date:
                raise ValidationError(_("Rental end date cannot be before billing start date."))

    # Calculate the next billing period end date based on frequency
    def _get_next_period_end(self, current_end_date, frequency):
        if frequency == 'monthly':
            return (current_end_date + relativedelta(months=1, day=31))
        elif frequency == 'quarterly':
            return (current_end_date + relativedelta(months=3, day=31))
        elif frequency == 'semi_annually':
            return (current_end_date + relativedelta(months=6, day=31))
        elif frequency == 'annually':
            return (current_end_date + relativedelta(years=1, day=31))
        return current_end_date

    # Calculate when the next bill should be created based on billing_frequency
    @api.depends('actual_billing_start_date', 'billing_frequency', 'last_bill_date', 'rental_end_date', 'invoice_ids',
                 'invoice_ids.state')
    def _compute_next_bill_date(self):
        for order in self:
            # Skip non lease orders or orders without billing start date
            if not order.is_lease_agreement or not order.actual_billing_start_date:
                order.next_bill_date = False
                continue

            if order.rental_end_date and fields.Date.today() > order.rental_end_date:
                order.next_bill_date = False
                continue

            # Recompute last_bill_date
            order._compute_last_bill_date()

            if not order.last_bill_date:
                # Use the billing start date at first bill - end of the start month
                order.next_bill_date = order.actual_billing_start_date + relativedelta(day=31)
            else:
                # Check if there are remaining days to bill
                next_period_start = order.last_bill_date + timedelta(days=1)
                # If rental has ended and no remaining days, no next bill
                if order.rental_end_date and next_period_start > order.rental_end_date:
                    order.next_bill_date = False
                    continue

                # Calculate next regular billing date
                next_period_end = order._get_next_period_end(order.last_bill_date, order.billing_frequency)

                # If next period end is within rental period, use it
                if not order.rental_end_date or next_period_end <= order.rental_end_date:
                    order.next_bill_date = next_period_end
                else:
                    # Set next bill date to handle the final partial period
                    if next_period_start <= order.rental_end_date:
                        order.next_bill_date = order.rental_end_date
                    else:
                        order.next_bill_date = False

    # Determine the current billing status
    @api.depends('next_bill_date', 'rental_end_date', 'bills_created', 'is_lease_agreement', 'invoice_ids',
                 'invoice_ids.state')
    def _compute_rental_bill_status(self):
        today = fields.Date.today()
        for order in self:
            # Non lease orders
            if not order.is_lease_agreement:
                order.rental_bill_status = 'nothing_to_bill'
            # Bill is overdue or due today
            elif order.next_bill_date and order.next_bill_date <= today:
                order.rental_bill_status = 'pending'
            # Contract ended, no more bills to create
            elif not order.next_bill_date and order.rental_end_date and today >= order.rental_end_date:
                order.rental_bill_status = 'completed'
            # Waiting for next bill date
            else:
                order.rental_bill_status = 'nothing_to_bill'

    # Auto default values when lease agreement type is selected
    @api.onchange('order_type')
    def _onchange_order_type_rental(self):
        if self.order_type and self.order_type.is_lease_agreement:
            if not self.billing_frequency:
                self.billing_frequency = 'monthly'
            if not self.billing_start_date:
                self.billing_start_date = fields.Date.today() + timedelta(days=1)
            # if not self.allow_partial_returns:
            #     self.allow_partial_returns = True
        else:
            # Clear all lease fields for non lease orders
            self.billing_frequency = False
            self.billing_start_date = False
            self.rental_end_date = False
            # self.allow_partial_returns = False

    # Manually create the next scheduled vendor bill
    def action_create_next_rental_bill(self):
        self.ensure_one()
        # Check if any quantity has been received
        if not any(line.qty_received > 0 for line in self.order_line):
            raise UserError(_("Cannot create bill. No quantity has been received yet."))
        # Validation if bill is due
        if self.rental_end_date and fields.Date.today() > self.rental_end_date:
            raise UserError(_("Cannot create bills after rental end date (%s).") % self.rental_end_date)
        if not self.is_lease_agreement or not self.next_bill_date:
            raise UserError(_("No vendor bill is due for this order."))
        if self.next_bill_date > fields.Date.today():
            raise UserError(_("The next vendor bill is not due yet."))

        # Calculate billing period start date
        period_start = self.last_bill_date + timedelta(
            days=1) if self.last_bill_date else self.actual_billing_start_date

        # Period end is the next_bill_date
        period_end = self.next_bill_date

        # Period end at rental end date if needed
        if self.rental_end_date and period_end > self.rental_end_date:
            period_end = self.rental_end_date

        bill_ref = _("Rental Bill - %s (%s to %s)") % (self.name, period_start, period_end)
        # Check for duplicate
        existing_bill = self.env['account.move'].search([
            ('purchase_id', '=', self.id),
            ('move_type', '=', 'in_invoice'),
            ('state', '!=', 'cancel'),
            ('ref', '=', bill_ref)
        ], limit=1)

        if existing_bill:
            raise UserError(_("Cannot create bill, a bill already exists for this period"))

        # Create the vendor bill
        bill = self._create_rental_bill(period_start, period_end)

        self.message_post(
            body=_("Rental vendor bill created for period %s to %s") % (period_start, period_end))

        # Return action to open the created bill
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': bill.id,
            'view_mode': 'form',
            'target': 'current',
        }

    # Create vendor bill with rental line items
    def _create_rental_bill(self, period_start, period_end):
        self.ensure_one()

        # Generate bill lines (handles returns automatically)
        bill_lines = self._prepare_rental_bill_lines(period_start, period_end)

        # Ensure we have something to bill
        if not bill_lines:
            raise UserError(_("No billable items found for this period."))

        # Prepare vendor bill values
        bill_vals = {
            'move_type': 'in_invoice',
            'partner_id': self.partner_id.id,
            'invoice_date': fields.Date.today(),
            'purchase_id': self.id,
            'invoice_line_ids': bill_lines,
            'ref': _("Rental Bill - %s (%s to %s)") % (self.name, period_start, period_end),
            'rental_period_end': period_end,
            'is_rental_bill': True,
        }

        # Create and return the bill
        return self.env['account.move'].create(bill_vals)

    # Generate bill lines consider returns and rental_days limit
    def _prepare_rental_bill_lines(self, period_start, period_end):
        bill_lines = []

        # Process each PO line with rental days
        for line in self.order_line.filtered(lambda l: l.rental_days > 0):
            # Calculate the maximum end date based on rental_days from billing start
            if self.actual_billing_start_date and line.rental_days:
                max_rental_end = self.actual_billing_start_date + timedelta(days=line.rental_days - 1)
                # Billing period at the rental days limit
                actual_period_end = min(period_end, max_rental_end)
            else:
                actual_period_end = period_end

            if period_start > actual_period_end:
                continue

            # Get receipts grouped by date
            receipts_by_date = line._get_receipts_by_date(actual_period_end)

            if not receipts_by_date:
                continue

            # Get ALL returns up to period start (previous periods)
            all_returns_before = line._get_return_moves_in_period(self.actual_billing_start_date,
                                                                  period_start - timedelta(days=1))

            # Get return moves in current period
            return_moves = line._get_return_moves_in_period(period_start, actual_period_end)

            # Process each receipt date
            for receipt_date, receipt_qty in sorted(receipts_by_date.items()):
                # Calculate receipts were returned before period start
                returned_before = sum(
                    rm['quantity'] for rm in all_returns_before
                    if rm.get('receipt_date') == receipt_date
                )

                # Active quantity from this receipt at period start
                active_qty_start = receipt_qty - returned_before

                if active_qty_start <= 0:
                    continue

                # Get returns specific to this receipt in current period
                receipt_returns = [rm for rm in return_moves if rm.get('receipt_date') == receipt_date]
                total_returned_current = sum(rm['quantity'] for rm in receipt_returns)

                # Bill remaining quantity for full period
                billing_start = max(receipt_date, period_start)
                remaining_qty = active_qty_start - total_returned_current

                if remaining_qty > 0:
                    days = (actual_period_end - billing_start).days + 1
                    bill_lines.append(line._prepare_bill_line(remaining_qty, days, billing_start, actual_period_end))

                # Add bill lines for returned items (partial period from start to return date)
                for return_move in receipt_returns:
                    return_date = return_move['date']
                    return_qty = return_move['quantity']
                    days = (return_date - billing_start).days + 1

                    if return_qty > 0 and days > 0:
                        bill_lines.append(line._prepare_bill_line(return_qty, days, billing_start, return_date))

        return bill_lines

    # Auto create due rental bills
    @api.model
    def _cron_create_rental_bills(self):
        # Find all orders with bills due today or earlier
        due_orders = self.search([
            ('is_lease_agreement', '=', True),
            ('rental_bill_status', '=', 'pending'),
            ('next_bill_date', '<=', fields.Date.today()),
            ('state', 'in', ['purchase', 'done']),
            '|', ('rental_end_date', '=', False), ('rental_end_date', '>=', fields.Date.today())
        ])

        # Create bill for each due order
        created_count = 0
        for order in due_orders:
            # Skip if no quantity received
            if not any(line.qty_received > 0 for line in order.order_line):
                _logger.info("Skipping PO %s - No quantity received yet", order.name)
                continue
            try:
                order.action_create_next_rental_bill()
                created_count += 1
            except Exception as e:
                _logger.error("Failed to create rental vendor bill for PO %s: %s", order.name, str(e))

        _logger.info("Rental vendor bill cron: Created %d bills", created_count)
        return True
