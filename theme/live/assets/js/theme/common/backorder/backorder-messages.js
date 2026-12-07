import PicklistBackorder from './picklist-backorder';
import { findByBackorderMessageIdOrDefault, formatBackorderedQty } from './backorder-utils';

/**
 * Backorder messaging for the product view: backordered quantity, availability prompt, store
 * backorder message and the sell-limit guard on add-to-cart.
 *
 * Per-product values come from the product's own `.productView` DOM scope, never from the
 * page-level jsContext — that object is shared, so quick-view would read the page product's stock.
 */
export default class BackorderMessages {
    /**
     * @param {Object} $scope jQuery wrapped product view scope
     * @param {Object} context Page level jsContext
     * @param {Function} getViewModel Returns the product details view model (quantity, add to cart)
     */
    constructor($scope, context, getViewModel) {
        this.$scope = $scope;
        this.getViewModel = getViewModel;
        // Clone, never reference: updateContextFromResponse() would otherwise write one product's
        // stock into every other instance sharing the page context.
        this.context = { ...context, ...this.readContextFromScope() };
        this.picklistBackorder = new PicklistBackorder($scope, this.context);
        this.backorderedQty = 0;

        this.$note = $('[data-backorder-note]', $scope);
        this.$prompt = $('[data-backorder-prompt]', $scope);
        this.$container = $('[data-product-backordered]', $scope);
        this.$qtyMessage = $('[data-qty-backordered-message]', $scope);
        this.$message = $('[data-backorder-message]', $scope);
        this.promptVisible = this.$prompt.length > 0 && this.$prompt.attr('style') !== 'display:none;';
        this.linesVisible = false;
    }

    /** Hide the note panel while both the prompt and the quantity lines are empty. */
    updateNoteVisibility() {
        if (!this.$note.length) return;

        if (this.promptVisible || this.linesVisible) {
            this.$note.show();
        } else {
            this.$note.hide();
        }
    }

    /**
     * Resolve the `.productView` carrying the per-product data attributes — the scope itself on the
     * PDP, a descendant in quick-view, an ancestor under the also-bought layout.
     *
     * @returns {Object} jQuery wrapped `.productView`, empty when there is none
     */
    resolveProductView() {
        if (this.$scope.is('.productView')) {
            return this.$scope;
        }

        const $inner = this.$scope.find('.productView').first();

        return $inner.length ? $inner : this.$scope.closest('.productView');
    }

    /**
     * Read the per-product backorder settings off the DOM scope, dropping absent attributes so the
     * page context stays a fallback instead of being overridden with undefined.
     *
     * @returns {Object} A partial context overlay sourced from the DOM scope
     */
    readContextFromScope() {
        const $productView = this.resolveProductView();

        if (!$productView.length) {
            return {};
        }

        const readString = name => {
            const value = $productView.attr(name);

            return value === undefined || value === '' ? undefined : value;
        };
        const readInt = name => {
            const value = parseInt($productView.attr(name), 10);

            return Number.isNaN(value) ? undefined : value;
        };
        const readBool = name => {
            const value = readString(name);

            return value === undefined ? undefined : value === 'true';
        };

        const overlay = {
            availableOnHand: readInt('data-product-available-on-hand'),
            availableForBackorder: readInt('data-product-available-for-backorder'),
            availableToSell: readInt('data-product-available-to-sell'),
            unlimitedBackorder: readBool('data-product-unlimited-backorder'),
            showQuantityOnBackorder: readBool('data-product-show-quantity-on-backorder'),
            showBackorderAvailabilityPrompt: readBool('data-product-show-backorder-availability-prompt'),
            backorderAvailabilityPrompt: readString('data-product-backorder-availability-prompt'),
            showBackorderMessage: readBool('data-product-show-backorder-message'),
        };

        Object.keys(overlay).forEach(key => {
            if (overlay[key] === undefined) {
                delete overlay[key];
            }
        });

        return overlay;
    }

