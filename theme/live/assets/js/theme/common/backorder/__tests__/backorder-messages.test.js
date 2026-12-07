/**
 * @jest-environment jsdom
 */

/* eslint-env jest */

import BackorderMessages from '../backorder-messages';
import { findByBackorderMessageIdOrDefault } from '../backorder-utils';

const BACKORDER_MESSAGES = [
    { id: 1, message: 'Ships in 2-3 weeks', is_default: false },
    { id: 2, message: 'Ships when restocked', is_default: true },
];

const pageContext = () => ({
    quantityBackorderedMessage: '__QTY__ will be backordered',
    quantityMaxMessage: 'The maximum purchasable quantity is __QTY__',
    quantityMaxPicklistMessage: 'The maximum purchasable quantity for __NAME__ is __QTY__',
    backorderMessages: BACKORDER_MESSAGES,
});

/**
 * Render a product view carrying the backorder data attributes, and return its scope plus the
 * view model stub BackorderMessages needs (add to cart button, increments, quantity input).
 */
function renderProductView(attrs = {}, { id = 'product-1', stockLevel = 2, qty = 1 } = {}) {
    const dataAttrs = Object.keys(attrs)
        .map(name => `${name}="${attrs[name]}"`)
        .join(' ');

    $('body').append(`
        <div class="productView" id="${id}" ${dataAttrs}>
            <span data-product-stock>${stockLevel}</span>
            <div class="backorderNote backorderNote--main" data-backorder-note style="display:none;">
                <p data-backorder-prompt style="display:none;"></p>
                <p data-product-backordered style="display:none;">
                    <span data-qty-backordered-message></span>
                    <span data-backorder-message></span>
                </p>
            </div>
            <ul data-picklist-backorder-list style="display:none;"></ul>
            <div class="form-field form-field--increments">
                <input type="text" value="${qty}">
            </div>
            <input name="qty[]" value="${qty}">
            <button id="form-action-addToCart" type="submit">Add to Cart</button>
            <div class="alertBox productAttributes-message" style="display:none;">
                <p class="alertBox-message"></p>
            </div>
        </div>
    `);

    const $scope = $(`#${id}`);
    const getViewModel = () => ({
        $addToCart: $('#form-action-addToCart', $scope),
        $increments: $('.form-field--increments :input', $scope),
        quantity: { $input: $('[name="qty[]"]', $scope) },
    });

    return { $scope, getViewModel };
}

afterEach(() => {
    $('body').empty();
});

describe('findByBackorderMessageIdOrDefault', () => {
    it('prefers the message assigned to the product', () => {
        expect(findByBackorderMessageIdOrDefault(BACKORDER_MESSAGES, 1).message).toBe('Ships in 2-3 weeks');
    });

    it('falls back to the store default when the product has no assigned message', () => {
        expect(findByBackorderMessageIdOrDefault(BACKORDER_MESSAGES, null).message).toBe('Ships when restocked');
    });
});

