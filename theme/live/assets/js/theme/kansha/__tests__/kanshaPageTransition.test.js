/**
 * @jest-environment jsdom
 */

/* eslint-env jest */
/* eslint-disable no-underscore-dangle, no-unused-vars */

import { shouldIntercept, initPageTransition, dismissSplash } from '../kanshaPageTransition';

// ---------------------------------------------------------------------------
// Mocks & Workarounds
// ---------------------------------------------------------------------------

// jsdom doesn't implement matchMedia
Object.defineProperty(window, 'matchMedia', {
    writable: true,
    value: jest.fn().mockImplementation((query) => ({
        matches: false,
        media: query,
        addEventListener: jest.fn(),
        removeEventListener: jest.fn(),
    })),
});

/**
 * jsdom isTrusted workaround.
 *
 * jsdom exposes `isTrusted` via an internal implementation object stored on an
 * Event under a Symbol. That storage is not public API, so tests should avoid
 * depending on a hardcoded symbol name such as `Symbol(impl)`.
 *
 * Instead, detect the backing symbol by shape, cache it when found, and
 * degrade safely when jsdom changes its internals.
 */
let cachedImplSymbol;
let forceTrusted = false;

function getEventImplSymbol(event) {
    if (cachedImplSymbol && event[cachedImplSymbol]) {
        return cachedImplSymbol;
    }

    cachedImplSymbol = Object.getOwnPropertySymbols(event).find((symbol) => {
        const value = event[symbol];

        return value
            && typeof value === 'object'
            && 'isTrusted' in value;
    });

    return cachedImplSymbol;
}

function setTrustedEventForTest(event) {
    const eventImplSymbol = getEventImplSymbol(event);

    if (!eventImplSymbol) {
        return false;
    }

    const impl = event[eventImplSymbol];

    if (!impl || typeof impl !== 'object' || !('isTrusted' in impl)) {
        return false;
    }

    impl.isTrusted = true;

    return true;
}

// Must be registered BEFORE the module registers its capture handler
// (which happens when initPageTransition() is called).
document.addEventListener('click', (event) => {
    if (forceTrusted) {
        setTrustedEventForTest(event);
    }
}, true);

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function makeLink(href, attrs = {}) {
    const a = document.createElement('a');
    a.href = href;
    if (attrs.target) a.target = attrs.target;
    if (attrs.className) a.className = attrs.className;
    if (attrs.parentClass) {
        const parent = document.createElement('div');
        parent.className = attrs.parentClass;
        parent.appendChild(a);
        document.body.appendChild(parent);
    }
    if (attrs.noTransition) a.setAttribute('data-kansha-no-transition', '');
    if (attrs.download) a.setAttribute('download', '');
    return a;
}

function makeEvent(overrides = {}) {
    return {
        ctrlKey: false,
        metaKey: false,
        shiftKey: false,
        button: 0,
        defaultPrevented: false,
        ...overrides,
    };
}

/**
 * Dispatch a "trusted" click event on element.
 * Uses the jsdom impl symbol workaround (see above).
 */
function dispatchTrustedClick(element) {
    forceTrusted = true;
    const event = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 });
    element.dispatchEvent(event);
    forceTrusted = false;

    // Guard: if isTrusted could not be forced, fail fast with a clear message
    // instead of silently producing untrusted events that cause all capture-
    // phase tests to bail for non-obvious reasons.
    if (!event.isTrusted) {
        throw new Error('dispatchTrustedClick: could not force event.isTrusted — jsdom internals may have changed. Update setTrustedEventForTest().');
    }

    return event;
}

/**
 * Dispatch a trusted click and flush the deferred setTimeout(0) decision.
 */
function trustedClickAndFlush(element) {
    const event = dispatchTrustedClick(element);
    jest.advanceTimersByTime(1); // flush the deferred setTimeout(0)
    return event;
}

/**
 * Advance fake timers enough to flush a requestAnimationFrame callback
 * (Jest 30 fake timers mock rAF as a 16ms setTimeout internally).
 */
