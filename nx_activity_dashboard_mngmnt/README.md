# NX Activity Dashboard Management

## Overview

**NX Activity Dashboard Management** is an advanced Odoo 18 module that extends the 3rd party activity dashboard (https://apps.odoo.com/apps/modules/18.0/activity_dashboard_mngmnt) with sophisticated access rights and team management capabilities. This module provides role-based activity filtering, enhanced security controls, and improved user experience for activity management.

## Features


### 🔐 **Access Rights Management**
- **Three-tier access system**: Own, Team, and All activities
- **Role-based permissions**: Users can only see activities based on their assigned access level
- **Hierarchical access**: Team managers can see their team's activities, administrators can see all activities
- **Security rules**: Automatic filtering based on user permissions

### 👥 **Team Management**
- **Team-based filtering**: Managers can view and manage their team members' activities
- **Employee hierarchy integration**: Uses Odoo's HR employee structure for team relationships
- **Dynamic team detection**: Automatically identifies team members based on employee hierarchy

### 📊 **Enhanced Dashboard**
- **Access-controlled cards**: Three main dashboard cards for different access levels
- **Visual indicators**: Clear icons and styling for different activity types
- **Responsive design**: Works seamlessly across desktop and mobile devices
- **Interactive elements**: Click-to-navigate functionality for each access level

### 🛠 **Technical Features**
- **Bug fixes**: Resolves KeyError issues in Odoo's core activity system
- **Performance optimization**: Efficient database queries for activity counts
- **Extensible architecture**: Easy to customize and extend
- **Backward compatibility**: Works with existing activity dashboard modules

## Installation

### Prerequisites
- Odoo 18.0 or later
- `activity_dashboard_mngmnt` module (dependency)
- `hr` module (for employee hierarchy)

### Installation Steps

1. **Copy the module** to your Odoo addons directory:
   ```bash
   cp -r nx_activity_dashboard_mngmnt /path/to/odoo/addons/
   ```

2. **Update the module list**:
   - Go to Apps → Update Apps List
   - Or restart your Odoo server

3. **Install the module**:
   - Go to Apps → Search for "NX Activity Dashboard Management"
   - Click Install

4. **Configure access rights**:
   - Go to Settings → Users & Companies → Groups
   - Assign users to appropriate groups:
     - `User: See Own Activities`
     - `Officer: Manage team activities`
     - `Administrator`

## Configuration

### Access Rights Setup

The module creates three security groups:

1. **User: See Own Activities** (`group_activity_own`)
   - Users can only see their own activities
   - Basic access level

2. **Officer: Manage team activities** (`group_activity_team`)
   - Includes own activities access
   - Can see team members' activities
   - Requires HR employee hierarchy setup

3. **Administrator** (`group_activity_all`)
   - Includes team activities access
   - Can see all activities in the system
   - Full administrative access

### User Assignment

To assign users to groups:

1. Go to **Settings → Users & Companies → Users**
2. Select a user
3. In the **Access Rights** tab, add the appropriate group
4. Save the user record

### Team Hierarchy Setup

For team functionality to work:

1. Go to **Employees** app
2. Set up employee hierarchy with parent-child relationships
3. Ensure users are linked to employees
4. Assign team managers to the `Officer: Manage team activities` group

## Usage

### Dashboard Access

Once installed and configured, users will see three new cards on the activity dashboard:

1. **Own Activities** 👤
   - Shows only the user's personal activities
   - Available to all users with basic access

2. **Team Activities** 👥
   - Shows activities of team members
   - Available to team managers and administrators

3. **All Activities** 🌐
   - Shows all activities in the system
   - Available only to administrators

### Navigation

- **Click any card** to view the corresponding activity list
- **Use filters** in the activity list to narrow down results
- **Create new activities** directly from the dashboard
- **Manage existing activities** with full CRUD operations

## Technical Details

### Module Structure

```
nx_activity_dashboard_mngmnt/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── mail_activity.py      # Activity model extensions
│   └── res_users.py          # User model fixes
├── views/
│   ├── activity_dashboard_views.xml
│   └── mail_activity_views.xml
├── security/
│   ├── ir.model.access.csv
│   └── security.xml
├── static/
│   ├── src/
│   │   ├── css/
│   │   │   └── dashboard.css
│   │   ├── js/
│   │   │   └── activity_dashboard.js
│   │   └── xml/
│   │       └── activity_dashboard_template.xml
│   └── description/
│       └── icon.png
└── README.md
```

### Key Components

#### Models
- **MailActivity**: Extended with access level detection and activity counting
- **ResUsers**: Fixed to handle activity state KeyErrors

#### Views
- **Activity Dashboard**: Enhanced with access-controlled navigation
- **Mail Activity Views**: Extended with user assignment field

#### Security
- **Access Rights**: Three-tier permission system
- **Record Rules**: Automatic filtering based on user access level
- **Group Hierarchy**: Implied permissions for higher access levels

#### Frontend
- **JavaScript**: Dynamic access control and navigation
- **CSS**: Enhanced styling for dashboard cards
- **XML Templates**: Extended dashboard template with new cards

### API Methods

#### `get_user_access_level()`
Returns the user's access level: 'none', 'own', 'team', or 'all'

#### `get_activity_counts_by_access()`
Returns activity counts based on user's access level:
```python
{
    'len_own': int,      # Own activities count
    'len_team': int,     # Team activities count  
    'len_all': int,      # All activities count
    'access_level': str  # User's access level
}
```

## Troubleshooting

### Common Issues

1. **"You don't have permission to view activities"**
   - **Solution**: Assign user to appropriate access group
   - **Check**: User → Access Rights → Activity Dashboard groups

2. **Team activities not showing**
   - **Solution**: Set up employee hierarchy in HR module
   - **Check**: Employee → Manager field is set correctly

3. **KeyError: 'False_count'**
   - **Solution**: This is fixed by the module's res_users.py override
   - **Note**: This was a core Odoo bug that this module resolves

### Debug Mode

To enable debug information:

1. Enable Developer Mode
2. Check browser console for JavaScript errors
3. Check Odoo logs for server-side errors

### Performance Optimization

For large datasets:

1. **Index optimization**: Ensure proper database indexes on user_id and state fields
2. **Caching**: Consider implementing activity count caching for better performance
3. **Pagination**: Use pagination for large activity lists

## Development

### Extending the Module

To add custom access levels:

1. **Add new group** in `security/security.xml`
2. **Update access detection** in `models/mail_activity.py`
3. **Add new dashboard card** in `static/src/xml/activity_dashboard_template.xml`
4. **Implement navigation** in `static/src/js/activity_dashboard.js`

### Customization Examples

#### Adding Department-based Access
```python
# In models/mail_activity.py
def get_user_access_level(self):
    user = self.env.user
    if user.has_group('nx_activity_dashboard_mngmnt.group_activity_department'):
        return 'department'
    # ... existing logic
```

#### Custom Dashboard Card
```xml
<!-- In static/src/xml/activity_dashboard_template.xml -->
<div class="col-sm-6 col-md-4">
    <div class="activity-dashboard-card nx-activity-dashboard-card"
         t-on-click="show_department_activities">
        <div class="activity-dashboard-card__icon-container d-flex">
            <i class="fa fa-building text-mauve"/>
        </div>
        <div class="dashboard-card__detail">
            <h2 class="head">Department Activities</h2>
        </div>
    </div>
</div>
```

## Support

### Documentation
- **Odoo Documentation**: [Official Odoo 18 Documentation](https://www.odoo.com/documentation/18.0/)
- **Module Documentation**: This README file
- **Code Comments**: Inline documentation in source files

### 🔗 **Key Links**
- [Activity Dashboard Base Module](https://apps.odoo.com/apps/modules/18.0/activity_dashboard_mngmnt) - The base module that this extends

### Contact
- **Developer**: Hassan Haridy
- **Company**: NEXA Solutions
- **Website**: https://www.nexa-solutions.com
- **License**: LGPL-3.0

### Contributing

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Test thoroughly**
5. **Submit a pull request**

## Changelog

### Version 18.0.1.0.0
- Initial release
- Three-tier access system implementation
- Team management integration
- Dashboard enhancement
- KeyError bug fixes
- Security rules implementation
- Frontend JavaScript extensions
- CSS styling improvements

## License

This module is licensed under LGPL-3.0. See the LICENSE file for details.

---

**Note**: This module extends the functionality of the base `activity_dashboard_mngmnt` module and requires it as a dependency. Ensure you have the base module installed before installing this extension.