describe('BackorderMessages context', () => {
    it('reads per-product values from the DOM scope', () => {
        const { $scope, getViewModel } = renderProductView({
            'data-product-available-on-hand': 2,
            'data-product-available-for-backorder': 8,
            'data-product-available-to-sell': 10,
            'data-product-unlimited-backorder': 'false',
            'data-product-show-quantity-on-backorder': 'true',
            'data-product-show-backorder-message': 'true',
        });
        const backorder = new BackorderMessages($scope, pageContext(), getViewModel);

        expect(backorder.context.availableOnHand).toBe(2);
        expect(backorder.context.availableForBackorder).toBe(8);
        expect(backorder.context.availableToSell).toBe(10);
        expect(backorder.context.unlimitedBackorder).toBe(false);
        expect(backorder.context.showQuantityOnBackorder).toBe(true);
    });

    it('leaves the page context as the fallback for attributes the scope does not carry', () => {
        const { $scope, getViewModel } = renderProductView({ 'data-product-available-to-sell': '' });
        const context = { ...pageContext(), availableToSell: 7 };
        const backorder = new BackorderMessages($scope, context, getViewModel);

        expect(backorder.context.availableToSell).toBe(7);
    });

    it('keeps each instance isolated so quick-view cannot read the page product', () => {
        const first = renderProductView({ 'data-product-available-on-hand': 2 }, { id: 'product-1' });
        const second = renderProductView({ 'data-product-available-on-hand': 50 }, { id: 'product-2' });
        const sharedContext = pageContext();

        const pageBackorder = new BackorderMessages(first.$scope, sharedContext, first.getViewModel);
        const quickViewBackorder = new BackorderMessages(second.$scope, sharedContext, second.getViewModel);

        quickViewBackorder.updateContextFromResponse({ available_on_hand: 99 });

        expect(quickViewBackorder.context.availableOnHand).toBe(99);
        expect(pageBackorder.context.availableOnHand).toBe(2);
        expect(sharedContext.availableOnHand).toBeUndefined();
    });

    it('resolves the product view when the scope is a descendant of it', () => {
        const { $scope, getViewModel } = renderProductView({ 'data-product-available-to-sell': 4 });
        const $inner = $('<div data-also-bought-parent-scope></div>').appendTo($scope);
        const backorder = new BackorderMessages($inner, pageContext(), getViewModel);

        expect(backorder.context.availableToSell).toBe(4);
    });
});

describe('BackorderMessages quantity messaging', () => {
    const setup = (attrs, options) => {
        const { $scope, getViewModel } = renderProductView(attrs, options);
        const backorder = new BackorderMessages($scope, pageContext(), getViewModel);

        backorder.updateContextFromResponse({ backorder_message_id: 1 });

        return { $scope, backorder };
    };

    it('reports the part of the requested quantity that falls beyond on-hand stock', () => {
        const { $scope, backorder } = setup({
            'data-product-available-on-hand': 2,
            'data-product-available-for-backorder': 8,
            'data-product-available-to-sell': 10,
            'data-product-show-quantity-on-backorder': 'true',
            'data-product-show-backorder-message': 'true',
        });

        backorder.updateForQty(5);

        expect($('[data-qty-backordered-message]', $scope).text()).toBe('3 will be backordered');
        expect($('[data-backorder-message]', $scope).text()).toBe('Ships in 2-3 weeks');
        expect($('[data-product-backordered]', $scope).css('display')).not.toBe('none');
    });

    it('caps the backordered quantity at what may be backordered', () => {
        const { $scope, backorder } = setup({
            'data-product-available-on-hand': 2,
            'data-product-available-for-backorder': 3,
            'data-product-available-to-sell': 5,
            'data-product-show-quantity-on-backorder': 'true',
        });

        backorder.updateForQty(20);

        expect($('[data-qty-backordered-message]', $scope).text()).toBe('3 will be backordered');
    });

    it('backorders the whole quantity when on-hand stock drops to zero', () => {
        const { $scope, backorder } = setup({
            'data-product-available-on-hand': 6,
            'data-product-available-for-backorder': 8,
            'data-product-available-to-sell': 14,
            'data-product-show-quantity-on-backorder': 'true',
        }, { stockLevel: 6 });

        // The rendered stock line still shows the previous selection's 6; the response says 0.
        backorder.updateContextFromResponse({ available_on_hand: 0 });
        backorder.updateForQty(4);

        expect($('[data-qty-backordered-message]', $scope).text()).toBe('4 will be backordered');
    });

    it('renders nothing while the quantity is covered by on-hand stock', () => {
        const { $scope, backorder } = setup({
            'data-product-available-on-hand': 10,
            'data-product-available-for-backorder': 8,
            'data-product-available-to-sell': 18,
            'data-product-show-quantity-on-backorder': 'true',
            'data-product-show-backorder-message': 'true',
        });

        backorder.updateForQty(4);

        expect($('[data-qty-backordered-message]', $scope).text()).toBe('');
        expect($('[data-backorder-message]', $scope).text()).toBe('');
        expect($('[data-product-backordered]', $scope).css('display')).toBe('none');
    });

    it('shows the note panel only while it has a line to show', () => {
        const { $scope, backorder } = setup({
            'data-product-available-on-hand': 2,
            'data-product-available-for-backorder': 8,
            'data-product-available-to-sell': 10,
            'data-product-show-quantity-on-backorder': 'true',
        });
        const noteDisplay = () => $('[data-backorder-note]', $scope).css('display');

        backorder.updateForQty(1);
        expect(noteDisplay()).toBe('none');

        backorder.updateForQty(5);
        expect(noteDisplay()).not.toBe('none');
        expect($('.backorderNote-qty', $scope).text()).toBe('3');

        backorder.updateForQty(1);
        expect(noteDisplay()).toBe('none');
    });

    it('hides the availability prompt when nothing can be backordered', () => {
        const { $scope, backorder } = setup({
            'data-product-available-to-sell': 5,
            'data-product-available-for-backorder': 0,
            'data-product-show-backorder-availability-prompt': 'true',
            'data-product-backorder-availability-prompt': 'Backorders ship in 3 weeks',
        });

        backorder.updatePrompt();

        expect($('[data-backorder-prompt]', $scope).css('display')).toBe('none');
    });

    it('shows the availability prompt for a backorderable selection', () => {
        const { $scope, backorder } = setup({
            'data-product-available-to-sell': 5,
            'data-product-available-for-backorder': 5,
            'data-product-show-backorder-availability-prompt': 'true',
            'data-product-backorder-availability-prompt': 'Backorders ship in 3 weeks',
        });

        backorder.updatePrompt();

        expect($('[data-backorder-prompt]', $scope).text()).toBe('Backorders ship in 3 weeks');
        expect($('[data-backorder-prompt]', $scope).css('display')).not.toBe('none');
    });
});

