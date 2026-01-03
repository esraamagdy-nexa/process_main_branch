from odoo import api, fields, models


class PurchaseRequestType(models.Model):
    _inherit = "purchase.request.type"

    purchase_request_ids = fields.One2many(comodel_name="purchase.request", inverse_name="request_type",
                                           string="Purchase Requests")

    state_draft_pr_count = fields.Integer(string="Draft PRs", compute="_compute_pr_counts")
    state_to_approve_pr_count = fields.Integer(string="To Approve", compute="_compute_pr_counts")
    state_approved_pr_count = fields.Integer(string="Approved", compute="_compute_pr_counts")
    state_in_progress_pr_count = fields.Integer(string="In Progress", compute="_compute_pr_counts")
    state_done_pr_count = fields.Integer(string="Done", compute="_compute_pr_counts")
    state_rejected_pr_count = fields.Integer(string="Rejected", compute="_compute_pr_counts")

    @api.depends("purchase_request_ids", "purchase_request_ids.state")
    def _compute_pr_counts(self):
        fetch_data = self.env["purchase.request"].read_group(
            [("request_type", "in", self.ids)],
            ["request_type", "state"],
            ["request_type", "state"], lazy=False)

        result = {(data["request_type"][0] if data["request_type"] else False,
                   data["state"]): data["__count"] for data in fetch_data}

        for request_type in self:
            request_type.state_draft_pr_count = result.get((request_type.id, "draft"), 0)
            request_type.state_to_approve_pr_count = result.get((request_type.id, "to_approve"), 0)
            request_type.state_approved_pr_count = result.get((request_type.id, "approved"), 0)
            request_type.state_in_progress_pr_count = result.get((request_type.id, "in_progress"), 0)
            request_type.state_done_pr_count = result.get((request_type.id, "done"), 0)
            request_type.state_rejected_pr_count = result.get((request_type.id, "rejected"), 0)
