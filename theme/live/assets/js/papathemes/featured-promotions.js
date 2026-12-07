/**
 * Featured Promotions for the widgets that query /graphql themselves. Server-rendered
 * cards read `featured_promotions` off the Stencil context instead — see
 * templates/components/products/promotion-callout.html.
 *
 * Anything wrong with this field takes the whole query down with it, so the widget loses
 * every product rather than just the callout. That is what the retry guard below exists for.
 */
import { escapeHtml } from './utils';

/** @type {string} sessionStorage key marking a store that rejected the field. */
const STORAGE_KEY = 'papathemes_featuredPromotionsUnsupported';

/** @type {string} Product-node selection. 5 is the API ceiling — a larger page is rejected outright and takes the whole query with it. */
const QUERY_FIELD = `
                                            featuredPromotions(first: 5) {
                                                edges {
                                                    node {
                                                        entityId
                                                        text
                                                        priority
                                                    }
                                                }
                                            }`;

function readStorage() {
    try {
        return window.sessionStorage.getItem(STORAGE_KEY);
    } catch (e) {
        // Safari private mode throws on sessionStorage access.
        return null;
    }
}

export function isFeaturedPromotionsSupported() {
    return readStorage() !== '1';
}

/** Remember, for this session, that the store rejected the field. */
export function disableFeaturedPromotions() {
    try {
        window.sessionStorage.setItem(STORAGE_KEY, '1');
    } catch (e) {
        // Losing the flag only costs another probe.
    }
}

/** Clear the flag. Exported for tests. */
export function resetFeaturedPromotionsSupport() {
    try {
        window.sessionStorage.removeItem(STORAGE_KEY);
    } catch (e) {
        // Nothing to clear.
    }
}

/** @returns {String} The selection to splice into a product node, or '' once the store has refused it. */
export function featuredPromotionsQueryField() {
    return isFeaturedPromotionsSupported() ? QUERY_FIELD : '';
}

/**
 * True when a request carrying the field came back with nothing to render, i.e. retry once
 * without it.
 *
 * @param {Object} resp Parsed GraphQL response
 * @returns {Boolean} Both halves are load-bearing: errors alone would discard the partial
 *   data GraphQL returns alongside unrelated resolver errors.
 */
export function shouldRetryWithoutPromotions(resp) {
    const hasErrors = Boolean(resp && Array.isArray(resp.errors) && resp.errors.length > 0);
    const hasUsableData = Boolean(resp && resp.data && resp.data.site);

    return hasErrors && !hasUsableData;
}

/**
 * True when the store does not know the field at all — the only failure worth remembering.
 *
 * @param {Object} resp Parsed GraphQL response
 * @returns {Boolean} Matches the field name and nothing else. Broadening it to generic
 *   messages catches the other connections sharing these queries, which would switch
 *   promotions off for the session over someone else's error.
 */
export function isPromotionsFieldRejection(resp) {
    if (!resp || !Array.isArray(resp.errors)) {
        return false;
    }
    return resp.errors.some(err => err
        && typeof err.message === 'string'
        && err.message.indexOf('featuredPromotions') > -1);
}

/**
 * Flatten a product node's featuredPromotions connection into a priority-ordered array.
 *
 * @param {Object} node Product node from the GraphQL response
 * @returns {Object[]} Sorted because GraphQL guarantees no edge order while the Stencil
 *   context arrives pre-sorted — unsorted, a product advertises different offers in two
 *   places on the same page.
 */
export function extractFeaturedPromotions(node) {
    const edges = node && node.featuredPromotions && node.featuredPromotions.edges;
    if (!Array.isArray(edges)) {
        return [];
    }
    return edges
        .map(edge => edge && edge.node)
        .filter(promotion => promotion && promotion.text)
        .sort((a, b) => (a.priority || 0) - (b.priority || 0));
}

/**
 * Build the callout markup. Mirrors promotion-callout.html — keep the two in step.
 *
 * @param {Object[]} promotions Ordered array from extractFeaturedPromotions()
 * @param {Object} [options] mode "compact" | "full", plus the singular and plural
 *   "more offer(s)" labels the layout template injects
 * @returns {String} HTML string
 */
export function renderPromotionCallout(promotions, { mode = 'compact', moreOfferLabel = 'more offer', moreOffersLabel = 'more offers' } = {}) {
    if (!Array.isArray(promotions) || promotions.length === 0) {
        return '';
    }

    if (mode === 'full') {
        const items = promotions
            .map(promotion => `<li class="promotionCallout-item"><span class="promotionCallout-text">${escapeHtml(promotion.text)}</span></li>`)
            .join('');
        return `<ul class="promotionCallout promotionCallout--full">${items}</ul>`;
    }

    const remaining = promotions.length - 1;
    const more = remaining > 0
        ? `<span class="promotionCallout-more">+${remaining} ${escapeHtml(remaining === 1 ? moreOfferLabel : moreOffersLabel)}</span>`
        : '';

    return '<div class="promotionCallout promotionCallout--compact">'
        + `<div class="promotionCallout-item"><span class="promotionCallout-text">${escapeHtml(promotions[0].text)}</span></div>`
        + `${more}</div>`;
}

/**
 * Node to callout HTML, honouring the theme setting.
 *
 * @param {Object} node Product node from the GraphQL response
 * @param {Object} [context] Page jsContext, for showFeaturedPromotions and the plural labels
 * @param {Object} [options] Passed through to renderPromotionCallout()
 * @returns {String} HTML string, '' when the merchant switched the callout off
 */
export function renderPromotionCalloutForNode(node, context = {}, options = {}) {
    if (!context.showFeaturedPromotions) {
        return '';
    }
    return renderPromotionCallout(extractFeaturedPromotions(node), {
        moreOfferLabel: context.featuredPromotionsMoreOfferLabel,
        moreOffersLabel: context.featuredPromotionsMoreOffersLabel,
        ...options,
    });
}

export default {};
