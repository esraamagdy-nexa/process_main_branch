# Module Developer: Ahmed Badr
{
    'name': "Nexa HR Leave Return",
    'version': '18.0',
    'category': 'hr_holidays',
    'summary': "HR Management Leave Return",

    'description': """
            Management Early Returns for Leaves

            Features:
            - Automatically adjust leave end dates when employees return early
            - Track early return days and Track all changes
            - Approval workflow: Draft → HR Approval → Approved
            - Auto-create return records for leaves marked as "Require Return"
    """,
    'author': "NEXA",
    'depends': [
        'hr',
        'hr_holidays',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'data/data.xml',
        'views/hr_leave_views.xml',
        'views/hr_leave_type_views.xml',
        'views/hr_leave_return_views.xml',
        'reports/leave_return_report.xml',
        'reports/leave_return_en_template.xml',
        'reports/leave_return_ar_template.xml',
    ],
}

