/* eslint-env jest */

import {
    disableFeaturedPromotions,
    extractFeaturedPromotions,
    featuredPromotionsQueryField,
    isFeaturedPromotionsSupported,
    isPromotionsFieldRejection,
    shouldRetryWithoutPromotions,
    renderPromotionCallout,
    renderPromotionCalloutForNode,
    resetFeaturedPromotionsSupport,
} from '../featured-promotions';

const nodeWith = (...promotions) => ({
    featuredPromotions: {
        edges: promotions.map(node => ({ node })),
    },
});

describe('featured-promotions', () => {
    beforeEach(() => {
        resetFeaturedPromotionsSupport();
    });

    describe('rollout guard', () => {
        it('asks for the field until the store refuses it', () => {
            expect(isFeaturedPromotionsSupported()).toBe(true);
            expect(featuredPromotionsQueryField()).toContain('featuredPromotions(first: 5)');
        });

        // A larger page is rejected outright and takes the whole query — and its products — with it.
        it('never asks for more than the connection ceiling of 5', () => {
            const first = Number(featuredPromotionsQueryField().match(/first:\s*(\d+)/)[1]);

            expect(first).toBeLessThanOrEqual(5);
        });

        it('drops the field for the rest of the session once disabled', () => {
            disableFeaturedPromotions();

            expect(isFeaturedPromotionsSupported()).toBe(false);
            expect(featuredPromotionsQueryField()).toBe('');
        });

        it('survives a sessionStorage that throws', () => {
            const descriptor = Object.getOwnPropertyDescriptor(window, 'sessionStorage');
            Object.defineProperty(window, 'sessionStorage', {
                configurable: true,
                get() { throw new Error('SecurityError'); },
            });

            expect(() => disableFeaturedPromotions()).not.toThrow();
            expect(isFeaturedPromotionsSupported()).toBe(true);

            Object.defineProperty(window, 'sessionStorage', descriptor);
        });
    });

    describe('shouldRetryWithoutPromotions', () => {
        it('recognises the pre-rollout refusal', () => {
            expect(shouldRetryWithoutPromotions({
                errors: [{ message: 'Cannot query field "featuredPromotions" on type "Product".' }],
            })).toBe(true);
        });

        it('recognises the alternative wording', () => {
            expect(shouldRetryWithoutPromotions({
                errors: [{ message: 'Unknown field featuredPromotions' }],
            })).toBe(true);
        });

        // This one never names the field, yet it is caused by it and kills the whole query.
        it('recognises a rejection that does not name the field at all', () => {
            expect(shouldRetryWithoutPromotions({
                errors: [{ message: "Argument 'first' cannot exceed 5" }],
            })).toBe(true);
        });

        it('retries an unrelated error that still left nothing to render', () => {
            expect(shouldRetryWithoutPromotions({ errors: [{ message: 'Not authorised' }] })).toBe(true);
        });

        // GraphQL returns partial data alongside resolver errors; re-fetching would discard it.
        it('keeps a partial response rather than discarding usable products', () => {
            expect(shouldRetryWithoutPromotions({
                data: { site: { products: { edges: [{ node: {} }] } } },
                errors: [{ message: 'Cannot resolve reviews' }],
            })).toBe(false);
        });

        it('does not retry a successful response', () => {
            expect(shouldRetryWithoutPromotions({ data: { site: {} } })).toBe(false);
            expect(shouldRetryWithoutPromotions({ data: {}, errors: [] })).toBe(false);
            expect(shouldRetryWithoutPromotions(null)).toBe(false);
        });
    });

    describe('isPromotionsFieldRejection', () => {
        it('recognises a store that does not know the field', () => {
            expect(isPromotionsFieldRejection({
                errors: [{ message: 'Cannot query field "featuredPromotions" on type "Product".' }],
            })).toBe(true);
        });

        // Other connections share these queries — persisting here disables promotions over their errors.
        it('ignores an argument limit raised by another connection', () => {
            expect(isPromotionsFieldRejection({
                errors: [{ message: "Argument 'first' cannot exceed 50" }],
            })).toBe(false);
        });

        // Persisting on these would switch callouts off for the whole session over a blip.
        it('does not treat a transient failure as a permanent refusal', () => {
            expect(isPromotionsFieldRejection({ errors: [{ message: 'Not authorised' }] })).toBe(false);
            expect(isPromotionsFieldRejection({ errors: [{ message: 'Internal server error' }] })).toBe(false);
            expect(isPromotionsFieldRejection(null)).toBe(false);
        });

        // Still retried, just not remembered — one probe per widget beats a permanent disable.
        it('leaves a non-field failure retryable but not persistent', () => {
            const resp = { data: null, errors: [{ message: "Argument 'first' cannot exceed 50" }] };

            expect(shouldRetryWithoutPromotions(resp)).toBe(true);
            expect(isPromotionsFieldRejection(resp)).toBe(false);
        });
    });

    describe('extractFeaturedPromotions', () => {
        it('sorts by priority, because GraphQL guarantees no edge order', () => {
            const promotions = extractFeaturedPromotions(nodeWith(
                { text: 'third', priority: 30 },
                { text: 'first', priority: 10 },
                { text: 'second', priority: 20 },
            ));

            expect(promotions.map(p => p.text)).toEqual(['first', 'second', 'third']);
        });

        it('drops promotions with no text and tolerates a missing connection', () => {
            expect(extractFeaturedPromotions(nodeWith({ text: '', priority: 1 }))).toEqual([]);
            expect(extractFeaturedPromotions({})).toEqual([]);
            expect(extractFeaturedPromotions(null)).toEqual([]);
        });
    });

    describe('renderPromotionCallout', () => {
        it('renders nothing for a product with no promotions', () => {
            expect(renderPromotionCallout([])).toBe('');
            expect(renderPromotionCallout(undefined)).toBe('');
        });

        it('shows only the top promotion in compact mode', () => {
            const html = renderPromotionCallout([{ text: 'Save 15%' }]);

            expect(html).toContain('promotionCallout--compact');
            expect(html).toContain('Save 15%');
            expect(html).not.toContain('promotionCallout-more');
        });

        it('uses the singular label when exactly one promotion is hidden', () => {
            const html = renderPromotionCallout([{ text: 'A' }, { text: 'B' }], {
                moreOfferLabel: 'more offer',
                moreOffersLabel: 'more offers',
            });

            expect(html).toContain('+1 more offer<');
        });

        it('uses the plural label for two or more hidden promotions', () => {
            const html = renderPromotionCallout([{ text: 'A' }, { text: 'B' }, { text: 'C' }], {
                moreOfferLabel: 'more offer',
                moreOffersLabel: 'more offers',
            });

            expect(html).toContain('+2 more offers<');
        });

        it('keeps the +N counter outside the chip so it cannot truncate the offer', () => {
            const html = renderPromotionCallout([{ text: 'A' }, { text: 'B' }]);
            const item = html.match(/<div class="promotionCallout-item">.*?<\/div>/)[0];

            expect(item).not.toContain('promotionCallout-more');
        });

        it('lists every promotion in full mode', () => {
            const html = renderPromotionCallout([{ text: 'A' }, { text: 'B' }], { mode: 'full' });

            expect(html).toContain('promotionCallout--full');
            expect(html.match(/<li class="promotionCallout-item">/g)).toHaveLength(2);
            expect(html.indexOf('>A<')).toBeLessThan(html.indexOf('>B<'));
        });

        it('escapes merchant text so a promotion callout cannot inject markup', () => {
            const html = renderPromotionCallout([{ text: '<img src=x onerror="alert(1)">' }]);

            expect(html).not.toContain('<img');
            expect(html).toContain('&lt;img src=x onerror=&quot;alert(1)&quot;&gt;');
        });

        it('escapes merchant text in full mode too', () => {
            const html = renderPromotionCallout([{ text: '<script>alert(1)</script>' }], { mode: 'full' });

            expect(html).not.toContain('<script>');
            expect(html).toContain('&lt;script&gt;');
        });
    });

    describe('renderPromotionCalloutForNode', () => {
        it('renders nothing when the merchant turned the setting off', () => {
            const node = nodeWith({ text: 'Save 15%', priority: 1 });

            expect(renderPromotionCalloutForNode(node, { showFeaturedPromotions: false })).toBe('');
            expect(renderPromotionCalloutForNode(node, {})).toBe('');
        });

        it('uses the labels injected by the layout template', () => {
            const node = nodeWith({ text: 'A', priority: 1 }, { text: 'B', priority: 2 });
            const html = renderPromotionCalloutForNode(node, {
                showFeaturedPromotions: true,
                featuredPromotionsMoreOfferLabel: 'autre offre',
                featuredPromotionsMoreOffersLabel: 'autres offres',
            });

            expect(html).toContain('+1 autre offre<');
        });
    });
});
