from odoo import models, api, _, fields
import ast
from babel.dates import format_datetime, format_date


class AccountJournal(models.Model):
    _inherit = "account.journal"

    # return action for draft entries Journal miscellaneous
    def open_action_draft(self):
        self.ensure_one()

        # This method is specifically for miscellaneous journals
        action_name = 'nx_account_dashboard_draft.action_move_journal_line_draft'
        action = self.env["ir.actions.act_window"]._for_xml_id(action_name)

        context = self._context.copy()
        if 'context' in action:
            action_context = action['context']
            if isinstance(action_context, str):
                try:
                    action_context = action_context.strip()
                    context.update(ast.literal_eval(action_context))
                except (ValueError, SyntaxError, IndentationError) as e:
                    pass
            elif isinstance(action_context, dict):
                context.update(action_context)

        action['context'] = context
        action['context'].update({
            'default_journal_id': self.id,
        })

        # Set domain to filter by this journal only
        action['domain'] = [('journal_id', '=', self.id)]

        return action
