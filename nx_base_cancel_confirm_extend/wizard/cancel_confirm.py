from odoo import fields, models
from odoo.addons.base_cancel_confirm.wizard.cancel_confirm import CancelConfirm as CC


class CancelConfirm(models.TransientModel):
    _inherit = "cancel.confirm"

    cancel_reason = fields.Many2one(comodel_name='cancel.reason', string="Cancel Reason", required=True)

    def confirm_cancel(self):
        self.ensure_one()
        res_model = self._context.get("cancel_res_model")
        res_ids = self._context.get("cancel_res_ids")
        cancel_method = self._context.get("cancel_method")
        docs = self.env[res_model].browse(res_ids)
        docs.write({"cancel_confirm": True})
        # Cancel Reason
        if self.has_cancel_reason in ["optional", "required"]:
            docs.write({"cancel_reason": self.cancel_reason.name})
        res = getattr(docs, cancel_method)()
        return res

    CC.confirm_cancel = confirm_cancel
