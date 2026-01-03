from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import UserError, ValidationError
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class PortalTimeOff(CustomerPortal):

    # Prepare portal layout values
    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        user = request.env.user
        if user.portal_employee_id:
            domain = [('employee_id', '=', user.portal_employee_id.id)]
            values['time_off_count'] = request.env['hr.leave'].sudo().search_count(domain)
            values['time_off_title'] = _('Time Off Requests')
            values['time_off_text'] = _('Create/View Your Time Off Requests')
        return values

    # Display list of employee time off requests with pagination
    @http.route(['/my/time_off', '/my/time_off/page/<int:page>'],
                type='http', auth='user', website=True)
    def portal_my_timeoff(self, page=1, **kwargs):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')

        Leave = request.env['hr.leave'].sudo()
        domain = [('employee_id', '=', employee.id)]
        leaves_count = Leave.search_count(domain)
        pager = portal_pager(
            url='/my/time_off',
            total=leaves_count,
            page=page,
            step=10,
            scope=5,
        )
        leaves = Leave.search(domain, order='create_date desc', limit=10, offset=pager['offset'])
        success_msg = request.session.pop('portal_time_off_success', False)
        error_msg = request.session.pop('portal_time_off_error', False)
        values = self._prepare_portal_layout_values()
        values.update({
            'leaves': leaves,
            'page_name': 'time_off',
            'portal_time_off_success': success_msg,
            'portal_time_off_error': error_msg,
            'pager': pager,
        })
        values.update(pager)

        return request.render("nexa_ss_portal_timeoff.portal_my_timeoff_list", values)

    # Show detailed view of a specific time off request
    @http.route(['/my/time_off/<int:leave_id>'], type='http',
                auth='user', website=True)
    def portal_timeoff_detail(self, leave_id, **kwargs):
        leave = request.env['hr.leave'].sudo().browse(leave_id)
        employee = request.env.user.portal_employee_id
        if not leave.exists() or employee is None or leave.employee_id.id != employee.id:
            return request.redirect('/my')
        return request.render("nexa_ss_portal_timeoff.portal_my_timeoff_detail", {
            'leave': leave,
            'page_name': 'time_off',
        })

    # Display form to create new time off request
    @http.route(['/my/time_off/new'], type='http', auth='user', website=True)
    def portal_timeoff_new(self, **kwargs):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')
        leave_types = request.env['hr.leave.type'].sudo().search([('active', '=', True)])
        leave_type_balances = {}
        for leave_type in leave_types:
            # Get allocations for employee and leave type
            allocations = request.env['hr.leave.allocation'].sudo().search([
                ('employee_id', '=', employee.id),
                ('holiday_status_id', '=', leave_type.id),
                ('state', '=', 'validate')])
            total_allocated = sum(allocations.mapped('number_of_days'))

            # Get leaves taken
            leaves = request.env['hr.leave'].sudo().search([
                ('employee_id', '=', employee.id),
                ('holiday_status_id', '=', leave_type.id),
                ('state', 'in', ['validate', 'validate1'])])
            leaves_taken = sum(leaves.mapped('number_of_days'))

            # Calculate remaining
            leave_type_balances[leave_type.id] = total_allocated - leaves_taken
        error_msg = request.session.pop('portal_time_off_error', False)
        return request.render("nexa_ss_portal_timeoff.portal_my_timeoff_form", {
            'employee': employee,
            'leave_types': leave_types,
            'leave_type_balances': leave_type_balances,
            'portal_time_off_error': error_msg,
        })

    # Convert time string HH:MM to float hours
    def _convert_time_to_float(self, time_str):
        if not time_str:
            return 0.0
        try:
            hours, minutes = map(int, time_str.split(':'))
            return hours + minutes / 60.0
        except:
            return 0.0

    # Process and create new time off request
    @http.route(['/my/time_off/submit'], type='http',
                auth='user', methods=['POST'], website=True)
    def portal_timeoff_submit(self, **post):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')

        try:
            leave_type_id = int(post.get('leave_type_id'))
            date_from = post.get('date_from')
            date_to = post.get('date_to')
            description = post.get('description', '')

            request_unit_half = post.get('request_unit_half') == 'true'
            request_unit_custom = post.get('request_unit_custom') == 'true'
            request_date_from_period = post.get('request_date_from_period', 'am')

            vals = {
                'employee_id': employee.id,
                'holiday_status_id': leave_type_id,
                'request_date_from': date_from,
                'private_name': description,
            }

            # Handle custom hours
            if request_unit_custom:
                request_hour_from = self._convert_time_to_float(post.get('request_hour_from', '00:00'))
                request_hour_to = self._convert_time_to_float(post.get('request_hour_to', '00:00'))

                vals.update({
                    'request_unit_hours': True,
                    'request_hour_from': request_hour_from,
                    'request_hour_to': request_hour_to,
                    'request_date_to': date_from,
                })
            # Handle half day
            elif request_unit_half:
                vals.update({
                    'request_unit_half': True,
                    'request_date_from_period': request_date_from_period,
                    'request_date_to': date_from,
                })
            # Handle full days
            else:
                vals.update({
                    'request_unit_half': False,
                    'request_date_to': date_to or date_from,
                })

            with request.env.cr.savepoint():
                Leave = request.env['hr.leave'].sudo()
                new_leave = Leave.create(vals)

                if new_leave.state == 'draft':
                    new_leave.action_confirm()

            request.session['portal_time_off_success'] = _("Your time off request has been created successfully.")

        except (UserError, ValidationError) as e:
            request.session['portal_time_off_error'] = str(e)
            return request.redirect('/my/time_off/new')
        except Exception as e:
            request.session['portal_time_off_error'] = _("Error creating time off request: %s") % str(e)
            return request.redirect('/my/time_off/new')

        return request.redirect('/my/time_off')

    # Edit time off request
    @http.route(['/my/time_off/<int:leave_id>/edit'], type='http', auth='user', website=True, methods=['GET', 'POST'])
    def portal_timeoff_edit(self, leave_id, **post):
        leave = request.env['hr.leave'].sudo().browse(leave_id)
        employee = request.env.user.portal_employee_id
        if not leave.exists() or employee is None or leave.employee_id.id != employee.id or leave.state != 'confirm':
            return request.redirect('/my/time_off')

        if request.httprequest.method == 'GET':
            leave_types = request.env['hr.leave.type'].sudo().search([('active', '=', True)])
            leave_type_balances = {}
            for leave_type in leave_types:
                # Get allocations for employee and leave type
                allocations = request.env['hr.leave.allocation'].sudo().search([
                    ('employee_id', '=', employee.id),
                    ('holiday_status_id', '=', leave_type.id),
                    ('state', '=', 'validate')
                ])
                total_allocated = sum(allocations.mapped('number_of_days'))

                # Get taken leaves
                leaves = request.env['hr.leave'].sudo().search([
                    ('employee_id', '=', employee.id),
                    ('holiday_status_id', '=', leave_type.id),
                    ('state', 'in', ['validate', 'validate1'])
                ])
                leaves_taken = sum(leaves.mapped('number_of_days'))

                # Calculate remaining
                leave_type_balances[leave_type.id] = total_allocated - leaves_taken

            error_msg = request.session.pop('portal_time_off_error', False)
            values = {
                'time_off': leave,
                'leave_types': leave_types,
                'leave_type_balances': leave_type_balances,
                'page_name': 'time_off',
                'portal_time_off_error': error_msg,
            }
            return request.render("nexa_ss_portal_timeoff.portal_my_timeoff_edit", values)

        try:
            date_from = post.get('date_from')
            date_to = post.get('date_to', '').strip()

            request_unit_half = post.get('request_unit_half') == 'true'
            request_unit_custom = post.get('request_unit_custom') == 'true'
            request_date_from_period = post.get('request_date_from_period', 'am')

            vals = {
                'holiday_status_id': int(post.get('leave_type_id')),
                'request_date_from': date_from,
                'private_name': post.get('description', ''),
            }

            # Handle custom hours
            if request_unit_custom:
                request_hour_from = self._convert_time_to_float(post.get('request_hour_from', '00:00'))
                request_hour_to = self._convert_time_to_float(post.get('request_hour_to', '00:00'))

                vals.update({
                    'request_unit_hours': True,
                    'request_unit_half': False,
                    'request_hour_from': request_hour_from,
                    'request_hour_to': request_hour_to,
                    'request_date_to': date_from,
                })
            # Handle half day
            elif request_unit_half:
                vals.update({
                    'request_unit_half': True,
                    'request_unit_hours': False,
                    'request_date_from_period': request_date_from_period,
                    'request_date_to': date_from,
                })
            # Handle full days
            else:
                vals.update({
                    'request_unit_half': False,
                    'request_unit_hours': False,
                    'request_date_to': date_to if date_to else date_from,
                })

            with request.env.cr.savepoint():
                leave.write(vals)

            request.session['portal_time_off_success'] = _("Time off request updated successfully.")

        except (UserError, ValidationError) as e:
            request.session['portal_time_off_error'] = str(e)
            return request.redirect(f'/my/time_off/{leave_id}/edit')
        except Exception as e:
            request.session['portal_time_off_error'] = _("Error updating time off request: %s") % str(e)
            return request.redirect(f'/my/time_off/{leave_id}/edit')

        return request.redirect(f'/my/time_off/{leave_id}')

    # Delete draft time off request
    @http.route(['/my/time_off/<int:leave_id>/delete'], type='http', auth='user', website=True, methods=['POST'])
    def portal_timeoff_delete(self, leave_id, **post):
        leave = request.env['hr.leave'].sudo().browse(leave_id)
        employee = request.env.user.portal_employee_id
        if not leave.exists() or employee is None or leave.employee_id.id != employee.id or leave.state != 'confirm':
            return request.redirect(f'/my/time_off/{leave_id}')
        leave.unlink()
        request.session['portal_time_off_success'] = _("Time Off request deleted.")
        return request.redirect('/my/time_off')
