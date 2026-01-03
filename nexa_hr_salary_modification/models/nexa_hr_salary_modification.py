from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, date, timedelta


class NexaHrSalaryModification(models.Model):
    _name = 'nexa.hr.salary.modification'
    _description = 'Employee Salary Modification'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, 
                       default=lambda self: _('New'))
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, 
                                  tracking=True)
    department_id = fields.Many2one('hr.department', string='Department', 
                                   related='employee_id.department_id', store=True, readonly=True)
    
    # Current values (readonly)
    current_salary = fields.Monetary(string='Current Salary', currency_field='currency_id', 
                                    compute='_compute_changes', store=True, readonly=True)
    current_allowances = fields.Monetary(string='Current Allowances', currency_field='currency_id', 
                                        compute='_compute_changes', store=True, readonly=True)
    
    # Current individual allowance fields (readonly)
    current_housing_allowance = fields.Monetary(string='Current Housing Allowance', currency_field='currency_id',
                                               compute='_compute_changes', store=True, readonly=True)
    current_transportation_allowance = fields.Monetary(string='Current Transportation Allowance', currency_field='currency_id',
                                                      compute='_compute_changes', store=True, readonly=True)
    current_meal_allowance = fields.Monetary(string='Current Meal Allowance', currency_field='currency_id',
                                            compute='_compute_changes', store=True, readonly=True)
    current_mobile_internet_allowance = fields.Monetary(string='Current Mobile/Internet Allowance', currency_field='currency_id',
                                                       compute='_compute_changes', store=True, readonly=True)
    current_other_allowances = fields.Monetary(string='Current Other Allowances', currency_field='currency_id',
                                              compute='_compute_changes', store=True, readonly=True)
    current_traveling_allowance = fields.Monetary(string='Current Traveling Allowance', currency_field='currency_id',
                                                compute='_compute_changes', store=True, readonly=True)
    current_car_allowance = fields.Monetary(string='Current Car Allowance', currency_field='currency_id',
                                          compute='_compute_changes', store=True, readonly=True)
    
    # Contract information
    contract_id = fields.Many2one('hr.contract', string='Current Contract', 
                                  related='employee_id.contract_id', readonly=True)
    
    # New values
    new_salary = fields.Monetary(string='New Salary', currency_field='currency_id', required=True, 
                                tracking=True)
    new_allowances = fields.Monetary(string='New Allowances', currency_field='currency_id', 
                                    compute='_compute_new_allowances', store=True, readonly=True)
    
    # Individual allowance fields for detailed control
    new_housing_allowance = fields.Monetary(string='New Housing Allowance', currency_field='currency_id', 
                                           tracking=True)
    new_transportation_allowance = fields.Monetary(string='New Transportation Allowance', currency_field='currency_id', 
                                                  tracking=True)
    new_meal_allowance = fields.Monetary(string='New Meal Allowance', currency_field='currency_id', 
                                        tracking=True)
    new_mobile_internet_allowance = fields.Monetary(string='New Mobile/Internet Allowance', currency_field='currency_id', 
                                                   tracking=True)
    new_other_allowances = fields.Monetary(string='New Other Allowances', currency_field='currency_id', 
                                          tracking=True)
    new_traveling_allowance = fields.Monetary(string='New Traveling Allowance', currency_field='currency_id', 
                                             tracking=True)
    new_car_allowance = fields.Monetary(string='New Car Allowance', currency_field='currency_id', 
                                       tracking=True)
    
    # Modification details
    salary_change = fields.Monetary(string='Salary Change', currency_field='currency_id', 
                                   compute='_compute_changes', store=True)
    allowance_change = fields.Monetary(string='Allowance Change', currency_field='currency_id', 
                                      compute='_compute_changes', store=True)
    total_change = fields.Monetary(string='Total Change', currency_field='currency_id', 
                                  compute='_compute_changes', store=True)
    
    # Individual allowance changes
    housing_allowance_change = fields.Monetary(string='Housing Allowance Change', currency_field='currency_id',
                                              compute='_compute_changes', store=True)
    transportation_allowance_change = fields.Monetary(string='Transportation Allowance Change', currency_field='currency_id',
                                                     compute='_compute_changes', store=True)
    meal_allowance_change = fields.Monetary(string='Meal Allowance Change', currency_field='currency_id',
                                           compute='_compute_changes', store=True)
    mobile_internet_allowance_change = fields.Monetary(string='Mobile/Internet Allowance Change', currency_field='currency_id',
                                                      compute='_compute_changes', store=True)
    other_allowances_change = fields.Monetary(string='Other Allowances Change', currency_field='currency_id',
                                             compute='_compute_changes', store=True)
    traveling_allowance_change = fields.Monetary(string='Traveling Allowance Change', currency_field='currency_id',
                                                  compute='_compute_changes', store=True)
    car_allowance_change = fields.Monetary(string='Car Allowance Change', currency_field='currency_id',
                                          compute='_compute_changes', store=True)
    
    execution_date = fields.Date(string='Execution Date', required=True, default=fields.Date.today, 
                                tracking=True)
    reason = fields.Text(string='Reason for Modification', required=True, tracking=True)
    
    # Approval workflow
    state = fields.Selection([
        ('draft', 'Draft'),
        ('manager_approval', 'Manager Approval'),
        ('hr_approval', 'HR Approval'),
        ('ceo_approval', 'CEO Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', tracking=True)
    
    manager_id = fields.Many2one('hr.employee', string='Direct Manager', 
                                 related='employee_id.parent_id', readonly=True)
    hr_manager_ids = fields.Many2many('hr.employee', string='HR Managers', 
                                       compute='_compute_hr_managers', store=True)
    ceo_id = fields.Many2one('hr.employee', string='CEO', 
                             compute='_compute_ceo', store=True)
    
    # Approval fields
    manager_approval_date = fields.Datetime(string='Manager Approval Date', readonly=True)
    manager_approval_user_id = fields.Many2one('res.users', string='Manager Approved By', readonly=True)
    hr_approval_date = fields.Datetime(string='HR Approval Date', readonly=True)
    hr_approval_user_id = fields.Many2one('res.users', string='HR Approved By', readonly=True)
    ceo_approval_date = fields.Datetime(string='CEO Approval Date', readonly=True)
    ceo_approval_user_id = fields.Many2one('res.users', string='CEO Approved By', readonly=True)
    
    # Technical fields
    currency_id = fields.Many2one('res.currency', string='Currency', 
                                  default=lambda self: self.env.company.currency_id)
    company_id = fields.Many2one('res.company', string='Company', 
                                 default=lambda self: self.env.company)
    
    # Computed fields for button visibility
    can_manager_approve = fields.Boolean(string='Can Manager Approve', 
                                         compute='_compute_can_approve', store=False)
    can_hr_approve = fields.Boolean(string='Can HR Approve', 
                                    compute='_compute_can_approve', store=False)
    can_ceo_approve = fields.Boolean(string='Can CEO Approve', 
                                      compute='_compute_can_approve', store=False)
    can_submit_for_approval = fields.Boolean(string='Can Submit for Approval', 
                                             compute='_compute_can_submit_for_approval', store=False)
    
    # Computed fields for total compensation
    current_total_compensation = fields.Monetary(string='Current Total Compensation', currency_field='currency_id',
                                                compute='_compute_total_compensation', store=True)
    new_total_compensation = fields.Monetary(string='New Total Compensation', currency_field='currency_id',
                                            compute='_compute_total_compensation', store=True)
    
    # Remove the Boolean field - we'll use a different approach
    
    # Approval status fields for each approver
    manager_approval_status = fields.Selection([
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Manager Approval Status')
    
    hr_approval_status = fields.Selection([
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='HR Approval Status')
    
    ceo_approval_status = fields.Selection([
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='CEO Approval Status')
    
    @api.depends('new_salary', 'new_housing_allowance', 'new_transportation_allowance', 'new_meal_allowance', 'new_mobile_internet_allowance', 'new_other_allowances', 'new_traveling_allowance', 'new_car_allowance', 'employee_id', 'contract_id')
    def _compute_changes(self):
        for record in self:
            # Get current values from contract and employee
            current_salary = record._get_employee_salary(record.employee_id)
            current_allowances = record._get_employee_allowances(record.employee_id)
            current_individual = record._get_current_individual_allowances(record.employee_id)
            
            # Update current fields
            record.current_salary = current_salary
            record.current_allowances = current_allowances
            
            # Update current individual allowance fields
            record.current_housing_allowance = current_individual.get('housing_allowance', 0.0)
            record.current_transportation_allowance = current_individual.get('transportation_allowance', 0.0)
            record.current_meal_allowance = current_individual.get('meal_allowance', 0.0)
            record.current_mobile_internet_allowance = current_individual.get('mobile_internet_allowance', 0.0)
            record.current_other_allowances = current_individual.get('other_allowances', 0.0)
            record.current_traveling_allowance = current_individual.get('traveling_allowance', 0.0)
            record.current_car_allowance = current_individual.get('car_allowance', 0.0)
            
            # Set default values for new fields if they're not set
            if not record.new_salary:
                record.new_salary = current_salary
            if not record.new_housing_allowance:
                record.new_housing_allowance = current_individual.get('housing_allowance', 0.0)
            if not record.new_transportation_allowance:
                record.new_transportation_allowance = current_individual.get('transportation_allowance', 0.0)
            if not record.new_meal_allowance:
                record.new_meal_allowance = current_individual.get('meal_allowance', 0.0)
            if not record.new_mobile_internet_allowance:
                record.new_mobile_internet_allowance = current_individual.get('mobile_internet_allowance', 0.0)
            if not record.new_other_allowances:
                record.new_other_allowances = current_individual.get('other_allowances', 0.0)
            if not record.new_traveling_allowance:
                record.new_traveling_allowance = current_individual.get('traveling_allowance', 0.0)
            if not record.new_car_allowance:
                record.new_car_allowance = current_individual.get('car_allowance', 0.0)
            
            # Calculate changes
            record.salary_change = record.new_salary - current_salary
            record.allowance_change = record.new_allowances - current_allowances
            record.total_change = record.salary_change + record.allowance_change
            
            # Calculate individual allowance changes
            record.housing_allowance_change = (record.new_housing_allowance or 0.0) - current_individual.get('housing_allowance', 0.0)
            record.transportation_allowance_change = (record.new_transportation_allowance or 0.0) - current_individual.get('transportation_allowance', 0.0)
            record.meal_allowance_change = (record.new_meal_allowance or 0.0) - current_individual.get('meal_allowance', 0.0)
            record.mobile_internet_allowance_change = (record.new_mobile_internet_allowance or 0.0) - current_individual.get('mobile_internet_allowance', 0.0)
            record.other_allowances_change = (record.new_other_allowances or 0.0) - current_individual.get('other_allowances', 0.0)
            record.traveling_allowance_change = (record.new_traveling_allowance or 0.0) - current_individual.get('traveling_allowance', 0.0)
            record.car_allowance_change = (record.new_car_allowance or 0.0) - current_individual.get('car_allowance', 0.0)
    
    def _auto_populate_individual_allowances(self):
        """Auto-populate individual allowance fields based on current contract distribution"""
        if not self.employee_id or not self.employee_id.contract_id:
            return
        
        try:
            current_allowances = self._get_employee_allowances(self.employee_id)
            if current_allowances <= 0:
                return
            
            current_individual = self._get_current_individual_allowances(self.employee_id)
            
            # Only populate if individual fields are not already set
            if not any([
                getattr(self, 'new_housing_allowance', 0.0),
                getattr(self, 'new_transportation_allowance', 0.0),
                getattr(self, 'new_meal_allowance', 0.0),
                getattr(self, 'new_mobile_internet_allowance', 0.0),
                getattr(self, 'new_other_allowances', 0.0),
                getattr(self, 'new_traveling_allowance', 0.0),
                getattr(self, 'new_car_allowance', 0.0)
            ]):
                # Distribute new allowances proportionally
                for field, current_value in current_individual.items():
                    if current_value > 0:
                        proportion = current_value / current_allowances
                        new_field = f'new_{field}'
                        if hasattr(self, new_field):
                            setattr(self, new_field, self.new_allowances * proportion)
        except Exception:
            pass
    
    @api.depends('new_housing_allowance', 'new_transportation_allowance', 'new_meal_allowance', 'new_mobile_internet_allowance', 'new_other_allowances', 'new_traveling_allowance', 'new_car_allowance')
    def _compute_new_allowances(self):
        """Compute the total new allowances based on individual allowances."""
        for record in self:
            # Get individual allowance fields
            new_housing = record.new_housing_allowance or 0.0
            new_transportation = record.new_transportation_allowance or 0.0
            new_traveling = record.new_traveling_allowance or 0.0
            new_car = record.new_car_allowance or 0.0
            new_meal = record.new_meal_allowance or 0.0
            new_mobile_internet = record.new_mobile_internet_allowance or 0.0
            new_other = record.new_other_allowances or 0.0
            
            # Sum up individual allowances to get the total new allowances
            record.new_allowances = new_housing + new_transportation + new_meal + new_mobile_internet + new_other + new_traveling + new_car
    
    @api.depends('current_salary', 'current_allowances', 'new_salary', 'new_allowances')
    def _compute_total_compensation(self):
        """Compute total compensation values for current and new amounts."""
        for record in self:
            record.current_total_compensation = (record.current_salary or 0.0) + (record.current_allowances or 0.0)
            record.new_total_compensation = (record.new_salary or 0.0) + (record.new_allowances or 0.0)
    
    @api.depends('department_id')
    def _compute_hr_managers(self):
        for record in self:
            # Try to find all HR managers using multiple approaches
            hr_managers = record._find_all_hr_managers()
            record.hr_manager_ids = hr_managers
    
    @api.depends('department_id')
    def _compute_ceo(self):
        for record in self:
            # Try to find CEO using multiple approaches
            ceo = record._find_ceo()
            record.ceo_id = ceo
    
    def _find_all_hr_managers(self):
        """Find all HR managers using HR Manager group strategy"""
        hr_managers = self.env['hr.employee']
        
        # Look for users with HR Manager group
        hr_users = self.env['res.users'].search([
            ('groups_id', 'in', self.env.ref('hr.group_hr_manager').id)
        ])
        for user in hr_users:
            if user.employee_id:
                hr_managers |= user.employee_id
        
        return hr_managers
    
    def _find_ceo(self):
        """Find CEO using hierarchy and group strategies"""
        # Strategy 1: Look for users with CEO Approver group
        try:
            ceo_users = self.env['res.users'].search([
                ('groups_id', 'in', self.env.ref('nexa_hr_salary_modification.group_ceo_approver').id)
            ])
            for user in ceo_users:
                if user.employee_id:
                    return user.employee_id
        except Exception as e:
            pass
        
        # Strategy 2: Look for employees with highest hierarchy (no parent)
        top_employees = self.env['hr.employee'].search([
            ('parent_id', '=', False)
        ])
        if top_employees:
            return top_employees[0]
        
        return False
    
    def _get_employee_salary(self, employee):
        """Safely get employee salary value from current contract"""
        try:
            if employee.contract_id and hasattr(employee.contract_id, 'wage'):
                return employee.contract_id.wage or 0.0
        except Exception:
            pass
        return 0.0
    
    def _get_employee_allowances(self, employee):
        """Safely get employee allowances value from contract"""
        try:
            if employee.contract_id:
                # Get individual allowance fields if they exist
                allowance_fields = [
                    'housing_allowance', 'transportation_allowance', 'meal_allowance',
                    'mobile_internet_allowance', 'other_allowances', 'traveling_allowance', 'car_allowance'
                ]
                
                total_allowances = 0.0
                for field in allowance_fields:
                    if hasattr(employee.contract_id, field):
                        total_allowances += employee.contract_id[field] or 0.0
                
                # If we found individual fields, return the sum
                if any(hasattr(employee.contract_id, field) for field in allowance_fields):
                    return total_allowances
                
                # Fallback to total_allowances field if individual fields don't exist
                elif hasattr(employee.contract_id, 'total_allowances'):
                    return employee.contract_id.total_allowances or 0.0
            
            # Final fallback to employee allowances field
            if hasattr(employee, 'allowances'):
                return employee.allowances or 0.0
                
        except Exception:
            pass
        return 0.0
    
    def _get_current_individual_allowances(self, employee):
        """Get current individual allowance values from contract"""
        allowances = {}
        try:
            if employee.contract_id:
                allowance_fields = [
                    'housing_allowance', 'transportation_allowance', 'meal_allowance',
                    'mobile_internet_allowance', 'other_allowances', 'traveling_allowance', 'car_allowance'
                ]
                
                for field in allowance_fields:
                    if hasattr(employee.contract_id, field):
                        allowances[field] = employee.contract_id[field] or 0.0
                    else:
                        allowances[field] = 0.0
        except Exception:
            pass
        
        # Set default values if no contract allowances found
        if not allowances:
            allowance_fields = [
                'housing_allowance', 'transportation_allowance', 'meal_allowance',
                'mobile_internet_allowance', 'other_allowances'
            ]
            for field in allowance_fields:
                allowances[field] = 0.0
        
        return allowances
    

    
    @api.model_create_multi
    def create(self, vals_list):
        # Handle both single and batch creation
        if not isinstance(vals_list, list):
            vals_list = [vals_list]
        
        records = self.env['nexa.hr.salary.modification']
        for vals in vals_list:
            # Check if user can create salary modifications for other employees
            if not self._can_create_modification(vals.get('employee_id')):
                raise UserError(_('You can only create salary modifications for yourself. Managers and HR managers can create modifications for other employees.'))
            
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('nexa.hr.salary.modification') or _('New')
            
            # Create the record
            record = super().create([vals])
            records |= record
        
        return records[0] if len(records) == 1 else records
    
    def _can_create_modification(self, employee_id):
        """Check if current user can create salary modification for the given employee"""
        if not employee_id:
            return False
        
        try:
            employee = self.env['hr.employee'].browse(employee_id)
            if not employee.exists():
                return False
                
            current_user = self.env.user
            
            # User can always create modifications for themselves
            if employee.user_id == current_user:
                return True
            
            # Check if user is HR manager
            if current_user.has_group('hr.group_hr_manager'):
                return True
            
            # Check if user is the employee's manager
            if employee.parent_id and employee.parent_id.user_id == current_user:
                return True
            
            # Check if user is in HR group (additional HR access)
            if current_user.has_group('hr.group_hr_user'):
                # HR users can create modifications for employees in their department
                if employee.department_id and current_user.employee_id and current_user.employee_id.department_id:
                    if employee.department_id == current_user.employee_id.department_id:
                        return True
            
            return False
            
        except Exception:
            return False
    
    def _can_view_modification(self):
        """Check if current user can view this salary modification record"""
        current_user = self.env.user
        
        # User can always view their own modifications
        if self.employee_id.user_id == current_user:
            return True
        
        # HR managers can view all
        if current_user.has_group('hr.group_hr_manager'):
            return True
        
        # HR users can view all
        if current_user.has_group('hr.group_hr_user'):
            return True
        
        # Any user can view their subordinates' modifications
        if self.manager_id and self.manager_id.user_id == current_user:
            return True
        
        return False
    
    def _can_manager_approve(self):
        """Check if current user can approve/reject as manager"""
        current_user = self.env.user
        
        # Check if user is HR manager (HR managers can also approve as managers)
        if current_user.has_group('hr.group_hr_manager'):
            return True
        
        # Check if user is the employee's direct manager
        if self.manager_id and self.manager_id.user_id == current_user:
            return True
        
        return False
    
    def _can_hr_approve(self):
        """Check if current user can approve/reject as HR"""
        current_user = self.env.user
        
        # Check if user is HR manager
        if current_user.has_group('hr.group_hr_manager'):
            return True
        
        # Check if user is one of the assigned HR managers
        if self.hr_manager_ids and current_user in self.hr_manager_ids.mapped('user_id'):
            return True
        
        return False
    
    def _can_ceo_approve(self):
        """Check if current user can approve/reject as CEO"""
        current_user = self.env.user
        
        # Check if user is the assigned CEO
        if self.ceo_id and self.ceo_id.user_id == current_user:
            return True
        
        # Check if user has CEO access rights group
        if current_user.has_group('nexa_hr_salary_modification.group_ceo_approver'):
            return True
        
        return False
    
    def _validate_next_state_users(self):
        """Validate that required users exist for the next state transition"""
        self.ensure_one()
        
        if self.state == 'draft':
            # Next state will be manager_approval or hr_approval
            if self.manager_id and self.manager_id.user_id:
                # Will go to manager_approval - manager user exists
                pass
            elif self.employee_id.user_id and self.employee_id.user_id.has_group('nexa_hr_salary_modification.group_ceo_approver'):
                # Will go to hr_approval - need to check HR managers exist
                if not self.hr_manager_ids or not any(hr.user_id for hr in self.hr_manager_ids):
                    raise UserError(_('No HR managers found. Please ensure HR managers are properly configured in the system.'))
            else:
                # This case is already handled in action_submit_manager_approval
                pass
                
        elif self.state == 'manager_approval':
            # Next state will be hr_approval - check HR managers exist
            if not self.hr_manager_ids or not any(hr.user_id for hr in self.hr_manager_ids):
                raise UserError(_('No HR managers found. Please ensure HR managers are properly configured in the system.'))
                
        elif self.state == 'hr_approval':
            # Next state will be ceo_approval - check CEO exists
            if not self.ceo_id or not self.ceo_id.user_id:
                # Try to find CEO using group
                ceo_users = self.env['res.users'].search([
                    ('groups_id', 'in', self.env.ref('nexa_hr_salary_modification.group_ceo_approver').id)
                ])
                if not ceo_users:
                    raise UserError(_('No CEO found. Please ensure a CEO is properly configured in the system or assign users to the CEO Approver group.'))
        
        # For ceo_approval state, next state is approved - no additional users needed
    
    @api.depends('state', 'manager_id', 'hr_manager_ids', 'ceo_id')
    def _compute_can_approve(self):
        """Compute whether current user can approve as manager, HR, or CEO"""
        current_user = self.env.user
        
        for record in self:
            # Check if user can approve as manager
            record.can_manager_approve = (
                record.state == 'manager_approval' and 
                record._can_manager_approve()
            )
            
            # Check if user can approve as HR
            record.can_hr_approve = (
                record.state == 'hr_approval' and 
                record._can_hr_approve()
            )
            
            # Check if user can approve as CEO
            record.can_ceo_approve = (
                record.state == 'ceo_approval' and 
                record._can_ceo_approve()
            )
    
    @api.depends('state', 'manager_id', 'employee_id')
    def _compute_can_submit_for_approval(self):
        """Compute whether the record can be submitted for approval"""
        for record in self:
            # Can submit if in draft state and either has manager or employee is in CEO group
            record.can_submit_for_approval = (
                record.state == 'draft' and (
                    (record.manager_id and record.manager_id.user_id) or
                    (record.employee_id.user_id and record.employee_id.user_id.has_group('nexa_hr_salary_modification.group_ceo_approver'))
                )
            )
    
    
    @api.constrains('employee_id', 'execution_date', 'new_salary', 'new_allowances')
    def _check_valid_values(self):
        for record in self:
            # Check if employee has a contract
            if not record.employee_id.contract_id:
                raise ValidationError(_('The selected employee must have an active contract to create salary modifications.'))
            
            if record.execution_date < fields.Date.today():
                raise ValidationError(_('Execution date cannot be in the past.'))
            
            if record.new_salary < 0:
                raise ValidationError(_('New salary cannot be negative.'))
            
            if record.new_allowances < 0:
                raise ValidationError(_('New allowances cannot be negative.'))
            
            # Check if computed salary change is not negative
            current_salary = record._get_employee_salary(record.employee_id)
            if record.new_salary < current_salary:
                raise ValidationError(_('New salary cannot be lower than current salary.'))
    
    def action_submit_manager_approval(self):
        self.ensure_one()
        
        # Validate that required users exist for the next state
        self._validate_next_state_users()
        
        # Check if employee has a direct manager
        if self.manager_id and self.manager_id.user_id:
            # Employee has a direct manager - go to manager approval
            self.write({'state': 'manager_approval'})
            self._create_approval_activity('manager')
            self._send_approval_notification('manager')
        elif self.employee_id.user_id and self.employee_id.user_id.has_group('nexa_hr_salary_modification.group_ceo_approver'):
            # Employee belongs to CEO group - skip manager approval and go to HR approval
            self.write({'state': 'hr_approval'})
            self._create_approval_activity('hr')
            self._send_approval_notification('hr')
        else:
            # No manager and not in CEO group - show error
            raise UserError(_('Employee must have a direct manager assigned or belong to the CEO group to submit for approval.'))
    
    def action_manager_approve(self):
        self.ensure_one()
        if not self._can_manager_approve():
            raise UserError(_('You are not authorized to approve this salary modification.'))
        
        # Validate that required users exist for the next state
        self._validate_next_state_users()
        
        self.write({
            'state': 'hr_approval',
            'manager_approval_status': 'approved',
            'manager_approval_date': fields.Datetime.now(),
            'manager_approval_user_id': self.env.user.id
        })
        # Mark manager activity as done
        self._mark_activity_done('manager', self.env.user.id)
        self._create_approval_activity('hr')
        self._send_approval_notification('hr')
    
    def action_manager_reject(self):
        self.ensure_one()
        if not self._can_manager_approve():
            raise UserError(_('You are not authorized to reject this salary modification.'))
        
        self.write({
            'state': 'rejected',
            'manager_approval_status': 'rejected',
            'manager_approval_date': fields.Datetime.now(),
            'manager_approval_user_id': self.env.user.id
        })
        # Mark manager activity as done
        self._mark_activity_done('manager', self.env.user.id)
        self._send_rejection_notification('manager')
    
    def action_hr_approve(self):
        self.ensure_one()
        if not self._can_hr_approve():
            raise UserError(_('You are not authorized to approve this salary modification.'))
        
        # Validate that required users exist for the next state
        self._validate_next_state_users()
        
        self.write({
            'state': 'ceo_approval',
            'hr_approval_status': 'approved',
            'hr_approval_date': fields.Datetime.now(),
            'hr_approval_user_id': self.env.user.id
        })
        # Mark HR activity as done
        self._mark_activity_done('hr', self.env.user.id)
        self._create_approval_activity('ceo')
        self._send_approval_notification('ceo')
    
    def action_hr_reject(self):
        self.ensure_one()
        if not self._can_hr_approve():
            raise UserError(_('You are not authorized to reject this salary modification.'))
        
        self.write({
            'state': 'rejected',
            'hr_approval_status': 'rejected',
            'hr_approval_date': fields.Datetime.now(),
            'hr_approval_user_id': self.env.user.id
        })
        # Mark HR activity as done
        self._mark_activity_done('hr', self.env.user.id)
        self._send_rejection_notification('hr')
    
    def action_ceo_approve(self):
        self.ensure_one()
        if not self._can_ceo_approve():
            raise UserError(_('You are not authorized to approve this salary modification.'))
        
        self.write({
            'state': 'approved',
            'ceo_approval_status': 'approved',
            'ceo_approval_date': fields.Datetime.now(),
            'ceo_approval_user_id': self.env.user.id
        })
        # Mark CEO activity as done
        self._mark_activity_done('ceo', self.env.user.id)
        self._apply_salary_modification()
        self._send_approval_notification('final')
    
    def action_ceo_reject(self):
        self.ensure_one()
        if not self._can_ceo_approve():
            raise UserError(_('You are not authorized to reject this salary modification.'))
        
        self.write({
            'state': 'rejected',
            'ceo_approval_status': 'rejected',
            'ceo_approval_date': fields.Datetime.now(),
            'ceo_approval_user_id': self.env.user.id
        })
        # Mark CEO activity as done
        self._mark_activity_done('ceo', self.env.user.id)
        self._send_rejection_notification('ceo')
    
    def _create_approval_activity(self, approval_type):
        """Create activity for approval process"""
        self.ensure_one()
        try:
            # Get or create activity type
            activity_type = self._get_or_create_activity_type()
            
            if approval_type == 'manager' and self.manager_id and self.manager_id.user_id:
                activity = self.activity_schedule(
                    activity_type.name,
                    user_id=self.manager_id.user_id.id,
                    summary=_('Salary Modification Approval Required'),
                    note=_('Please review and approve the salary modification for %s') % self.employee_id.name
                )
            elif approval_type == 'hr' and self.hr_manager_ids:
                # Create activities for all HR managers
                for hr_manager in self.hr_manager_ids:
                    if hr_manager.user_id:
                        activity = self.activity_schedule(
                            activity_type.name,
                            user_id=hr_manager.user_id.id,
                            summary=_('HR Approval Required for Salary Modification'),
                            note=_('Please review and approve the salary modification for %s') % self.employee_id.name
                        )
            elif approval_type == 'ceo' and ((self.ceo_id and self.ceo_id.user_id) or self.env.user.has_group('nexa_hr_salary_modification.group_ceo_approver')):
                activity = self.activity_schedule(
                    activity_type.name,
                    user_id=(self.ceo_id.user_id.id if (self.ceo_id and self.ceo_id.user_id) else self.env.user.id),
                    summary=_('CEO Approval Required for Salary Modification'),
                    note=_('Please review and approve the salary modification for %s') % self.employee_id.name
                )
        except Exception as e:
            # Log error but don't fail the operation
            print(f"Error creating activity: {str(e)}")
            self.message_post(
                body=_('Error creating activity: %s') % str(e)
            )
    
    def _get_or_create_activity_type(self):
        """Get or create the activity type for salary modifications"""
        activity_type = self.env['mail.activity.type'].search([
            ('res_model', '=', 'nexa.hr.salary.modification'),
            ('name', '=', 'Salary Modification Approval')
        ], limit=1)
        
        if not activity_type:
            activity_type = self.env['mail.activity.type'].create({
                'name': 'Salary Modification Approval',
                'summary': 'Salary Modification Approval Required',
                'category': 'default',
                'res_model': 'nexa.hr.salary.modification',
                'sequence': 10,
            })
        
        return activity_type
    
    def _mark_activity_done(self, approval_type, user_id=None):
        """Mark the activity as done for the specified approval type (both approved and rejected)"""
        self.ensure_one()
        try:
            # Get the default To-Do activity type
            activity_type = self.env.ref('mail.mail_activity_data_todo')
            
            # Build search domain
            domain = [
                ('res_model', '=', 'nexa.hr.salary.modification'),
                ('res_id', '=', self.id),
                ('activity_type_id', '=', activity_type.id),
                ('active', '=', True),
            ]
            
            # For HR approval, mark activities for all HR managers
            if approval_type == 'hr' and self.hr_manager_ids:
                hr_user_ids = self.hr_manager_ids.mapped('user_id.id')
                domain.append(('user_id', 'in', hr_user_ids))
            elif user_id:
                domain.append(('user_id', '=', user_id))
            
            # Find the activities
            activities = self.env['mail.activity'].search(domain)
            
            for activity in activities:
                activity.action_done()
                
        except Exception as e:
            # Log error but don't fail the operation
            print(f"Error marking activity as done: {str(e)}")
            self.message_post(
                body=_('Error marking activity as done: %s') % str(e)
            )
    
    def action_cancel(self):
        self.ensure_one()
        self.write({'state': 'cancelled'})
    
    def action_reset_to_draft(self):
        self.ensure_one()
        
        # Only allow reset from rejected or cancelled states
        if self.state not in ['rejected', 'cancelled']:
            raise UserError(_('Only rejected or cancelled salary modifications can be reset to draft.'))
        
        # Clear approval history fields
        reset_vals = {
            'state': 'draft',
            'manager_approval_status': False,
            'manager_approval_date': False,
            'manager_approval_user_id': False,
            'hr_approval_status': False,
            'hr_approval_date': False,
            'hr_approval_user_id': False,
            'ceo_approval_status': False,
            'ceo_approval_date': False,
            'ceo_approval_user_id': False,
        }
        
        self.write(reset_vals)
        
        # Post message about the reset
        self.message_post(
            body=_('Salary modification has been reset to draft by %s') % self.env.user.name
        )
    
    def _send_approval_notification(self, approval_type):
        self.ensure_one()
        try:
            if approval_type == 'manager':
                # Send notification to manager
                if self.manager_id and self.manager_id.user_id:
                    partner = self.manager_id.user_id.partner_id
                    subject = _('Salary Modification Approval Required')
                    body = _('Please review and approve the salary modification for %s') % self.employee_id.name
                    
                    # # Post message to the record
                    # self.message_post(
                    #     subject=subject,
                    #     body=body,
                    #     partner_ids=[partner.id] if partner else []
                    # )
                    
                    # Also send a direct message to the manager
                    if partner:
                        self.env['mail.message'].create({
                            'model': 'nexa.hr.salary.modification',
                            'res_id': self.id,
                            'message_type': 'notification',
                            'subject': subject,
                            'body': body,
                            'partner_ids': [(6, 0, [partner.id])],
                            'author_id': self.env.user.partner_id.id,
                        })
                        
            elif approval_type == 'hr':
                # Send notification to HR manager
                if self.hr_manager_ids:
                    # Send notification to all HR managers
                    for hr_manager in self.hr_manager_ids:
                        if hr_manager.user_id:
                            partner = hr_manager.user_id.partner_id
                            subject = _('HR Approval Required for Salary Modification')
                            body = _('Please review and approve the salary modification for %s') % self.employee_id.name
                            
                            # if partner:
                            #     self.message_post(
                            #         subject=subject,
                            #         body=body,
                            #         partner_ids=[partner.id]
                            #     )
            elif approval_type == 'ceo':
                # Send notification to CEO
                if self.ceo_id and self.ceo_id.user_id:
                    partner = self.ceo_id.user_id.partner_id
                    subject = _('CEO Approval Required for Salary Modification')
                    body = _('Please review and approve the salary modification for %s') % self.employee_id.name
                    
                    # if partner:
                    #     self.message_post(
                    #         subject=subject,
                    #         body=body,
                    #         partner_ids=[partner.id]
                    #     )
            else:  # final approval
                # Send notification to employee
                if self.employee_id.user_id:
                    partner = self.employee_id.user_id.partner_id
                    subject = _('Salary Modification Approved')
                    body = _('Your salary modification has been approved and will be effective from %s') % self.execution_date
                    
                    if partner:
                        self.message_post(
                            subject=subject,
                            body=body,
                            partner_ids=[partner.id]
                        )
        except Exception as e:
            # Log error but don't fail the operation
            self.message_post(
                body=_('Error sending notification: %s') % str(e)
            )
    
    def _send_rejection_notification(self, rejection_type):
        self.ensure_one()
        try:
            if self.employee_id.user_id:
                partner = self.employee_id.user_id.partner_id
                if rejection_type == 'manager':
                    subject = _('Salary Modification Rejected by Manager')
                    body = _('Your salary modification request has been rejected by your manager.')
                elif rejection_type == 'hr':
                    subject = _('Salary Modification Rejected by HR')
                    body = _('Your salary modification request has been rejected by HR.')
                else:  # ceo rejection
                    subject = _('Salary Modification Rejected by CEO')
                    body = _('Your salary modification request has been rejected by CEO.')
                
                if partner:
                    self.message_post(
                        subject=subject,
                        body=body,
                        partner_ids=[partner.id]
                    )
        except Exception as e:
            # Log error but don't fail the operation
            self.message_post(
                body=_('Error sending rejection notification: %s') % str(e)
            )
    
    def _apply_salary_modification(self):
        self.ensure_one()
        try:
            # Update contract wage if contract exists
            if self.contract_id and hasattr(self.contract_id, 'wage'):
                self.contract_id.write({'wage': self.new_salary})
            
            # Update contract allowances if they exist
            if self.contract_id:
                update_vals = {}
                
                # Update individual allowance fields
                allowance_fields = [
                    'housing_allowance', 'transportation_allowance', 'meal_allowance',
                    'mobile_internet_allowance', 'other_allowances'
                ]
                
                # Check if individual allowance fields exist and update them
                for field in allowance_fields:
                    if hasattr(self.contract_id, field):
                        # Use the specific new allowance field if set, otherwise keep current value
                        new_field = f'new_{field}'
                        if hasattr(self, new_field) and getattr(self, new_field, 0.0) > 0:
                            update_vals[field] = getattr(self, new_field)
                        else:
                            # If no specific new value, distribute proportionally
                            current_allowances = self._get_employee_allowances(self.employee_id)
                            if current_allowances > 0:
                                # Calculate proportional distribution
                                current_individual = self._get_current_individual_allowances(self.employee_id)
                                if current_individual[field] > 0:
                                    proportion = current_individual[field] / current_allowances
                                    update_vals[field] = self.new_allowances * proportion
                                else:
                                    update_vals[field] = 0.0
                            else:
                                update_vals[field] = 0.0
                
                # If we have values to update, write them
                if update_vals:
                    self.contract_id.write(update_vals)
                
                # Also update total_allowances if the field exists
                if hasattr(self.contract_id, 'total_allowances'):
                    # Trigger recomputation of total_allowances
                    self.contract_id._compute_total_allowances()
            
            # Update employee allowances if field exists (fallback)
            if hasattr(self.employee_id, 'allowances'):
                self.employee_id.write({'allowances': self.new_allowances})
            
            # Log the modification
            self.message_post(
                body=_('Salary modification applied: New Salary: %s, New Allowances: %s') % (
                    self.new_salary, self.new_allowances
                )
            )
        except Exception as e:
            # Log error but don't fail the operation
            self.message_post(
                body=_('Error applying salary modification: %s') % str(e)
            )
    
    def unlink(self):
        for record in self:
            if record.state not in ['draft', 'cancelled']:
                raise UserError(_('Cannot delete salary modification that is not in draft or cancelled state.'))
        return super().unlink()
    
    def _compute_all_fields(self):
        """Ensure all computed fields are computed before report generation"""
        for record in self:
            # Force computation of all computed fields
            record._compute_changes()
            record._compute_new_allowances()
            record._compute_total_compensation()
            record._compute_hr_managers()
            record._compute_ceo()
            record._compute_can_approve()
    
    @api.model
    def _get_report_values(self, docids, data=None):
        """Override to ensure computed fields are computed before report generation"""
        docs = self.browse(docids)
        # Ensure all computed fields are computed
        docs._compute_all_fields()
        return {
            'doc_ids': docids,
            'doc_model': self._name,
            'docs': docs,
        }
