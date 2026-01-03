# Module Developer: Ahmed Badr
{
    'name': "Nexa HR Employee Termination & EOS",
    'version': '18.0',
    'category': 'hr',
    'summary': "HR Management Employee Termination & EOS",
    'description': """
            Employee Termination & EOS Management

            Features:
            - Multiple termination types with configurable rules
            - Flexible calculation methods (Simple or Tier)
            - Dynamic allowance configuration
            - Automatic EOS benefit calculation
            - Calculations service period (years, months, days)
            - Calculations Last month salary and unused leave payment
            - Compensatory bonus for special cases
            - Gender-specific rules support
            - Automated journal entries with detailed
            - Clearance workflow integration
            - Contract end date auto-update
            - Reports in English and Arabic
    """,
    'author': "NEXA",
    'depends': [
        'hr',
        'hr_contract',
        'hr_holidays',
        'nx_hr_employee_clearance',
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'data/data.xml',
        'data/hr_termination_cron.xml',
        'views/hr_termination_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_termination_type_views.xml',
        'views/hr_eos_rule_set_views.xml',
        'reports/termination_request_report.xml',
        'reports/termination_request_en_template.xml',
        'reports/termination_request_ar_template.xml',
    ],
}
