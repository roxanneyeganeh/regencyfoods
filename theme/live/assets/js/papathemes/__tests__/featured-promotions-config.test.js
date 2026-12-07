/* eslint-env jest */

import config from '../../../../config.json';
import schema from '../../../../schema.json';
import schemaTranslations from '../../../../schemaTranslations.json';
import schemaTranslationsAll from '../../../../schemaTranslations-all.json';
import en from '../../../../lang/en.json';

/**
 * Config, schema, schema translations and lang drift apart silently — a missing key
 * shows up on the storefront as an empty string, never as an error. These assertions
 * are the only thing that fails loudly.
 */

const SETTING_IDS = ['show_featured_promotions', 'color_bg_featured_promotions', 'color_text_featured_promotions'];
const I18N_KEYS = [
    'i18n.FeaturedPromotions',
    'i18n.ShowFeaturedPromotions',
    'i18n.FeaturedPromotionTextColor',
    'i18n.FeaturedPromotionBackgroundColor',
];

const productSettings = schema.find(group => group.name === 'i18n.Products').settings;
const settingById = id => productSettings.find(setting => setting.id === id);

const channel = value => {
    const c = value / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
};
const luminance = (hex) => {
    const n = parseInt(hex.slice(1), 16);
    /* eslint-disable no-bitwise */
    return 0.2126 * channel((n >> 16) & 255) + 0.7152 * channel((n >> 8) & 255) + 0.0722 * channel(n & 255);
    /* eslint-enable no-bitwise */
};
const contrastRatio = (a, b) => {
    const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
};

describe('featured promotions theme settings', () => {
    it('declares every setting in config.json', () => {
        SETTING_IDS.forEach(id => expect(config.settings[id]).toBeDefined());
        expect(config.settings.show_featured_promotions).toBe(true);
    });

    it('exposes every setting in the Products section of schema.json', () => {
        expect(productSettings.some(s => s.content === 'i18n.FeaturedPromotions')).toBe(true);
        SETTING_IDS.forEach(id => expect(settingById(id)).toBeDefined());
    });

    it('reloads the preview on toggle, because the callout is server-rendered', () => {
        expect(settingById('show_featured_promotions').force_reload).toBe(true);
    });

    it('hides both colour pickers behind the checkbox', () => {
        ['color_bg_featured_promotions', 'color_text_featured_promotions'].forEach((id) => {
            expect(settingById(id).reference).toBe('show_featured_promotions');
            expect(settingById(id).reference_default).toBe(false);
        });
    });

    it('translates every schema label in both translation files', () => {
        const locales = Object.keys(schemaTranslations['i18n.ProductSaleBadges']);

        I18N_KEYS.forEach((key) => {
            expect(schemaTranslations[key]).toBeDefined();
            expect(schemaTranslationsAll[key]).toBeDefined();
            expect(Object.keys(schemaTranslations[key])).toEqual(locales);
            expect(schemaTranslationsAll[key]).toEqual(schemaTranslations[key]);
        });
    });

    it('ships the "+N more offers" string with both plural forms', () => {
        const message = en.products.featured_promotions.more_offers;

        expect(message).toContain('plural');
        expect(message).toContain('one {more offer}');
        expect(message).toContain('other {more offers}');
    });

    it('overrides both colours together in every variation that overrides either', () => {
        config.variations.forEach((variation) => {
            const settings = variation.settings || {};
            const overridden = ['color_bg_featured_promotions', 'color_text_featured_promotions']
                .filter(id => settings[id] !== undefined);

            expect(`${variation.name}:${overridden.length}`).toMatch(/:(0|2)$/);
        });
    });

    it('meets WCAG AA contrast in the base theme and every variation', () => {
        const palettes = [
            ['base', config.settings.color_text_featured_promotions, config.settings.color_bg_featured_promotions],
            ...config.variations.map(v => [
                v.name,
                (v.settings || {}).color_text_featured_promotions || config.settings.color_text_featured_promotions,
                (v.settings || {}).color_bg_featured_promotions || config.settings.color_bg_featured_promotions,
            ]),
        ];

        palettes.forEach(([name, text, background]) => {
            expect(`${name}:${contrastRatio(text, background) >= 4.5}`).toBe(`${name}:true`);
        });
    });
});
