import calendar
from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class PayslipPortal(CustomerPortal):

    # Prepare portal layout values
    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        user = request.env.user
        if user.portal_employee_id:
            domain = [('employee_id', '=', user.portal_employee_id.id)]
            values['portal_payslip'] = request.env['hr.payslip'].sudo().search_count(domain)
            values['payslip_title'] = _('Payslips')
            values['payslip_text'] = _('View and download your payslips')
        return values

    # Display list of employee payslips with optional period filter
    @http.route(['/my/payslips'], type='http', auth="user", website=True)
    def portal_my_payslips(self, period=None, **kwargs):
        user = request.env.user
        employee = user.portal_employee_id
        if not employee:
            return request.redirect('/my')
        domain = [
            ('employee_id', '=', employee.id),
            ('state', 'in', ['done', 'paid']),
        ]
        if period:
            try:
                year_s, month_s = period.split('-')
                y = int(year_s);
                m = int(month_s)
                import calendar
                last = calendar.monthrange(y, m)[1]
                domain += [
                    ('date_from', '>=', f'{y:04d}-{m:02d}-01'),
                    ('date_from', '<=', f'{y:04d}-{m:02d}-{last}'),
                ]
            except Exception:
                pass

        payslips = request.env['hr.payslip'].sudo().search(domain, order='date_from desc')
        return request.render("nexa_ss_portal_payslip.portal_my_payslips", {
            'page_name': 'payslips',
            'payslips': payslips,
            'period': period or '',
        })

    # Generate and download payslip PDF for payslip
    @http.route(['/my/payslip/<int:payslip_id>/download'], type='http', auth="user", website=True)
    def portal_download_payslip(self, payslip_id=None, **kw):
        payslip = request.env['hr.payslip'].sudo().browse(payslip_id)
        if payslip.employee_id != request.env.user.portal_employee_id:
            return request.redirect('/my')
        pdf, _ = request.env['ir.actions.report'].with_context(lang='en_US').sudo()._render_qweb_pdf(
            'hr_payroll.action_report_payslip',
            [payslip_id],
        )
        return request.make_response(
            pdf,
            headers=[
                ('Content-Type', 'application/pdf'),
                ('Content-Disposition', 'attachment; filename="Payslip.pdf"'),
            ],
        )