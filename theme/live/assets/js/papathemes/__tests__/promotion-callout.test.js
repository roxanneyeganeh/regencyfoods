/* eslint-env jest */

import fs from 'fs';
import path from 'path';
import Handlebars from 'handlebars';
import { renderPromotionCallout } from '../featured-promotions';

const TEMPLATE_PATH = path.resolve(__dirname, '../../../../templates/components/products/promotion-callout.html');

/**
 * Stencil's `lang` resolves ICU plurals at render time; the wording itself is asserted
 * against lang/en.json in featured-promotions-config.test.js.
 */
function buildHandlebars() {
    const hbs = Handlebars.create();

    // Paper's `if` also accepts the {{#if a '===' b}} comparison form the partial uses.
    hbs.registerHelper('if', function ifHelper(...args) {
        const options = args.pop();
        let result;

        if (args.length === 3) {
            const [left, operator, right] = args;
            result = operator === '===' ? left === right : left !== right;
        } else {
            const value = args[0];
            result = Array.isArray(value) ? value.length > 0 : !!value;
        }

        return result ? options.fn(this) : options.inverse(this);
    });

    hbs.registerHelper('subtract', (a, b) => a - b);
    hbs.registerHelper('lang', (key, options) => {
        if (key !== 'products.featured_promotions.more_offers') {
            throw new Error(`Unexpected lang key: ${key}`);
        }
        return options.hash.count === 1 ? 'more offer' : 'more offers';
    });

    return hbs;
}

const hbs = buildHandlebars();
const template = hbs.compile(fs.readFileSync(TEMPLATE_PATH, 'utf8'));
const render = (context) => template(context).trim();
const normalise = (html) => html.replace(/\s+/g, ' ').replace(/>\s+/g, '>').replace(/\s+</g, '<').trim();

describe('promotion-callout.html', () => {
    it('renders nothing at all when the product has no promotions', () => {
        expect(render({ promotions: [], mode: 'compact' })).toBe('');
        expect(render({ mode: 'compact' })).toBe('');
    });

    it('shows only the top promotion on a card', () => {
        const html = render({ promotions: [{ text: 'Save 15%' }, { text: 'Free shipping' }], mode: 'compact' });

        expect(html).toContain('promotionCallout--compact');
        expect(html).toContain('Save 15%');
        expect(html).not.toContain('Free shipping');
    });

    it('uses the singular label when one promotion is hidden', () => {
        const html = render({ promotions: [{ text: 'A' }, { text: 'B' }], mode: 'compact' });

        expect(normalise(html)).toContain('+1 more offer');
    });

    it('uses the plural label when more than one is hidden', () => {
        const html = render({ promotions: [{ text: 'A' }, { text: 'B' }, { text: 'C' }], mode: 'compact' });

        expect(normalise(html)).toContain('+2 more offers');
    });

    it('omits the +N counter for a single promotion', () => {
        const html = render({ promotions: [{ text: 'A' }], mode: 'compact' });

        expect(html).not.toContain('promotionCallout-more');
    });

    it('keeps the +N counter outside the chip', () => {
        const html = normalise(render({ promotions: [{ text: 'A' }, { text: 'B' }], mode: 'compact' }));
        const item = html.match(/<div class="promotionCallout-item">.*?<\/div>/)[0];

        expect(item).not.toContain('promotionCallout-more');
    });

    it('lists every promotion in priority order on the PDP', () => {
        const html = render({ promotions: [{ text: 'first' }, { text: 'second' }, { text: 'third' }], mode: 'full' });

        expect(html).toContain('promotionCallout--full');
        expect(html.match(/<li class="promotionCallout-item">/g)).toHaveLength(3);
        expect(html.indexOf('first')).toBeLessThan(html.indexOf('second'));
        expect(html.indexOf('second')).toBeLessThan(html.indexOf('third'));
    });

    it('defaults to full mode when no mode is passed', () => {
        expect(render({ promotions: [{ text: 'A' }] })).toContain('promotionCallout--full');
    });

    it('escapes merchant-authored text', () => {
        const html = render({ promotions: [{ text: '<img src=x onerror="alert(1)">' }], mode: 'compact' });

        expect(html).not.toContain('<img');
        expect(html).toContain('&lt;img');
    });

    // Two shapes of callout on one page would style inconsistently.
    it('produces the same markup as the JS renderer in compact mode', () => {
        const promotions = [{ text: 'Save 15% on orders over $50' }, { text: 'Free shipping' }];

        expect(normalise(render({ promotions, mode: 'compact' })))
            .toBe(normalise(renderPromotionCallout(promotions, { mode: 'compact' })));
    });

    it('produces the same markup as the JS renderer in full mode', () => {
        const promotions = [{ text: 'Save 15%' }, { text: 'Free shipping' }];

        expect(normalise(render({ promotions, mode: 'full' })))
            .toBe(normalise(renderPromotionCallout(promotions, { mode: 'full' })));
    });
});
