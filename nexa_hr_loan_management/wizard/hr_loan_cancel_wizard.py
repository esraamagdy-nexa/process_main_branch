from odoo import models, fields, api, _
from odoo.exceptions import UserError


class HrLoanCancelWizard(models.TransientModel):
    _name = 'hr.loan.cancel.wizard'
    _description = 'Loan Cancellation Wizard'

    loan_id = fields.Many2one(comodel_name='hr.employee.loan', string='Loan', required=True, readonly=True)
    cancel_reason = fields.Text(string='Cancellation Reason', required=True)

    def action_confirm_cancel(self):
        self.ensure_one()
        if not self.cancel_reason or not self.cancel_reason.strip():
            raise UserError(_("Cancellation reason is required."))

        loan = self.loan_id
        loan.write({
            'status': 'cancel',
            'cancel_reason': self.cancel_reason,
            'canceled_by': self.env.user.id,
            'canceled_date': fields.Datetime.now(),
        })

        # Send notification
        subject = _("Your Loan %(name)s Was Canceled", name=loan.name)
        body = (f"<p>Hi {loan.employee_id.name},</p>"
                f"<p>Your loan <strong>{loan.name}</strong> has been canceled.</p>"
                f"<p><strong>Reason:</strong> {self.cancel_reason}</p>")
        loan._send_loan_notification(subject, body, target_user=loan.employee_id.user_id, send_email=True)

        return {'type': 'ir.actions.act_window_close'}