    /**
     * Capture the stock signals an option-change response carries for the selected variant.
     * @param {Object} data Product attribute data
     */
    updateContextFromResponse(data) {
        if (typeof data.available_on_hand === 'number') {
            this.context.availableOnHand = data.available_on_hand;
        } else if (typeof data.stock === 'number') {
            this.context.availableOnHand = data.stock;
        }
        if (typeof data.available_for_backorder === 'number') {
            this.context.availableForBackorder = data.available_for_backorder;
        }
        if (typeof data.available_to_sell === 'number') {
            this.context.availableToSell = data.available_to_sell;
        }
        if (typeof data.show_backorder_availability_prompt === 'boolean') {
            this.context.showBackorderAvailabilityPrompt = data.show_backorder_availability_prompt;
        }
        if (typeof data.backorder_availability_prompt === 'string') {
            this.context.backorderAvailabilityPrompt = data.backorder_availability_prompt;
        }
        if (typeof data.unlimited_backorder === 'boolean') {
            this.context.unlimitedBackorder = data.unlimited_backorder;
        }

        this.context.backorderMessageId = data.backorder_message_id === undefined
            ? null
            : data.backorder_message_id;
    }

    /**
     * Whether the selection can still be sold — a backorderable product is out of stock yet
     * purchasable, so `instock` alone is not enough.
     *
     * @param {Object} data Product attribute data
     * @returns {Boolean}
     */
    canSell(data) {
        const availableToSell = typeof data.available_to_sell === 'number'
            ? data.available_to_sell
            : parseInt(this.context.availableToSell, 10) || 0;

        return Boolean(data.instock) || availableToSell > 0;
    }

    /**
     * @returns {Number} Infinity when backorder is unlimited, 0 when unknown (callers read 0 as
     * "no limit set").
     */
    getAvailableToSell() {
        return this.context.unlimitedBackorder === true
            ? Infinity
            : parseInt(this.context.availableToSell, 10) || 0;
    }

    /** @returns {Number} Infinity when backorder is unlimited, 0 when unknown. */
    getAvailableForBackorder() {
        return this.context.unlimitedBackorder === true
            ? Infinity
            : parseInt(this.context.availableForBackorder, 10) || 0;
    }

    /** Show the store's availability prompt for a selection that can actually be backordered. */
    updatePrompt() {
        if (!this.$prompt.length) return;

        const promptText = this.context.backorderAvailabilityPrompt;
        const canBackorder = this.getAvailableToSell() > 0 && this.getAvailableForBackorder() > 0;

        this.promptVisible = Boolean(this.context.showBackorderAvailabilityPrompt && canBackorder && promptText);

        if (this.promptVisible) {
            this.$prompt.text(promptText).show();
        } else {
            this.$prompt.hide();
        }

        this.updateNoteVisibility();
    }

    /**
     * Render the "X will be backordered" line for the part of the quantity beyond on-hand stock.
     *
     * @param {Number} qty Requested quantity
     */
    updateQtyBackorderedMessage(qty) {
        if (!this.$container.length) return;

        // 0 is a real on-hand figure, so the context wins on any number — reinstating a `> 0` test
        // silently falls back to the stock line, which still holds the previous selection's count.
        const contextOnHand = parseInt(this.context.availableOnHand, 10);
        const stockFromDom = parseInt($('[data-product-stock]', this.$scope).first().text(), 10);
        let onHand = 0;

        if (!Number.isNaN(contextOnHand)) {
            onHand = contextOnHand;
        } else if (!Number.isNaN(stockFromDom)) {
            onHand = stockFromDom;
        }

        this.backorderedQty = Math.max(0, Math.min(qty - onHand, this.getAvailableForBackorder()));

        if (this.context.showQuantityOnBackorder !== false && this.backorderedQty > 0) {
            const template = this.context.quantityBackorderedMessage || '__QTY__ will be backordered';

            this.$qtyMessage.html(formatBackorderedQty(template, this.backorderedQty));
        } else {
            this.$qtyMessage.text('');
        }
    }

    /** Render the store backorder message, but only while part of the quantity is backordered. */
    updateBackorderMessage() {
        if (!this.$container.length) return;

        if (!this.backorderedQty || this.backorderedQty <= 0) {
            this.$message.text('');
            return;
        }

        const { showBackorderMessage, backorderMessages, backorderMessageId } = this.context;

        if (showBackorderMessage && Array.isArray(backorderMessages)) {
            const messageObj = findByBackorderMessageIdOrDefault(backorderMessages, backorderMessageId);

            if (messageObj) {
                this.$message.text(messageObj.message);
                return;
            }
        }

        this.$message.text('');
    }

