import { escapeHtml } from '../../../papathemes/utils';

// One escapeHtml in the theme — a second copy with slightly different rules is how a
// caller ends up on the wrong one.
export { escapeHtml };

/**
 * Resolve the backorder message assigned to a product, falling back to the store default.
 *
 * @param {Object[]} messages Store-level backorder messages ({ id, message, is_default })
 * @param {Number} id Backorder message id assigned to the product / picklist item
 * @returns {Object|undefined} The matching message object, or undefined when there is none
 */
export function findByBackorderMessageIdOrDefault(messages, id) {
    const assignedMessage = messages.find(m => m.id === id);
    const defaultMessage = messages.find(m => m.is_default);

    return assignedMessage || defaultMessage;
}

/**
 * Wrap the quantity inside a translated message so it can be emphasised. The template is escaped
 * first because it comes from the store's translations.
 *
 * @param {String} template Message template containing the __QTY__ placeholder
 * @param {Number} qty Backordered quantity
 * @returns {String} HTML string, for .html() rather than .text()
 */
export function formatBackorderedQty(template, qty) {
    const quantity = parseInt(qty, 10) || 0;

    return escapeHtml(template).replace('__QTY__', `<span class="backorderNote-qty">${quantity}</span>`);
}