function flushRAF() {
    jest.advanceTimersByTime(20);
}

// ---------------------------------------------------------------------------
// shouldIntercept
// ---------------------------------------------------------------------------

describe('shouldIntercept', () => {
    afterEach(() => { document.body.innerHTML = ''; });

    it('returns true for a normal internal link click', () => {
        const link = makeLink('http://localhost/category/');
        expect(shouldIntercept(link, makeEvent())).toBe(true);
    });

    it('returns false for an external link', () => {
        const link = makeLink('https://example.com/page');
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for same-page anchor (same pathname + search + hash)', () => {
        const link = makeLink('http://localhost/#section');
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns true for same pathname but different search with hash', () => {
        const link = makeLink('http://localhost/?q=test#top');
        expect(shouldIntercept(link, makeEvent())).toBe(true);
    });

    it('returns false for same exact URL (no hash)', () => {
        const link = makeLink('http://localhost/');
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for target="_blank"', () => {
        const link = makeLink('http://localhost/page', { target: '_blank' });
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns true for target="_self"', () => {
        const link = makeLink('http://localhost/page', { target: '_self' });
        expect(shouldIntercept(link, makeEvent())).toBe(true);
    });

    it('returns false for Ctrl+click', () => {
        const link = makeLink('http://localhost/page');
        expect(shouldIntercept(link, makeEvent({ ctrlKey: true }))).toBe(false);
    });

    it('returns false for Meta+click (Cmd)', () => {
        const link = makeLink('http://localhost/page');
        expect(shouldIntercept(link, makeEvent({ metaKey: true }))).toBe(false);
    });

    it('returns false for Shift+click', () => {
        const link = makeLink('http://localhost/page');
        expect(shouldIntercept(link, makeEvent({ shiftKey: true }))).toBe(false);
    });

    it('returns false for Alt+click (Windows/Linux save-link-as gesture)', () => {
        const link = makeLink('http://localhost/page');
        expect(shouldIntercept(link, makeEvent({ altKey: true }))).toBe(false);
    });

    it('returns false for middle-click (button=1)', () => {
        const link = makeLink('http://localhost/page');
        expect(shouldIntercept(link, makeEvent({ button: 1 }))).toBe(false);
    });

    it('returns false for data-kansha-no-transition attribute', () => {
        const link = makeLink('http://localhost/page', { noTransition: true });
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for download attribute (file download)', () => {
        const link = makeLink('http://localhost/file.pdf', { download: true });
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for /checkout paths', () => {
        const link = makeLink('http://localhost/checkout');
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for non-http protocol hrefs', () => {
        const a = document.createElement('a');
        // eslint-disable-next-line no-script-url
        a.setAttribute('href', 'javascript:void(0)');
        expect(shouldIntercept(a, makeEvent())).toBe(false);
    });

    it('returns false for links inside a .modal', () => {
        const link = makeLink('http://localhost/page', { parentClass: 'modal' });
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for [data-faceted-search-facet] links (AJAX facet filtering)', () => {
        const link = makeLink('http://localhost/category?brand=acme');
        link.setAttribute('data-faceted-search-facet', '');
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('returns false for links inside #facetedSearch container', () => {
        const link = makeLink('http://localhost/category?price=0-50', { parentClass: '' });
        const container = document.createElement('div');
        container.id = 'facetedSearch';
        container.appendChild(link);
        document.body.appendChild(container);
        expect(shouldIntercept(link, makeEvent())).toBe(false);
    });

    it('does not check defaultPrevented (that is handled by the deferred decision)', () => {
        const link = makeLink('http://localhost/page');
        expect(shouldIntercept(link, makeEvent({ defaultPrevented: true }))).toBe(true);
    });
});

// ---------------------------------------------------------------------------
// initPageTransition
// ---------------------------------------------------------------------------

describe('initPageTransition', () => {
    let destroy;

    beforeEach(() => {
        document.documentElement.classList.remove(
            'kansha-splash',
            'kansha-splash-in',
            'kansha-splash-out',
        );
        document.documentElement.removeAttribute('aria-busy');
        document.body.innerHTML = '';
        sessionStorage.clear();
        jest.useFakeTimers();
    });

    afterEach(() => {
        if (typeof destroy === 'function') {
            destroy();
            destroy = null;
        }
        document.documentElement.classList.remove(
            'kansha-splash',
            'kansha-splash-in',
            'kansha-splash-out',
        );
        document.documentElement.removeAttribute('aria-busy');
        document.body.innerHTML = '';
        sessionStorage.clear();
        forceTrusted = false;
        jest.useRealTimers();
    });

    it('shows splash with fade-in animation via deferred decision (no preventDefault)', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/category/';
        document.body.appendChild(link);

        const event = trustedClickAndFlush(link);

        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);
        expect(document.documentElement.classList.contains('kansha-splash-in')).toBe(true);
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(false);
        // CRITICAL: event is NOT prevented — browser navigates naturally.
        expect(event.defaultPrevented).toBe(false);
    });

    it('does not show overlay for external links', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'https://other-site.com/page';
        document.body.appendChild(link);

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
    });

    it('deferred decision checks event.defaultPrevented after all handlers run', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/search?category=foo';
        document.body.appendChild(link);

        // Bubble-phase handler calls preventDefault AFTER capture handler
        // has already scheduled its deferred decision.
        link.addEventListener('click', (e) => e.preventDefault(), { once: true });

        const event = dispatchTrustedClick(link);
        expect(event.defaultPrevented).toBe(true);

        jest.advanceTimersByTime(1);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
    });

    it('resets navigating flag after defaultPrevented so a subsequent click still shows overlay', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/search?q=foo';
        document.body.appendChild(link);

        // First click: bubble handler calls preventDefault → overlay must NOT show
        link.addEventListener('click', (e) => e.preventDefault(), { once: true });
        dispatchTrustedClick(link);
        jest.advanceTimersByTime(1); // flush deferred decision

        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);

        // After the prevented click, navigating should be false → a second click must work
        const link2 = document.createElement('a');
        link2.href = 'http://localhost/page2/';
        document.body.appendChild(link2);

        trustedClickAndFlush(link2);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);
    });

    it('handles document-level delegated handlers (e.g. FacetedSearch) calling preventDefault', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/search?category=foo';
        document.body.appendChild(link);

        const docHandler = (e) => {
            if (e.target.closest('a') === link) e.preventDefault();
        };
        document.addEventListener('click', docHandler);

        const event = dispatchTrustedClick(link);
        expect(event.defaultPrevented).toBe(true);

        jest.advanceTimersByTime(1);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);

        document.removeEventListener('click', docHandler);
    });

    it('destroy() removes capture-phase listener immediately', () => {
        const d = initPageTransition();
        d(); // destroy immediately

        const link = document.createElement('a');
        link.href = 'http://localhost/page/';
        document.body.appendChild(link);

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
    });

    it('debounces rapid consecutive clicks (navigating flag)', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/page/';
        document.body.appendChild(link);

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);

        document.documentElement.classList.remove('kansha-splash', 'kansha-splash-in');

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
    });

    it('skips synthetic clicks (event.isTrusted === false)', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/page/';
        document.body.appendChild(link);

        // Default dispatchEvent events are untrusted in jsdom — no forceTrusted.
        const event = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 });
        link.dispatchEvent(event);
        jest.advanceTimersByTime(1);

        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
    });

    it('sets sessionStorage flag before showing overlay', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/category/';
        document.body.appendChild(link);

        trustedClickAndFlush(link);

        expect(sessionStorage.getItem('kansha-navigating')).toBe('1');
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);
    });

    it('dismisses entry-side overlay on init when .kansha-splash is present', () => {
        document.documentElement.classList.add('kansha-splash');
        document.documentElement.setAttribute('aria-busy', 'true');

        destroy = initPageTransition();

        // dismissSplash adds .kansha-splash-out synchronously (no rAF gap)
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(true);
        expect(document.documentElement.classList.contains('kansha-splash-in')).toBe(false);

        // Flush rAF + fade timeout to complete cleanup
        flushRAF();
        jest.advanceTimersByTime(350);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(false);
        expect(document.documentElement.hasAttribute('aria-busy')).toBe(false);
    });

    it('pagehide clears safety timer so it does not fire on real navigation', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/page/';
        document.body.appendChild(link);

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);

        window.dispatchEvent(new Event('pagehide'));

        // Advance past safety timeout — overlay stays (timer was cancelled)
        jest.advanceTimersByTime(6000);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);
    });

    it('safety timer dismisses stuck overlay after timeout', () => {
        destroy = initPageTransition();

        const link = document.createElement('a');
        link.href = 'http://localhost/page/';
        document.body.appendChild(link);

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);

        // Safety timer fires at 5000ms
        jest.advanceTimersByTime(5000);

        // dismissSplash rAF
        flushRAF();
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(true);

        jest.advanceTimersByTime(350);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
        expect(sessionStorage.getItem('kansha-navigating')).toBeNull();
    });

    it('InstantLoad detection skips overlay when .instantload-loading is present', () => {
        destroy = initPageTransition();

        const loadingEl = document.createElement('div');
        loadingEl.className = 'instantload-loading';
        document.body.appendChild(loadingEl);

        const link = document.createElement('a');
        link.href = 'http://localhost/page/';
        document.body.appendChild(link);

        trustedClickAndFlush(link);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
    });

    it('fades out stale splash on bfcache restore and cleans up sessionStorage', () => {
        destroy = initPageTransition();

        document.documentElement.classList.add('kansha-splash');
        sessionStorage.setItem('kansha-navigating', '1');

        const event = new Event('pageshow');
        Object.defineProperty(event, 'persisted', { value: true });
        window.dispatchEvent(event);

        expect(sessionStorage.getItem('kansha-navigating')).toBeNull();

        // .kansha-splash-out added synchronously by dismissSplash
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(true);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(true);

        // Flush rAF + fade for cleanup
        flushRAF();
        jest.advanceTimersByTime(350);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(false);
    });
});

