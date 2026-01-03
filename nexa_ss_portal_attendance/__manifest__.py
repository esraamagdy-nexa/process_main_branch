# Module Developer: Ahmed Badr
{
    'name': "Nexa Portal Attendance",
    'version': '18.0',
    'category': 'HR',
    'summary': "Employee Attendance Portal Management",
    'description': """
            Employee Attendance Portal

            Features:
            - Self Check-In/Check-Out from portal.
            - Automatic GPS location capture on attendance.
            - Real-time working hours counter with live updates.
            - View attendance history with detailed records.
    """,
    'author': "NEXA",
    'depends': [
        'hr',
        'hr_attendance',
        'portal',
        'nexa_self_service_base',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/portal_attendance_security.xml',
        'views/portal_attendance_templates.xml',
    ],
}