from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import UserError, ValidationError
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class PortalLoan(CustomerPortal):

    # Prepare portal layout values
    def _prepare_portal_layout_values(self):
        values = super()._prepare_portal_layout_values()
        user = request.env.user
        if user.portal_employee_id:
            domain = [('employee_id', '=', user.portal_employee_id.id)]
            values['loan_count'] = request.env['hr.employee.loan'].sudo().search_count(domain)
            values['loan_title'] = _('Loan Requests')
            values['loan_text'] = _('Create/View Your Loan Requests')
        return values

    # Display list of employee loan requests with pagination
    @http.route(['/my/loans', '/my/loans/page/<int:page>'],
                type='http', auth='user', website=True)
    def portal_my_loans(self, page=1, **kwargs):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')

        Loan = request.env['hr.employee.loan'].sudo()
        domain = [('employee_id', '=', employee.id)]
        loans_count = Loan.search_count(domain)
        pager = request.website.pager(
            url='/my/loans',
            total=loans_count,
            page=page,
            step=10,
            scope=5,
        )
        loans = Loan.search(domain, order='transaction_date desc', limit=10, offset=pager['offset'])
        success_msg = request.session.pop('portal_loan_success', False)
        error_msg = request.session.pop('portal_loan_error', False)
        values = self._prepare_portal_layout_values()
        values.update({
            'loans': loans,
            'page_name': 'loans',
            'portal_loan_success': success_msg,
            'portal_loan_error': error_msg,
            'pager': pager,
        })

        return request.render("nexa_ss_portal_loan.portal_my_loans_list", values)

    # Show detailed view of a specific loan request
    @http.route(['/my/loans/<int:loan_id>'], type='http', auth='user', website=True)
    def portal_loan_detail(self, loan_id, **kwargs):
        loan = request.env['hr.employee.loan'].sudo().browse(loan_id)
        employee = request.env.user.portal_employee_id
        if not loan.exists() or employee is None or loan.employee_id.id != employee.id:
            return request.redirect('/my')
        success_msg = request.session.pop('portal_loan_success', False)
        return request.render("nexa_ss_portal_loan.portal_my_loan_detail", {
            'loan': loan,
            'page_name': 'loans',
            'portal_loan_success': success_msg,
        })

    # Display form to create new loan request
    @http.route(['/my/loans/new'], type='http', auth='user', website=True)
    def portal_loan_new(self, **kwargs):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')
        # Check if employee has active contract
        contract = request.env['hr.contract'].sudo().search([('employee_id', '=', employee.id), ('state', '=', 'open')],limit=1)
        if not contract:
            request.session['portal_loan_error'] = _("You must have an active contract to request a loan.")
            return request.redirect('/my/loans')

        loan_types = request.env['hr.loan.type'].sudo().search([('active', '=', True)])
        error_msg = request.session.pop('portal_loan_error', False)
        return request.render("nexa_ss_portal_loan.portal_my_loan_form", {
            'employee': employee,
            'loan_types': loan_types,
            'contract': contract,
            'portal_loan_error': error_msg,
        })

    # Process and create new loan request
    @http.route(['/my/loans/submit'], type='http', auth='user', methods=['POST'], website=True)
    def portal_loan_submit(self, **post):
        employee = request.env.user.portal_employee_id
        if not employee:
            return request.redirect('/my')
        try:
            loan_type_id = int(post.get('loan_type_id'))
            loan_amount = float(post.get('loan_amount'))
            deduction_type = post.get('deduction_type')
            deduction_amount = float(post.get('deduction_amount'))
            deduction_start_date = post.get('deduction_start_date')
            reason = post.get('reason', '')

            with request.env.cr.savepoint():
                Loan = request.env['hr.employee.loan'].sudo()
                new_loan = Loan.create({
                    'employee_id': employee.id,
                    'loan_type_id': loan_type_id,
                    'loan_amount': loan_amount,
                    # 'deduction_type': deduction_type,
                    'deduction_amount': deduction_amount,
                    'deduction_start_date': deduction_start_date,
                    'reason': reason,
                })

                # Create installments
                new_loan._create_installments()
                if not new_loan.installment_ids:
                    raise ValidationError(_("Loan request could not be created. No installments were generated."))
            request.session['portal_loan_success'] = _("Your loan request has been created successfully.")
        except (UserError, ValidationError) as e:
            request.session['portal_loan_error'] = str(e)
            return request.redirect('/my/loans/new')
        except Exception as e:
            request.session['portal_loan_error'] = _("Error creating loan request: %s") % str(e)
            return request.redirect('/my/loans/new')

        return request.redirect('/my/loans')

    # Edit loan request
    @http.route(['/my/loans/<int:loan_id>/edit'], type='http', auth='user', website=True, methods=['GET', 'POST'])
    def portal_loan_edit(self, loan_id, **post):
        loan = request.env['hr.employee.loan'].sudo().browse(loan_id)
        employee = request.env.user.portal_employee_id
        if not loan.exists() or employee is None or loan.employee_id.id != employee.id or loan.status != 'draft':
            return request.redirect('/my/loans')

        if request.httprequest.method == 'GET':
            loan_types = request.env['hr.loan.type'].sudo().search([('active', '=', True)])
            contract = request.env['hr.contract'].sudo().search([
                ('employee_id', '=', employee.id),
                ('state', '=', 'open')], limit=1)

            error_msg = request.session.pop('portal_loan_error', False)
            values = {
                'loan': loan,
                'loan_types': loan_types,
                'contract': contract,
                'page_name': 'loans',
                'portal_loan_error': error_msg,
            }
            return request.render("nexa_ss_portal_loan.portal_my_loan_edit", values)

        try:
            with request.env.cr.savepoint():
                vals = {
                    'loan_type_id': int(post.get('loan_type_id')),
                    'loan_amount': float(post.get('loan_amount')),
                    # 'deduction_type': post.get('deduction_type'),
                    'deduction_amount': float(post.get('deduction_amount')),
                    'deduction_start_date': post.get('deduction_start_date'),
                    'reason': post.get('reason', ''),
                }
                loan.write(vals)

                # Regenerate installments after updating
                loan._create_installments()
                if not loan.installment_ids:
                    raise ValidationError(_("Loan request could not be updated. No installments were generated."))

            request.session['portal_loan_success'] = _("Loan request updated successfully.")

        except (UserError, ValidationError) as e:
            request.session['portal_loan_error'] = str(e)
            return request.redirect(f'/my/loans/{loan_id}/edit')
        except Exception as e:
            request.session['portal_loan_error'] = _("Error updating loan request: %s") % str(e)
            return request.redirect(f'/my/loans/{loan_id}/edit')

        return request.redirect(f'/my/loans/{loan_id}')

    # Delete draft loan request
    @http.route(['/my/loans/<int:loan_id>/delete'], type='http', auth='user', website=True, methods=['POST'])
    def portal_loan_delete(self, loan_id, **post):
        loan = request.env['hr.employee.loan'].sudo().browse(loan_id)
        employee = request.env.user.portal_employee_id
        if not loan.exists() or employee is None or loan.employee_id.id != employee.id or loan.status != 'draft':
            return request.redirect(f'/my/loans/{loan_id}')
        loan.unlink()
        request.session['portal_loan_success'] = _("Loan request deleted.")
        return request.redirect('/my/loans')