describe('BackorderMessages sell limit', () => {
    it('blocks add-to-cart and explains the limit when the quantity exceeds available-to-sell', () => {
        const { $scope, getViewModel } = renderProductView({ 'data-product-available-to-sell': 4 });
        const backorder = new BackorderMessages($scope, pageContext(), getViewModel);

        backorder.updateAddToCartForQty(5);

        expect($('#form-action-addToCart', $scope).prop('disabled')).toBe(true);
        expect($('.productAttributes-message .alertBox-message', $scope).text())
            .toBe('The maximum purchasable quantity is 4');
    });

    it('re-enables add-to-cart once the quantity drops back into range', () => {
        const { $scope, getViewModel } = renderProductView({ 'data-product-available-to-sell': 4 });
        const backorder = new BackorderMessages($scope, pageContext(), getViewModel);

        backorder.updateAddToCartForQty(5);
        backorder.updateAddToCartForQty(3);

        expect($('#form-action-addToCart', $scope).prop('disabled')).toBe(false);
        expect($('.productAttributes-message', $scope).css('display')).toBe('none');
        expect($('.productAttributes-message', $scope).attr('data-qty-limit')).toBeUndefined();
    });

    it('never limits an unlimited-backorder product', () => {
        const { $scope, getViewModel } = renderProductView({
            'data-product-available-to-sell': 4,
            'data-product-unlimited-backorder': 'true',
        });
        const backorder = new BackorderMessages($scope, pageContext(), getViewModel);

        backorder.updateAddToCartForQty(500);

        expect($('#form-action-addToCart', $scope).prop('disabled')).toBe(false);
    });
});

describe('BackorderMessages.canSell', () => {
    it('treats an out-of-stock but backorderable selection as sellable', () => {
        const { $scope, getViewModel } = renderProductView({ 'data-product-available-to-sell': 5 });
        const backorder = new BackorderMessages($scope, pageContext(), getViewModel);

        expect(backorder.canSell({ instock: false })).toBe(true);
        expect(backorder.canSell({ instock: false, available_to_sell: 0 })).toBe(false);
        expect(backorder.canSell({ instock: true, available_to_sell: 0 })).toBe(true);
    });
});
