/** @odoo-module **/
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";

const originalActivityDashboard = registry.category("actions").get("activity_dashboard");

if (originalActivityDashboard) {
    // Access control methods
    originalActivityDashboard.prototype.getUserAccessLevel = async function() {
        const context = await this.orm.call('res.users', 'context_get', []);
        const userId = context.uid;
        
        const [hasOwnAccess, hasTeamAccess, hasAllAccess] = await Promise.all([
            this.orm.call('res.users', 'has_group', [userId, 'nx_activity_dashboard_mngmnt.group_activity_own']),
            this.orm.call('res.users', 'has_group', [userId, 'nx_activity_dashboard_mngmnt.group_activity_team']),
            this.orm.call('res.users', 'has_group', [userId, 'nx_activity_dashboard_mngmnt.group_activity_all'])
        ]);
        
        return {
            hasOwnAccess: hasOwnAccess || hasTeamAccess || hasAllAccess,
            hasTeamAccess: hasTeamAccess || hasAllAccess,
            hasAllAccess: hasAllAccess
        };
    };

    // Access check methods
    originalActivityDashboard.prototype.canSeeOwnActivities = function() {
        return this.userAccess?.hasOwnAccess || false;
    };

    originalActivityDashboard.prototype.canSeeTeamActivities = function() {
        return this.userAccess?.hasTeamAccess || false;
    };

    originalActivityDashboard.prototype.canSeeAllActivities = function() {
        return this.userAccess?.hasAllAccess || false;
    };

    // Setup override
    const originalSetup = originalActivityDashboard.prototype.setup;
    originalActivityDashboard.prototype.setup = function() {
        originalSetup?.call(this);
        this.userAccess = null;
        this.initializeAccessControl();
    };

    // Initialize access control
    originalActivityDashboard.prototype.initializeAccessControl = async function() {
        try {
            this.userAccess = await this.getUserAccessLevel();
        } catch (error) {
            console.error('Error initializing access control:', error);
            this.userAccess = { hasOwnAccess: false, hasTeamAccess: false, hasAllAccess: false };
        }
    };

    // Navigation methods
    originalActivityDashboard.prototype.show_own_activities = async function(e) {
        e.stopPropagation();
        e.preventDefault();
        
        if (!this.canSeeOwnActivities()) {
            this.env.services.notification.add(_t("You don't have permission to view activities."), {
                type: 'warning'
            });
            return;
        }
        
        const context = await this.orm.call('res.users', 'context_get', []);
        this._openActivityWindow(_t("Own Activities"), [['user_id', '=', context.uid]]);
    };

    originalActivityDashboard.prototype.show_team_activities = async function(e) {
        e.stopPropagation();
        e.preventDefault();
        
        if (!this.canSeeTeamActivities()) {
            this.env.services.notification.add(_t("You don't have permission to view team activities."), {
                type: 'warning'
            });
            return;
        }
        
        const context = await this.orm.call('res.users', 'context_get', []);
        const currentUser = await this.orm.call('res.users', 'search_read', [], {
            domain: [['id', '=', context.uid]],
            fields: ['employee_id']
        });
        
        let teamUserIds = [context.uid];
        if (currentUser[0]?.employee_id) {
            const teamMembers = await this.orm.call('hr.employee', 'search_read', [], {
                domain: [['parent_id', '=', currentUser[0].employee_id[0]]],
                fields: ['user_id']
            });
            const teamIds = teamMembers.map(emp => emp.user_id[0]).filter(Boolean);
            teamUserIds = [...teamUserIds, ...teamIds];
        }
        
        this._openActivityWindow(_t("Team Activities"), [['user_id', 'in', teamUserIds]]);
    };

    originalActivityDashboard.prototype.show_all_activities = async function(e) {
        e.stopPropagation();
        e.preventDefault();
        
        if (!this.canSeeAllActivities()) {
            this.env.services.notification.add(_t("You don't have permission to view all activities."), {
                type: 'warning'
            });
            return;
        }
        
        this._openActivityWindow(_t("All Activities"), [['active', 'in', [true, false]]]);
    };

    // Helper method for opening activity windows
    originalActivityDashboard.prototype._openActivityWindow = function(name, domain) {
        const options = { on_reverse_breadcrumb: this.on_reverse_breadcrumb };
        this.env.services.action.doAction({
            name,
            type: 'ir.actions.act_window',
            res_model: 'mail.activity',
            view_mode: 'list,form',
            domain,
            views: [[false, 'list'], [false, 'form']],
            target: 'current'
        }, options);
    };
}