# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
import logging

_logger = logging.getLogger(__name__)


class HrPortal(CustomerPortal):


    @http.route(['/my', '/my/home'], type='http', auth="user", website=True)
    def home(self, **kw):
        # Check if user has portal employee
        user = request.env.user
        if user.portal_employee_id:
            values = self._prepare_portal_layout_values()
            return request.render("nexa_self_service_base.portal_my_hr_home", values)

        return super(HrPortal, self).home(**kw)
