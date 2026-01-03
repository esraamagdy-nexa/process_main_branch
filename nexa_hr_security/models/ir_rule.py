# -*- coding: utf-8 -*-

from odoo import api, models
from odoo.osv import expression


class IrRule(models.Model):
    """Override ir.rule to ensure group_hr_employee users only see their own records
    for loans and projects, even if they have base.group_user which gives more permissive rules.
    """
    _inherit = 'ir.rule'

    @api.model
    def _compute_domain(self, model_name, mode="read"):
        """Override to apply restrictive rules for HR security groups.

        - For HR managers, ensure we apply only the manager-level rule for loans
          (by AND-ing a manager domain on top of the existing one).
        - For HR employees (who are not managers or admins), restrict access to
          only their own records, even if more permissive rules exist.
        """
        res = super()._compute_domain(model_name, mode)

        user = self.env.user

        # =========================================================
        # Manager-level restrictions
        # =========================================================
        # For managers (but not admins), apply an explicit manager domain on
        # loans and installments, so they don't inherit more permissive rules
        # (e.g. "see everything" rules from other modules).
        if user.has_group('nexa_hr_security.group_hr_manager') and not user.has_group(
            'nexa_hr_security.group_hr_admin'
        ):
            if model_name == 'hr.employee.loan':
                # Manager: own loans OR loans of department employees OR direct reports
                manager_domain = [
                    '|',
                    '|',
                    ('employee_id.user_id', '=', user.id),
                    ('employee_id.department_id.manager_id.user_id', '=', user.id),
                    ('employee_id.parent_id.user_id', '=', user.id),
                ]
                res = expression.AND([res, manager_domain])
            elif model_name == 'hr.loan.installment':
                # Manager: installments for loans in their scope
                manager_domain = [
                    '|',
                    '|',
                    ('loan_id.employee_id.user_id', '=', user.id),
                    ('loan_id.employee_id.department_id.manager_id.user_id', '=', user.id),
                    ('loan_id.employee_id.parent_id.user_id', '=', user.id),
                ]
                res = expression.AND([res, manager_domain])
            elif model_name == 'project.project':
                # Manager: projects they manage, are assigned to, or that belong to
                # employees in their hierarchy (department manager or direct reports)
                manager_domain = [
                    '|',
                    '|',
                    ('user_id', '=', user.id),
                    ('employee_ids.user_id', '=', user.id),
                    ('employee_ids.parent_id.user_id', '=', user.id),
                ]
                res = expression.AND([res, manager_domain])

            return res

        # =========================================================
        # Employee-level restrictions (non-manager, non-admin)
        # =========================================================
        # Check if user has group_hr_employee but NOT group_hr_manager or group_hr_admin
        # Managers and admins inherit group_hr_employee, so we need to exclude them here.
        if not user.has_group('nexa_hr_security.group_hr_employee'):
            return res

        if user.has_group('nexa_hr_security.group_hr_manager') or user.has_group(
            'nexa_hr_security.group_hr_admin'
        ):
            return res

        # For these models, the loan management and project modules have more permissive
        # rules for base.group_user. Since group_hr_employee implies base.group_user,
        # users get both rules. We need to restrict access to only own records.
        if model_name == 'hr.employee.loan':
            # Only own loans (not parent's loans)
            restrictive_domain = [('employee_id.user_id', '=', user.id)]
            # Combine with existing domain using AND to ensure restriction
            res = expression.AND([res, restrictive_domain])
        elif model_name == 'hr.loan.installment':
            # Only installments for own loans
            restrictive_domain = [('loan_id.employee_id.user_id', '=', user.id)]
            res = expression.AND([res, restrictive_domain])
        elif model_name == 'project.project':
            # Only projects where user is manager or assigned employee
            restrictive_domain = [
                '|',
                ('user_id', '=', user.id),
                ('employee_ids.user_id', '=', user.id),
            ]
            res = expression.AND([res, restrictive_domain])

        return res

