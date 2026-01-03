/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onMounted } from "@odoo/owl";

export class StockCardReportBackend extends Component {
    static template = "nx_stock_card_report.StockCardReportBackendTemplate";
    
    setup() {
        super.setup();
        this.orm = useService("orm");
        this.actionService = useService("action");
        
        this.given_context = {};
        this.odoo_context = this.props.action.context;
        this.controller_url = this.props.action.context.url;
        
        if (this.props.action.context.context) {
            this.given_context = this.props.action.context.context;
        }
        this.given_context.active_id = 
            this.props.action.context.active_id || this.props.action.params.active_id;
        this.given_context.model = this.props.action.context.active_model || false;
        this.given_context.ttype = this.props.action.context.ttype || false;
        
        onMounted(() => this.get_html());
    }

    async get_html() {
        try {
            const result = await this.orm.call(
                this.given_context.model,
                "get_html",
                [this.given_context],
                { context: this.odoo_context }
            );
            this.html = result.html;
            this.render();
        } catch (error) {
            console.error("Error getting HTML:", error);
        }
    }

    render() {
        if (this.html) {
            const content = document.querySelector(".o_content");
            if (content) {
                content.innerHTML = this.html;
            }
        }
    }

    async print() {
        try {
            const result = await this.orm.call(
                this.given_context.model,
                "print_report",
                [this.given_context.active_id, "qweb-pdf"],
                { context: this.odoo_context }
            );
            this.actionService.doAction(result);
        } catch (error) {
            console.error("Error printing report:", error);
        }
    }

    async export() {
        try {
            const result = await this.orm.call(
                this.given_context.model,
                "print_report",
                [this.given_context.active_id, "xlsx"],
                { context: this.odoo_context }
            );
            this.actionService.doAction(result);
        } catch (error) {
            console.error("Error exporting report:", error);
        }
    }
}

registry.category("actions").add("nx_stock_card_report_backend", StockCardReportBackend);
