# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import AccessError


class ProjectProject(models.Model):
    _inherit = 'project.project'

    @api.model
    def create(self, vals):
        # Check if user has permission to create projects
        if not self.env.user.has_group('nexa_access_rights.group_nexa_project_creator'):
            raise AccessError(_("You don't have permission to create projects. Please contact your administrator."))
        return super(ProjectProject, self).create(vals) 