    /** Show the quantity lines only when one of them carries text. */
    toggleContainer() {
        this.linesVisible = this.$qtyMessage.text().trim() !== '' || this.$message.text().trim() !== '';

        if (this.linesVisible) {
            this.$container.show();
        } else {
            this.$container.hide();
        }

        this.updateNoteVisibility();
    }

    /**
     * Block add-to-cart and explain why when the quantity exceeds what can be sold — the main
     * product's available-to-sell first, then any selected picklist option's.
     *
     * @param {Number} qty Requested quantity
     * @param {Object} passedViewModel Optional product details view model
     */
    updateAddToCartForQty(qty, passedViewModel) {
        const viewModel = passedViewModel || this.getViewModel();
        const $variantMessage = $('.productAttributes-message', this.$scope);
        const availableToSell = this.getAvailableToSell();

        if (availableToSell > 0 && qty > availableToSell) {
            const template = this.context.quantityMaxMessage || 'The maximum purchasable quantity is __QTY__';

            this.showQtyLimitMessage(viewModel, $variantMessage, template.replace('__QTY__', availableToSell));
            return;
        }

        const picklistLimit = this.picklistBackorder && this.picklistBackorder.getSellLimitViolation(qty);

        if (picklistLimit) {
            const template = this.context.quantityMaxPicklistMessage
                || 'The maximum purchasable quantity for __NAME__ is __QTY__';
            const message = template
                .replace('__NAME__', picklistLimit.name)
                .replace('__QTY__', picklistLimit.availableToSell);

            this.showQtyLimitMessage(viewModel, $variantMessage, message);
            return;
        }

        this.clearQtyLimitMessage(viewModel, $variantMessage, availableToSell > 0);
    }

    /** Disable add-to-cart and put the sell-limit message in the variant alert box. */
    showQtyLimitMessage(viewModel, $variantMessage, message) {
        viewModel.$addToCart.prop('disabled', true);
        $('.alertBox-message', $variantMessage).text(message);
        $variantMessage.attr('data-qty-limit', 'true').show();
    }

    /**
     * Drop a sell-limit message we set earlier and re-enable add-to-cart.
     *
     * @param {Object} viewModel Product details view model
     * @param {Object} $variantMessage jQuery wrapped variant alert box
     * @param {Boolean} reEnable Whether the main sell-limit is known
     */
    clearQtyLimitMessage(viewModel, $variantMessage, reEnable) {
        const hadQtyLimit = $variantMessage.attr('data-qty-limit') === 'true';

        // The increments guard is what keeps an out-of-stock button disabled here.
        if ((reEnable || hadQtyLimit) && !viewModel.$increments.prop('disabled')) {
            viewModel.$addToCart.prop('disabled', false);
        }

        if (hadQtyLimit) {
            $variantMessage.removeAttr('data-qty-limit').hide();
            $('.alertBox-message', $variantMessage).text('');
        }
    }

    /**
     * Repaint every backorder line for a quantity change, without a new server response.
     * @param {Number} qty Requested quantity
     * @param {Object} passedViewModel Optional product details view model
     */
    updateForQty(qty, passedViewModel) {
        this.updateQtyBackorderedMessage(qty);
        this.updateBackorderMessage();
        this.toggleContainer();
        this.picklistBackorder.rerender(qty);
        this.updateAddToCartForQty(qty, passedViewModel);
    }

    /**
     * Refresh the whole block from an option-change response.
     * @param {Object} data Product attribute data
     * @param {Number} qty Requested quantity
     * @param {Object} passedViewModel Optional product details view model
     */
    updateFromResponse(data, qty, passedViewModel) {
        this.updateContextFromResponse(data);
        this.updatePrompt();
        this.updateQtyBackorderedMessage(qty);
        this.updateBackorderMessage();
        this.toggleContainer();
        this.picklistBackorder.render(data, qty);
        this.updateAddToCartForQty(qty, passedViewModel);
    }
}
