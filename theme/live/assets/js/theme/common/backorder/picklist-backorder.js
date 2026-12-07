import { findByBackorderMessageIdOrDefault, formatBackorderedQty } from './backorder-utils';

/**
 * Backorder and sell-limit handling for Product Pick List options, whose values are themselves
 * products and so carry their own stock, backorder allowance and backorder message. The
 * option-change response supplies `selected_picklist_options` and `picklist_products_details`.
 */
export default class PicklistBackorder {
    /**
     * @param {Object} $scope jQuery wrapped product view scope
     * @param {Object} context Per-instance backorder context
     */
    constructor($scope, context) {
        this.$scope = $scope;
        this.context = context;
        this.$list = $('[data-picklist-backorder-list]', $scope);
        this.lastData = null;
        this.detailsByProductId = new Map();
    }

    /**
     * Repaint the option notes from an option-change response.
     * @param {Object} data Product attribute data
     * @param {Number} mainQty Quantity the shopper requested for the main product
     */
    render(data, mainQty) {
        if (!this.$list.length) return;
        this.lastData = data;

        const selections = Array.isArray(data && data.selected_picklist_options)
            ? data.selected_picklist_options
            : [];
        const details = Array.isArray(data && data.picklist_products_details)
            ? data.picklist_products_details
            : [];

        const entries = details
            .filter(d => d && typeof d.product_id === 'number')
            .map(d => [d.product_id, d]);

        this.detailsByProductId = new Map(entries);

        this.paint(this.buildLines(selections, this.detailsByProductId, mainQty));
    }

    /**
     * Repaint from the last option-change response, for a new quantity.
     * @param {Number} mainQty Quantity the shopper requested for the main product
     */
    rerender(mainQty) {
        if (this.lastData) this.render(this.lastData, mainQty);
    }

    /**
     * Work out which selected options would be partly backordered at the requested quantity.
     *
     * @param {Object[]} selections Selected picklist options
     * @param {Map} detailsByProductId Stock details keyed by picklist product id
     * @param {Number} mainQty Quantity the shopper requested for the main product
     * @returns {{productId: Number, name: String, qty: Number}[]}
     */
    buildLines(selections, detailsByProductId, mainQty) {
        const lines = [];
        const requestedQty = parseInt(mainQty, 10) || 0;

        selections.forEach(sel => {
            if (!sel || sel.auto_adjust_inventory_flag !== true) return;
            if (typeof sel.product_id !== 'number') return;

            const detail = detailsByProductId.get(sel.product_id);
            if (!detail) return;
            if (detail.is_stock_tracked === false) return;
            if (detail.purchasable === false) return;

            const unlimited = detail.unlimited_backorder === true;
            const onHand = parseInt(detail.available_on_hand, 10) || 0;
            const availableForBackorder = unlimited
                ? Infinity
                : parseInt(detail.available_for_backorder, 10) || 0;
            const needsBackorder = requestedQty - Math.min(requestedQty, onHand);
            const backordered = Math.min(needsBackorder, availableForBackorder);

            if (backordered <= 0) return;

            const name = this.findAttributeName(sel.attribute_value_id);
            if (!name) return;

            lines.push({ productId: sel.product_id, name, qty: backordered });
        });

        return lines;
    }

    /**
     * Find the first selected option whose available-to-sell is below the requested quantity, so
     * add-to-cart can be blocked even while the main product still has stock.
     *
     * @param {Number} mainQty Quantity the shopper requested for the main product
     * @returns {{name: String, availableToSell: Number}|null}
     */
    getSellLimitViolation(mainQty) {
        if (!this.lastData) return null;

        const requestedQty = parseInt(mainQty, 10) || 0;
        if (requestedQty <= 0) return null;

        const selections = Array.isArray(this.lastData.selected_picklist_options)
            ? this.lastData.selected_picklist_options
            : [];

        return selections
            .map(sel => {
                const availableToSell = this.getSelectionSellLimit(sel);
                if (availableToSell === null || requestedQty <= availableToSell) return null;

                const name = this.findAttributeName(sel.attribute_value_id);

                return name ? { name, availableToSell } : null;
            })
            .find(Boolean) || null;
    }

