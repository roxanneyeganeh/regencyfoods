/**
 * @jest-environment jsdom
 */

/* eslint-env jest */

import PicklistBackorder from '../picklist-backorder';

const CONTEXT = {
    showQuantityOnBackorder: true,
    showBackorderMessage: true,
    quantityBackorderedMessage: '__QTY__ will be backordered',
    backorderMessages: [
        { id: 7, message: 'Ships in 2-3 weeks', is_default: false },
        { id: 8, message: 'Ships when restocked', is_default: true },
    ],
};

const OPTION_VALUE_ID = 42;
const PICKLIST_PRODUCT_ID = 1001;

function renderPicklistOption() {
    $('body').append(`
        <div class="productView" id="scope">
            <div class="form-field" data-product-attribute="product-list">
                <label class="form-label">Product Pick List: <span data-option-value></span></label>
                <input type="radio" id="attribute_productlist_5_${OPTION_VALUE_ID}" checked>
                <label data-product-attribute-value="${OPTION_VALUE_ID}" for="attribute_productlist_5_${OPTION_VALUE_ID}">Extra battery</label>
            </div>
            <ul data-picklist-backorder-list style="display:none;"></ul>
        </div>
    `);

    return $('#scope');
}

const responseData = (detail = {}) => ({
    selected_picklist_options: [{
        product_id: PICKLIST_PRODUCT_ID,
        attribute_value_id: OPTION_VALUE_ID,
        auto_adjust_inventory_flag: true,
    }],
    picklist_products_details: [{
        product_id: PICKLIST_PRODUCT_ID,
        is_stock_tracked: true,
        purchasable: true,
        available_on_hand: 1,
        available_for_backorder: 5,
        available_to_sell: 6,
        unlimited_backorder: false,
        backorder_message_id: 7,
        ...detail,
    }],
});

afterEach(() => {
    $('body').empty();
});

describe('PicklistBackorder', () => {
    it('renders one note per selected option that would be partly backordered', () => {
        const $scope = renderPicklistOption();
        const picklist = new PicklistBackorder($scope, CONTEXT);

        picklist.render(responseData(), 4);

        const $items = $('[data-picklist-backorder-list] li', $scope);
        expect($items.length).toBe(1);
        expect($items.hasClass('backorderNote--option')).toBe(true);
        expect($('.backorderNote-title', $items).text()).toBe('Product Pick List:');
        expect($('.backorderNote-line', $items).map((i, el) => $(el).text()).get())
            .toEqual(['3 will be backordered', 'Ships in 2-3 weeks']);
        expect($('.backorderNote-qty', $items).text()).toBe('3');
    });

    it('renders nothing while on-hand stock covers the requested quantity', () => {
        const $scope = renderPicklistOption();
        const picklist = new PicklistBackorder($scope, CONTEXT);

        picklist.render(responseData({ available_on_hand: 10 }), 4);

        expect($('[data-picklist-backorder-list] li', $scope).length).toBe(0);
        expect($('[data-picklist-backorder-list]', $scope).css('display')).toBe('none');
    });

    it('reports the option that exhausts its own available-to-sell first', () => {
        const $scope = renderPicklistOption();
        const picklist = new PicklistBackorder($scope, CONTEXT);

        picklist.render(responseData(), 7);

        expect(picklist.getSellLimitViolation(7)).toEqual({ name: 'Product Pick List', availableToSell: 6 });
        expect(picklist.getSellLimitViolation(6)).toBeNull();
    });

    it('imposes no limit for options that are not stock tracked or allow unlimited backorder', () => {
        const $scope = renderPicklistOption();
        const picklist = new PicklistBackorder($scope, CONTEXT);

        picklist.render(responseData({ is_stock_tracked: false }), 100);
        expect(picklist.getSellLimitViolation(100)).toBeNull();

        picklist.render(responseData({ unlimited_backorder: true }), 100);
        expect(picklist.getSellLimitViolation(100)).toBeNull();
    });

    it('repaints for a new quantity from the last response', () => {
        const $scope = renderPicklistOption();
        const picklist = new PicklistBackorder($scope, CONTEXT);

        picklist.render(responseData(), 4);
        picklist.rerender(2);

        const $item = $('[data-picklist-backorder-list] li', $scope);
        expect($('.backorderNote-title', $item).text()).toBe('Product Pick List:');
        expect($('.backorderNote-qty', $item).text()).toBe('1');
    });
});