// ---------------------------------------------------------------------------
// dismissSplash (standalone)
// ---------------------------------------------------------------------------

describe('dismissSplash', () => {
    beforeEach(() => {
        document.documentElement.classList.add('kansha-splash');
        document.documentElement.setAttribute('aria-busy', 'true');
        jest.useFakeTimers();
    });

    afterEach(() => {
        document.documentElement.classList.remove(
            'kansha-splash',
            'kansha-splash-in',
            'kansha-splash-out',
        );
        document.documentElement.removeAttribute('aria-busy');
        jest.useRealTimers();
    });

    it('fades out and removes splash classes after fade duration', () => {
        dismissSplash();

        // .kansha-splash-out added synchronously (no rAF gap)
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(true);
        expect(document.documentElement.classList.contains('kansha-splash-in')).toBe(false);

        // Flush rAF + fade timeout for cleanup
        flushRAF();
        jest.advanceTimersByTime(350);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(false);
        expect(document.documentElement.hasAttribute('aria-busy')).toBe(false);
    });

    it('removes immediately when prefers-reduced-motion is enabled', () => {
        window.matchMedia.mockImplementation((query) => ({
            matches: query === '(prefers-reduced-motion: reduce)',
            media: query,
            addEventListener: jest.fn(),
            removeEventListener: jest.fn(),
        }));

        dismissSplash();

        // .kansha-splash-out added synchronously
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(true);

        // reduce motion → rAF + inner timeout 0ms → fires immediately
        flushRAF();
        jest.advanceTimersByTime(1);
        expect(document.documentElement.classList.contains('kansha-splash')).toBe(false);
        expect(document.documentElement.classList.contains('kansha-splash-out')).toBe(false);

        // Reset matchMedia mock
        window.matchMedia.mockImplementation((query) => ({
            matches: false,
            media: query,
            addEventListener: jest.fn(),
            removeEventListener: jest.fn(),
        }));
    });
});
