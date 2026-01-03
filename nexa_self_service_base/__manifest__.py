# Module Developer: Ahmed Badr
{
    'name': "Nexa Self Services Portal",
    'version': '18.0',
    'category': 'HR',
    'summary': "Employee Self Service Portal",
    'author': "NEXA",
    'depends': [
        'hr',
    ],
    'data': [
        # 'security/ir.model.access.csv',
        'security/security.xml',
        'views/res_users.xml',
        'views/menu_views.xml',
        'views/portal_employee_cards.xml'
    ],
}