    /**
     * Resolve one selection's available-to-sell limit, or null when it imposes none — not
     * stock-tracked, unlimited backorder, missing details, or a 0/unknown available-to-sell.
     *
     * @param {Object} sel A selected picklist option
     * @returns {Number|null}
     */
    getSelectionSellLimit(sel) {
        if (!sel || sel.auto_adjust_inventory_flag !== true) return null;
        if (typeof sel.product_id !== 'number') return null;

        const detail = this.detailsByProductId.get(sel.product_id);
        if (!detail) return null;
        if (detail.is_stock_tracked === false) return null;
        if (detail.purchasable === false) return null;
        if (detail.unlimited_backorder === true) return null;

        const availableToSell = parseInt(detail.available_to_sell, 10) || 0;

        return availableToSell > 0 ? availableToSell : null;
    }

    /**
     * Resolve the option's display name from the selected value's label.
     * @param {Number} attributeValueId Selected option value id
     * @returns {String} The option name, or '' when it cannot be resolved
     */
    findAttributeName(attributeValueId) {
        if (attributeValueId === undefined || attributeValueId === null) return '';

        const $optionLabel = $(`label[data-product-attribute-value="${attributeValueId}"]`, this.$scope);
        if (!$optionLabel.length) return '';

        const $field = $optionLabel.closest('[data-product-attribute="product-list"]');
        if (!$field.length) return '';

        const $attrLabel = $field.children('label').first();
        if (!$attrLabel.length) return '';

        const firstText = $attrLabel.contents()
            .filter((_, node) => node.nodeType === 3 && node.nodeValue.trim())
            .first();

        return firstText.length ? firstText.text().trim().replace(/:\s*$/, '') : '';
    }

    /**
     * Clone the option icon the product view renders once, keeping this markup in step with
     * components/common/backorder-icon.
     * @returns {Object} jQuery wrapped icon holder
     */
    buildIcon() {
        const $icon = $('<span>', { class: 'backorderNote-icon' });
        const $source = $('[data-backorder-option-icon]', this.$scope).first();

        if ($source.length) {
            $icon.html($source.html());
        }

        return $icon;
    }

    /**
     * Render one note per line, or hide the list when there is nothing to say.
     * @param {{productId: Number, name: String, qty: Number}[]} lines
     */
    paint(lines) {
        this.$list.empty();

        if (!lines.length) {
            this.$list.hide();
            return;
        }

        const showQty = this.context.showQuantityOnBackorder !== false;
        const qtyTemplate = this.context.quantityBackorderedMessage || '__QTY__ will be backordered';

        lines.forEach(({ name, qty, productId }) => {
            const qtyHtml = showQty ? formatBackorderedQty(qtyTemplate, qty) : '';
            const messageText = this.lookupBackorderMessage(productId);

            if (!qtyHtml && !messageText) return;

            const $li = $('<li>', { class: 'backorderNote backorderNote--option' });
            const $body = $('<div>', { class: 'backorderNote-body' });

            this.buildIcon().appendTo($li);
            $body.appendTo($li);

            $('<p>', { class: 'backorderNote-title' }).text(`${name}:`).appendTo($body);

            if (qtyHtml) {
                $('<p>', { class: 'backorderNote-line' }).html(qtyHtml).appendTo($body);
            }

            if (messageText) {
                $('<p>', { class: 'backorderNote-line' }).text(messageText).appendTo($body);
            }

            this.$list.append($li);
        });

        if (this.$list.children().length) {
            this.$list.show();
        } else {
            this.$list.hide();
        }
    }

    /**
     * @param {Number} productId Picklist product id
     * @returns {String} The store backorder message for that product, or ''
     */
    lookupBackorderMessage(productId) {
        const detail = this.detailsByProductId && this.detailsByProductId.get(productId);
        if (!detail) return '';

        const { backorderMessages, showBackorderMessage } = this.context;
        if (!showBackorderMessage) return '';
        if (!Array.isArray(backorderMessages)) return '';

        const messageObj = findByBackorderMessageIdOrDefault(backorderMessages, detail.backorder_message_id);

        return messageObj && messageObj.message ? messageObj.message : '';
    }
}
