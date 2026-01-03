from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import UserError, ValidationError, AccessError
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
import logging

_logger = logging.getLogger(__name__)


class PortalAttendance(CustomerPortal):

    # Prepare portal layout values
    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        user = request.env.user
        if user.portal_employee_id:
            values['attendance_count'] = request.env['hr.attendance'].search_count(
                [('employee_id', '=', user.portal_employee_id.id)])
            values['attendance_title'] = _('My Attendances')
            values['attendance_text'] = _('Check In/Out & View Attendance History')
        return values

    # Get country from IP address
    def _get_location_from_geoip(self):
        try:
            if request.geoip and request.geoip.country:
                city = request.geoip.city.name if request.geoip.city else ''
                country = request.geoip.country.name if request.geoip.country else ''

                # Return City, Country
                parts = [city, country] if city and country else [country] if country else []
                return ', '.join(parts) if parts else 'Unknown'

            return 'Unknown'
        except Exception as e:
            _logger.warning(f"GeoIP failed: {str(e)}")
            return 'Unknown'

    # Display attendance list
    @http.route(['/my/attendance', '/my/attendance/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_attendance(self, page=1, **kwargs):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')

        current_attendance = request.env['hr.attendance'].search([
            ('employee_id', '=', employee.id),
            ('check_out', '=', False)
        ], limit=1)

        # Get projects
        projects = request.env['project.project'].sudo().search([])

        attendance = request.env['hr.attendance']
        domain = [('employee_id', '=', employee.id)]
        attendance_count = request.env['hr.attendance'].search_count(domain)
        pager = portal_pager(
            url='/my/attendance',
            total=attendance_count,
            page=page,
            step=10,
            scope=5,
        )
        attendances = attendance.search(domain, order='check_in desc', limit=10, offset=pager['offset'])
        values = self._prepare_portal_layout_values()
        values.update({
            'current_attendance': current_attendance,
            'attendances': attendances,
            'projects': projects,
            'page_name': 'attendance',
            'portal_attendance_success': request.session.pop('portal_attendance_success', False),
            'portal_attendance_error': request.session.pop('portal_attendance_error', False),
            'pager': pager,
        })

        return request.render("nexa_ss_portal_attendance.portal_my_attendance", values)

    # Process check-in request
    @http.route(['/my/attendance/checkin'], type='http', auth='user', methods=['POST'], website=True, csrf=True)
    def portal_attendance_checkin(self, **post):
        employee = request.env.user.portal_employee_id
        if not employee:
            request.session['portal_attendance_error'] = _("No employee linked to your account.")
            return request.redirect('/my')

        try:
            if request.env['hr.attendance'].search([
                ('employee_id', '=', employee.id),
                ('check_out', '=', False)
            ], limit=1):
                request.session['portal_attendance_error'] = _("You are already checked in. Please check out first.")
                return request.redirect('/my/attendance')

            # Validate project_id
            project_id = post.get('project_id')
            if not project_id:
                request.session['portal_attendance_error'] = _("Please select a project.")
                return request.redirect('/my/attendance')

            project = request.env['project.project'].sudo().browse(int(project_id))
            if not project.exists():
                request.session['portal_attendance_error'] = _("Invalid project.")
                return request.redirect('/my/attendance')

            ip_address = request.httprequest.environ.get('REMOTE_ADDR')
            vals = {
                'employee_id': employee.id,
                'check_in': fields.Datetime.now(),
                'in_mode': 'kiosk',
                'in_ip_address': ip_address,
                'in_browser': request.httprequest.user_agent.browser if request.httprequest.user_agent else 'Unknown',
                'project_id': project.id,
            }

            # Set analytic distribution from project
            if project.account_id:
                vals['analytic_distribution'] = {project.account_id.id: 100}
            # Add GPS coordinates if available
            if post.get('latitude') and post.get('longitude'):
                vals['in_latitude'] = float(post.get('latitude'))
                vals['in_longitude'] = float(post.get('longitude'))

            vals['in_country_name'] = self._get_location_from_geoip()

            new_attendance = request.env['hr.attendance'].sudo().create(vals)
            check_in_user_tz = fields.Datetime.context_timestamp(new_attendance, new_attendance.check_in)
            formatted_time = check_in_user_tz.strftime('%Y/%m/%d %I:%M:%S %p')
            request.session['portal_attendance_success'] = _(
                "Successfully checked in at %s for project: %s") % (formatted_time, project.name)

        except (UserError, ValidationError) as e:
            request.session['portal_attendance_error'] = str(e)
        except Exception as e:
            request.session['portal_attendance_error'] = _("Error during check-in: %s") % str(e)

        return request.redirect('/my/attendance')

    # Process check-out request
    @http.route(['/my/attendance/checkout'], type='http', auth='user', methods=['POST'], website=True, csrf=True)
    def portal_attendance_checkout(self, **post):
        employee = request.env.user.portal_employee_id
        if not employee:
            request.session['portal_attendance_error'] = _("No employee linked to your account.")
            return request.redirect('/my')

        try:
            current_attendance = request.env['hr.attendance'].search([
                ('employee_id', '=', employee.id),
                ('check_out', '=', False)
            ], limit=1)

            if not current_attendance:
                request.session['portal_attendance_error'] = _("No active check-in found. Please check in first.")
                return request.redirect('/my/attendance')

            # Get location from IP
            ip_address = request.httprequest.environ.get('REMOTE_ADDR')
            vals = {
                'check_out': fields.Datetime.now(),
                'out_mode': 'kiosk',
                'out_ip_address': ip_address,
                'out_browser': request.httprequest.user_agent.browser if request.httprequest.user_agent else 'Unknown',
            }

            # Add GPS coordinates if available
            if post.get('latitude') and post.get('longitude'):
                vals['out_latitude'] = float(post.get('latitude'))
                vals['out_longitude'] = float(post.get('longitude'))

            vals['out_country_name'] = self._get_location_from_geoip()

            current_attendance.sudo().write(vals)
            request.session['portal_attendance_success'] = _(
                "Successfully checked out. Worked hours: %.2f") % current_attendance.worked_hours

        except (UserError, ValidationError) as e:
            request.session['portal_attendance_error'] = str(e)
        except Exception as e:
            request.session['portal_attendance_error'] = _("Error during check-out: %s") % str(e)

        return request.redirect('/my/attendance')

    # Display attendance info
    @http.route(['/my/attendance/<int:attendance_id>'], type='http', auth='user', website=True)
    def portal_attendance_detail(self, attendance_id, **kwargs):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')

        attendance = request.env['hr.attendance'].browse(attendance_id)
        if not attendance.exists() or attendance.employee_id.id != employee.id:
            return request.redirect('/my/attendance')

        return request.render("nexa_ss_portal_attendance.portal_my_attendance_detail", {
            'attendance': attendance,
            'page_name': 'attendance',
        })
