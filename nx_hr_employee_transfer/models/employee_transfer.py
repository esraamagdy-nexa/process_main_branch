from odoo import models, fields, api, _
from odoo.exceptions import UserError


class EmployeeTransfer(models.Model):
    _name = 'employee.transfer'
    _description = 'Employee Transfer'
    _inherit = ['mail.thread']

    name = fields.Char(string='Batch Number', readonly=True)
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True,
                                  domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    employee_number = fields.Char(related='employee_id.barcode', string='Employee Number', readonly=True)
    transfer_date = fields.Date(string='Transfer Date', required=True, default=fields.Date.today)
    # transfer_type = fields.Selection([
    #     ('project', 'Project'),
    #     ('department', 'Department')
    # ], string='Transfer Type', required=True, tracking=True)

    current_project_id = fields.Many2one(comodel_name='project.project', string='Current Project',
                                         domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    current_department_id = fields.Many2one(comodel_name='hr.department', string='Current Department',
                                            domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    target_project_id = fields.Many2one(comodel_name='project.project', string='Target Project',
                                        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
                                        tracking=True)
    target_department_id = fields.Many2one(comodel_name='hr.department', string='Target Department',
                                           domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
                                           tracking=True)
    company_id = fields.Many2one(comodel_name='res.company', string='Company', required=True, readonly=True,
                                 default=lambda self: self.env.company, tracking=True)
    description = fields.Text('Description')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('hr_project', 'HR Project'),
        ('first_approve', 'Current Project/Department Manger Approve'),
        ('second_approve', 'Target Project/Department Manger Approve'),
        ('hr_officer', 'HR Officer'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='hr_project', tracking=True)

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('employee.transfer') or _('New')
        return super(EmployeeTransfer, self).create(vals)

    # @api.constrains('employee_id')
    # def _check_employee_user(self):
    #     for record in self:
    #         if record.employee_id and record.employee_id.user_id != self.env.user:
    #             raise UserError(_("You can only create transfer requests for yourself."))

    @api.constrains('current_project_id', 'current_department_id', 'target_project_id', 'target_department_id',
                    'employee_id')
    def _check_current_assignment(self):
        for record in self:
            if record.employee_id:
                if not record.target_project_id and not record.target_department_id:
                    raise UserError(_("You must specify target project or department for the transfer"))

                if record.target_project_id:
                    if record.current_project_id != record.employee_id.project_id:
                        raise UserError(_("Current project must match employee's current project assignment"))

                if record.target_department_id:
                    if record.current_department_id != record.employee_id.department_id:
                        raise UserError(_("Current department must match employee's current department assignment"))

    @api.onchange('employee_id')
    def _onchange_employee(self):
        if self.employee_id:
            self.current_project_id = self.employee_id.project_id
            self.current_department_id = self.employee_id.department_id

    def action_hr_project(self):
        if not self.env.user.has_group('nx_hr_employee_transfer.group_transfer_hr_project'):
            raise UserError(_("You are not allowed to give HR project approval"))
        self.state = 'first_approve'

    def action_first_approve(self):
        if self.target_project_id:
            if not self.current_project_id.user_id == self.env.user:
                raise UserError(_("You are not allowed to approve this transfer"))

        if self.target_department_id:
            if not self.current_department_id.manager_id.user_id == self.env.user:
                raise UserError(_("You are not allowed to approve this transfer"))

        self.state = 'second_approve'

    def action_second_approve(self):
        if self.target_project_id:
            if not self.target_project_id.user_id == self.env.user:
                raise UserError(_("You are not allowed to approve this transfer"))

        if self.target_department_id:
            if not self.target_department_id.manager_id.user_id == self.env.user:
                raise UserError(_("You are not allowed to approve this transfer"))

        self.state = 'hr_officer'

    def action_hr_officer(self):
        if not self.env.user.has_group('nx_hr_employee_transfer.group_transfer_hr_officer'):
            raise UserError(_("You are not allowed to give HR officer approval"))

        if self.target_project_id:
            self.employee_id.project_id = self.target_project_id

        if self.target_department_id:
            self.employee_id.department_id = self.target_department_id
            contract = self.env['hr.contract'].search([
                ('employee_id', '=', self.employee_id.id),
                ('state', '=', 'open')], limit=1)
            if contract:
                contract.department_id = self.target_department_id

        self.employee_id.last_transfer_date = self.transfer_date
        self.state = 'approved'

    def action_reject(self):
        self.state = 'rejected'

    def action_reset_to_draft(self):
        self.state = 'draft'
