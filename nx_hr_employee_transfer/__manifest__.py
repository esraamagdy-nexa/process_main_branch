# Module Developer: Ahmed Badr
{
    'name': "Nexa HR Employee Transfer",

    'summary': "HR Employee Transfer (Projects & Departments)",

    'author': "NEXA",

    'category': 'hr',
    'version': '18.1',

    'depends': ['hr'],

    'data': [
        'security/ir.model.access.csv',
        'security/security.xml',
        'views/employee_transfer_views.xml',
        'views/hr_employee_views.xml',
        'data/data.xml',
    ],

}
