# -*- coding: utf-8 -*-
from odoo import models, api, _
from odoo.addons import mail
from odoo import modules


class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.model
    def _get_activity_groups(self):
        """Override to fix KeyError: 'False_count' and 'done_count' by calling super and handling missing keys"""
        # Call the parent method but catch the KeyError
        try:
            return super()._get_activity_groups()
        except KeyError as e:
            if 'False_count' in str(e) or 'done_count' in str(e):
                # If we get the KeyError, we need to fix it by ensuring all state counters exist
                activities_by_model_name = {}
                allowed_records = self.env['mail.activity']._search([])
                for record in allowed_records:
                    activities = self.env['mail.activity'].browse(record)
                    model_name = activities.res_model
                    if model_name not in activities_by_model_name:
                        activities_by_model_name[model_name] = self.env['mail.activity']
                    if model_name == 'mail.activity':
                        activities_by_model_name['mail.activity'] += activities
                    elif record in allowed_records:
                        activities_by_model_name[model_name] += activities
                
                model_ids = [self.env["ir.model"]._get_id(name) for name in activities_by_model_name]
                user_activities = {}
                
                for model_name, activities in activities_by_model_name.items():
                    Model = self.env[model_name]
                    module = Model._original_module
                    icon = module and modules.module.get_module_icon(module)
                    model = self.env["ir.model"]._get(model_name).with_prefetch(model_ids)
                    user_activities[model_name] = {
                        "id": model.id,
                        "name": model.name,
                        "model": model_name,
                        "type": "activity",
                        "icon": icon,
                        "total_count": 0,
                        "today_count": 0,
                        "overdue_count": 0,
                        "planned_count": 0,
                        "done_count": 0,  # Add missing done_count
                        "False_count": 0,  # Add missing False_count
                        "view_type": getattr(Model, '_systray_view', 'list'),
                    }
                    if model_name == 'mail.activity':
                        user_activities[model_name]['activity_ids'] = activities.ids
                    for activity in activities:
                        # Safely handle all possible states
                        state_key = "%s_count" % activity.state
                        if state_key in user_activities[model_name]:
                            user_activities[model_name][state_key] += 1
                        else:
                            # Fallback for unexpected states - use done_count
                            user_activities[model_name]['done_count'] += 1
                        
                        if activity.state in ("today", "overdue"):
                            user_activities[model_name]["total_count"] += 1
                            
                if "mail.activity" in user_activities:
                    user_activities["mail.activity"]["name"] = _("Other activities")
                return list(user_activities.values())
            else:
                # Re-raise if it's a different KeyError
                raise
