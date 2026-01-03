/** @odoo-module **/

import { DocumentsDetailsPanel } from "@documents/components/documents_details_panel/documents_details_panel";
import { formatDate } from "@web/core/l10n/dates";
import { patch } from "@web/core/utils/patch";

patch(DocumentsDetailsPanel.prototype, {
    /**
     * Format a date value for display.
     * In Odoo 18, record.data date fields are already luxon DateTime objects.
     * @param {DateTime|false} dateValue - luxon DateTime object or false
     * @returns {string} Formatted date or empty string
     */
    formatExpiryDate(dateValue) {
        if (!dateValue) {
            return "";
        }
        return formatDate(dateValue);
    },
});
