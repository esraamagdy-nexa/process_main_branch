# -*- coding: utf-8 -*-

from odoo import models, api, fields


class PurchaseRequest(models.Model):
    _inherit = 'purchase.request'

    # Override assigned_to field to include team leaders in domain
    assigned_to = fields.Many2one(
        comodel_name="res.users",
        string="Approver",
        tracking=True,
        domain=lambda self: [
            '|',
            (
                "groups_id",
                "in",
                self.env.ref("purchase_request.group_purchase_request_manager").id,
            ),
            (
                "groups_id",
                "in",
                self.env.ref("nexa_access_rights.group_nexa_team_leader").id,
            )
        ],
        index=True,
    )

    @api.model
    def _get_default_requested_by(self):
        """Override to set requested_by to current user by default"""
        return self.env.user.id

    @api.model
    def _get_default_employee(self):
        """Get current user's employee by default"""
        current_user = self.env.user
        if current_user.employee_id:
            return current_user.employee_id.id
        return False

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to set default values for requested_by and employee"""
        for vals in vals_list:
            # Set requested_by to current user if not provided
            if 'requested_by' not in vals or not vals['requested_by']:
                vals['requested_by'] = self._get_default_requested_by()
            
            # Set employee to current user's employee if not provided
            if 'employee_id' not in vals or not vals['employee_id']:
                employee_id = self._get_default_employee()
                if employee_id:
                    vals['employee_id'] = employee_id
        
        return super(PurchaseRequest, self).create(vals_list)

    @api.onchange('requested_by')
    def _onchange_requested_by(self):
        """On change requested_by: fill employee field by default"""
        if self.requested_by:
            # Find employee related to the requested_by user
            employee = self.env['hr.employee'].search([
                ('user_id', '=', self.requested_by.id)
            ], limit=1)
            if employee:
                self.employee_id = employee.id
            else:
                self.employee_id = False
        else:
            self.employee_id = False

    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        """On change employee_id: fill approver field with employee's manager"""
        if self.employee_id and self.employee_id.parent_id and self.employee_id.parent_id.user_id:
            # Set approver to employee's manager
            self.assigned_to = self.employee_id.parent_id.user_id.id
        elif not self.employee_id and self.requested_by:
            # If no employee and no requested_by, get manager of user related to requested_by
            employee = self.env['hr.employee'].search([
                ('user_id', '=', self.requested_by.id)
            ], limit=1)
            if employee and employee.parent_id and employee.parent_id.user_id:
                self.assigned_to = employee.parent_id.user_id.id
            else:
                self.assigned_to = False
        else:
            self.assigned_to = False

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        """
        Override search to apply team leader access control for Purchase Requests.
        Team leaders can only see their team's Purchase Requests.
        """
        # If user is a team leader (but not purchase request manager), apply team restriction
        if (self.env.user.has_group('nexa_access_rights.group_nexa_team_leader') and 
            not self.env.user.has_group('purchase_request.group_purchase_request_manager')):
            
            # Get current user's employee record
            current_employee = self.env.user.employee_id
            if current_employee:
                # Get all team members (direct reports and self)
                team_employees = self.env['hr.employee'].search([
                    '|',
                    ('parent_id', '=', current_employee.id),
                    ('id', '=', current_employee.id)
                ])
                
                # Get users for team employees
                team_user_ids = team_employees.mapped('user_id.id')
                team_employee_ids = team_employees.ids
                
                # Add domain to show only team members' Purchase Requests
                team_domain = [
                    '|',
                    '|',
                    ('requested_by', 'in', team_user_ids),
                    ('assigned_to', 'in', team_user_ids),
                    ('employee_id', 'in', team_employee_ids)
                ]
                domain = domain + team_domain
        
        return super(PurchaseRequest, self)._search(
            domain, offset=offset, limit=limit, order=order
        )
