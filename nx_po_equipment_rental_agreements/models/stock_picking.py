from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from dateutil.relativedelta import relativedelta


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    custom_date = fields.Date(string='Rental Date', copy=False)

    @api.constrains('custom_date')
    def _check_custom_date_range(self):
        for picking in self.filtered(lambda p: p.custom_date and p.purchase_id.is_lease_agreement):
            po = picking.purchase_id
            if not po.billing_start_date:
                continue

            # Custom date must be on or after billing start date
            if picking.custom_date < po.billing_start_date:
                raise ValidationError(
                    _("Custom Date must be on or after %(start)s for PO %(po)s",
                      start=po.billing_start_date, po=po.name)
                )

            # Custom date must be after last billed period
            if po.last_bill_date and picking.custom_date <= po.last_bill_date:
                raise ValidationError(
                    _("Custom Date must be after %(last_bill)s. This period is already billed for PO %(po)s",
                      last_bill=po.last_bill_date, po=po.name)
                )

    def button_validate(self):
        # Validate custom_date before confirming for lease agreements
        for picking in self.filtered(lambda p: p.purchase_id.is_lease_agreement):
            if not picking.custom_date:
                raise UserError(_("Custom Date is required for lease agreement pickings."))

            picking._check_custom_date_range()

        return super().button_validate()
