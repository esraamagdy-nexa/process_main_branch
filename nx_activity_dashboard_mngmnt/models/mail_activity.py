# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MailActivity(models.Model):
    _inherit = 'mail.activity'

    @api.model
    def get_user_access_level(self):
        """Get the user's access level for activity dashboard"""
        user = self.env.user
        
        # Check access rights
        has_own_access = user.has_group('nx_activity_dashboard_mngmnt.group_activity_own')
        has_team_access = user.has_group('nx_activity_dashboard_mngmnt.group_activity_team')
        has_all_access = user.has_group('nx_activity_dashboard_mngmnt.group_activity_all')
        
        # Determine access level
        if not (has_own_access or has_team_access or has_all_access):
            return 'none'
        elif has_all_access:
            return 'all'
        elif has_team_access:
            return 'team'
        else:
            return 'own'

    @api.model
    def get_activity_counts_by_access(self):
        """Get activity counts based on user's access level"""
        user = self.env.user
        access_level = self.get_user_access_level()
        
        if access_level == 'none':
            return {
                'len_own': 0,
                'len_team': 0,
                'len_all': 0,
                'access_level': 'none'
            }
        
        # Build domain based on access level
        domain = []
        if access_level == 'own':
            domain = [["user_id", "=", user.id]]
        elif access_level == 'team':
            team_user_ids = user.employee_id.child_ids.user_id.ids
            if team_user_ids:
                domain = ['|', ["user_id", "=", user.id], ["user_id", "in", team_user_ids]]
            else:
                domain = [["user_id", "=", user.id]]
        # For 'all' access, use empty domain
        
        # Get counts
        planned_count = self.search_count(domain + [["state", "=", 'planned']])
        today_count = self.search_count(domain + [["state", "=", 'today']])
        overdue_count = self.search_count(domain + [["state", "=", 'overdue']])
        done_count = self.search_count(domain + [["state", "=", 'done'], ['active', 'in', [True, False]]])
        
        total_count = planned_count + today_count + overdue_count + done_count
        
        result = {
            'len_all': total_count,
            'access_level': access_level
        }
        
        # Calculate own and team counts for higher access levels
        if access_level in ['team', 'all']:
            own_domain = [["user_id", "=", user.id]]
            own_planned = self.search_count(own_domain + [["state", "=", 'planned']])
            own_today = self.search_count(own_domain + [["state", "=", 'today']])
            own_overdue = self.search_count(own_domain + [["state", "=", 'overdue']])
            own_done = self.search_count(own_domain + [["state", "=", 'done'], ['active', 'in', [True, False]]])
            result['len_own'] = own_planned + own_today + own_overdue + own_done
            
            if access_level == 'team':
                result['len_team'] = total_count
            else:  # all access
                team_user_ids = user.employee_id.child_ids.user_id.ids
                if team_user_ids:
                    team_domain = ['|', ["user_id", "=", user.id], ["user_id", "in", team_user_ids]]
                    team_planned = self.search_count(team_domain + [["state", "=", 'planned']])
                    team_today = self.search_count(team_domain + [["state", "=", 'today']])
                    team_overdue = self.search_count(team_domain + [["state", "=", 'overdue']])
                    team_done = self.search_count(team_domain + [["state", "=", 'done'], ['active', 'in', [True, False]]])
                    result['len_team'] = team_planned + team_today + team_overdue + team_done
                else:
                    result['len_team'] = result['len_own']
        else:  # own access
            result['len_own'] = total_count
            result['len_team'] = 0
        
        return result