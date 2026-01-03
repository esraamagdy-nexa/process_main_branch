# -*- coding: utf-8 -*-

from odoo import models, fields, api
from collections import defaultdict
from odoo.addons.hr_payroll_account.models.hr_payslip import HrPayslip as HRP

class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    project_ids = fields.Many2many(comodel_name='project.project', string='Projects', compute='_compute_project_ids',
                                   store=True)

    @api.depends('worked_days_line_ids.project_id')
    def _compute_project_ids(self):
        for payslip in self:
            payslip.project_ids = payslip.worked_days_line_ids.project_id

    # Use project based attendance lines
    def _get_worked_day_lines(self, domain=None, check_out_of_contract=True):
        self.ensure_one()
        res = super()._get_worked_day_lines(domain, check_out_of_contract)

        # Get project attendance lines
        project_lines = self._get_project_attendance_lines()
        if project_lines:
            # Replace attendance with project attendance lines
            res = [line for line in res if not self._is_attendance_line(line)]
            res.extend(project_lines)

        return res

    # Check if line is attendance type
    def _is_attendance_line(self, line):
        work_entry_type_id = line.get('work_entry_type_id')
        if not work_entry_type_id:
            return False

        # Get attendance work entry type
        attendance_type = self.env.ref('hr_payroll.hr_work_entry_type_attendance', raise_if_not_found=False)
        if not attendance_type:
            attendance_type = self.env['hr.work.entry.type'].search([('code', '=', 'WORK100')], limit=1)

        # Get overtime work entry type
        overtime_type = self.env.ref('hr_payroll.hr_work_entry_type_overtime', raise_if_not_found=False)
        if not overtime_type:
            overtime_type = self.env['hr.work.entry.type'].search([('code', '=', 'OVERTIME')], limit=1)

        is_attendance = work_entry_type_id == attendance_type.id if attendance_type else False
        is_overtime = work_entry_type_id == overtime_type.id if overtime_type else False

        return is_attendance or is_overtime

    # Create attendance lines grouped by project
    def _get_project_attendance_lines(self):
        # Validation
        self.ensure_one()
        if not self.employee_id or not self.contract_id:
            return []

        # Get daily hour limit
        daily_limit = self.contract_id.resource_calendar_id.hours_per_day
        # Get tolerance settings from company attendance configuration
        company = self.employee_id.company_id
        tolerance_employee = company.overtime_employee_threshold / 60.0
        tolerance_company = company.overtime_company_threshold / 60.0

        # Search approved attendance in payroll period
        attendances = self.env['hr.attendance'].search_read(
            domain=[
                ('employee_id', '=', self.employee_id.id),
                ('check_in', '>=', self.date_from),
                ('check_in', '<=', self.date_to),
                ('state', '=', 'approved')
            ],
            fields=['id', 'check_in', 'check_out', 'worked_hours', 'project_id',
                    'analytic_distribution', 'overtime_status']
        )

        if not attendances:
            return []

        # Calculate tolerance adjustments per day
        daily_totals = defaultdict(float)
        daily_attendances = defaultdict(list)

        # Group by day
        for attendance in attendances:
            if not attendance.get('check_out'):
                continue
            day_date = attendance['check_in'].date()
            daily_totals[day_date] += attendance['worked_hours']
            daily_attendances[day_date].append(attendance)

        # Calculate adjustment per day
        day_adjustment = {}
        for day_date, daily_worked in daily_totals.items():
            daily_shortage = daily_limit - daily_worked
            daily_overtime = daily_worked - daily_limit

            # Apply tolerance for shortage
            if 0 < daily_shortage <= tolerance_employee:
                day_adjustment[day_date] = daily_limit / daily_worked
            elif daily_shortage > tolerance_employee:
                day_adjustment[day_date] = 1

            # Apply tolerance for overtime
            elif daily_overtime > 0 and daily_overtime <= tolerance_company:
                day_adjustment[day_date] = daily_limit / daily_worked
            elif daily_overtime > tolerance_company:
                # Check if all attendances of the day have approved overtime
                has_approved_overtime = all(
                    not attendance.get('overtime_status') or attendance.get('overtime_status') == 'approved'
                    for attendance in daily_attendances[day_date]
                )
                if not has_approved_overtime:
                    day_adjustment[day_date] = daily_limit / daily_worked
                else:
                    day_adjustment[day_date] = 1
            else:
                day_adjustment[day_date] = 1

        # Group attendance by project
        project_data = defaultdict(
            lambda: {'hours': 0.0, 'project_id': False, 'project_name': 'General Work', 'analytic_distribution': False})

        # Sum hours per project with day-based tolerance applied
        for attendance in attendances:
            if not attendance.get('check_out'):
                continue

            # Get adjustment factor for attendance day
            day_date = attendance['check_in'].date()
            adjustment_factor = day_adjustment.get(day_date, 1)
            worked_hours = attendance['worked_hours'] * adjustment_factor

            # Combining key for project and analytic distribution
            project_id = attendance['project_id'][0] if attendance.get('project_id') else False
            analytic_key = str(attendance.get('analytic_distribution'))
            combined_key = f"{project_id}_{analytic_key}"
            project_data[combined_key]['hours'] += worked_hours

            # Store project details
            if attendance.get('project_id'):
                project_data[combined_key]['project_id'] = attendance['project_id'][0]
                project_data[combined_key]['project_name'] = attendance['project_id'][1]
            else:
                project_data[combined_key]['project_name'] = 'General Work'
            # Store analytic distribution
            project_data[combined_key]['analytic_distribution'] = attendance.get('analytic_distribution')

        # Get attendance work entry type
        work_entry_type = self.env.ref('hr_payroll.hr_work_entry_type_attendance', raise_if_not_found=False)
        if not work_entry_type:
            # Fallback if standard work entry type not found
            work_entry_type = self.env['hr.work.entry.type'].search([('code', '=', 'WORK100')], limit=1)

        # Build payroll lines
        project_lines = []

        for project_key, data in project_data.items():
            if data['hours'] <= 0:
                continue

            hours_per_day = self._get_worked_day_lines_hours_per_day()
            number_of_days = data['hours'] / hours_per_day if hours_per_day else 0

            # Create payroll line for project
            line_data = {
                'sequence': work_entry_type.sequence if work_entry_type else 10,
                'work_entry_type_id': work_entry_type.id if work_entry_type else False,
                'name': f"Attendance - {data['project_name']}",
                'number_of_days': number_of_days,
                'number_of_hours': data['hours'],
                'project_id': data['project_id'],
                'analytic_distribution': data['analytic_distribution'],
            }
            project_lines.append(line_data)

        return project_lines

    def _prepare_line_values(self, line, account_id, date, debit, credit):
        if not self.company_id.batch_payroll_move_lines and line.code == "NET":
            partner = self.employee_id.work_contact_id
        else:
            partner = line.partner_id or self.employee_id.work_contact_id
        return {
            'name': line.name if line.salary_rule_id.split_move_lines else line.salary_rule_id.name,
            'partner_id': partner.id,
            'account_id': account_id,
            'journal_id': line.slip_id.struct_id.journal_id.id,
            'date': date,
            'debit': debit,
            'credit': credit,
            'analytic_distribution': (line.salary_rule_id.analytic_account_id and {line.salary_rule_id.analytic_account_id.id: 100}) or
                                     (line.slip_id.contract_id.analytic_account_id.id and {line.slip_id.contract_id.analytic_account_id.id: 100}),
            'tax_tag_ids': line.debit_tag_ids.ids if account_id == line.salary_rule_id.account_debit.id else line.credit_tag_ids.ids,
        }
    HRP._prepare_line_values = _prepare_line_values
