/**
 * Kansha Page Transition (v2 — capture-phase + deferred decision)
 *
 * Seamless splash overlay across a full navigation:
 * click → fade-in → server wait → new page paint. The splash is
 * painted via CSS pseudo-elements on <html> and is toggled by three
 * classes:
 *   - kansha-splash      (visible state, opacity:1 — base)
 *   - kansha-splash-in   (exit-side keyframe fade-in 0→1 over 200ms)
 *   - kansha-splash-out  (dismissal transitions opacity 1→0 over 300ms)
 *
 * Architecture — two phases per navigation:
 *
 * EXIT SIDE (this page → next page):
 *   1. Capture-phase click listener intercepts link clicks FIRST.
 *   2. setTimeout(0) defers the DECISION to after all bubble-phase handlers.
 *   3. Inside the deferred callback, checks event.defaultPrevented — if any
 *      handler (add-to-cart, quick-view, faceted search) already handled the
 *      click, the overlay is skipped entirely.
 *   4. If NOT prevented: sets sessionStorage flag, adds splash classes.
 *   5. Does NOT call event.preventDefault() or window.location.href —
 *      the browser follows the link naturally.
 *
 * ENTRY SIDE (new page arrives — owned by inline <head> script):
 *   1. Inline <head> script in base.html checks sessionStorage flag.
 *   2. If flag present: adds .kansha-splash (instant, no fade — overlay
 *      paints from first frame so content never flashes underneath).
 *   3. On DOMContentLoaded the inline script fades the overlay out itself,
 *      so the page is revealed as soon as the DOM is interactive — without
 *      waiting for images / iframes / the full window.load event.
 *   4. A 5-second hard timeout in the inline script guarantees cleanup if
 *      DOMContentLoaded never fires (edge case).
 *
 * This module (loaded later via the theme bundle) handles:
 *   1. Exit click — capture-phase + deferred decision (described above).
 *   2. Residual cleanup — if the overlay is still present when the module
 *      initialises (e.g. the inline script was blocked), dismiss it.
 *   3. bfcache restore — if the user hits Back and the browser restores
 *      a cached page with stale splash, dismiss it.
 *   4. Safety net — exit-side overlay auto-dismisses after 5 seconds if
 *      navigation is cancelled (CSP block, popup blocker).
 */

// ---------------------------------------------------------------------------
// Link Filtering
// ---------------------------------------------------------------------------

export function shouldIntercept(linkEl, event) {
    // Cheap checks first — fail fast before URL parsing.
    // altKey is included because on Windows/Linux Alt+click is the native
    // "save link as / download" gesture — intercepting it would break the
    // expected download behavior.
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return false;
    if (!linkEl.href) return false;
    if (linkEl.hasAttribute('download')) return false;
    if (linkEl.hasAttribute('data-kansha-no-transition')) return false;
    if (linkEl.target && linkEl.target !== '_self') return false;
    if (linkEl.closest('.modal')) return false;
    // AJAX-driven link areas that do client-side navigation via pushState
    // (not a real navigation) — we must NEVER intercept these, or the
    // overlay will flash and then be stranded when the URL changes without
    // a real document load. Primary case: Cornerstone faceted search uses
    // `[data-faceted-search-facet]` links that `urlUtils.goToUrl` handles
    // via `window.history.pushState` + a `statechange` event.
    //
    // This is a selector-based escape hatch — it does NOT depend on
    // document-level click listener registration order, so it still works
    // when FacetedSearch is loaded via a dynamic `import('./theme/category')`
    // chunk that resolves AFTER this module's click listener is installed.
    // See app.js → `pageClasses.category: () => import('./theme/category')`.
    if (linkEl.matches('[data-faceted-search-facet]')) return false;
    if (linkEl.closest('#facetedSearch')) return false;

    // URL parsing (most expensive) last.
    try {
        const url = new URL(linkEl.href);
        if (url.protocol !== 'https:' && url.protocol !== 'http:') return false;
        if (url.origin !== window.location.origin) return false;
        // Same pathname + search → anchor jump or exact same URL. Either
        // way it's not a real navigation, so don't show the overlay.
        if (url.pathname === window.location.pathname && url.search === window.location.search) return false;
        if (/^\/checkout/.test(url.pathname)) return false;
    } catch (_) {
        return false;
    }

    return true;
}

// ---------------------------------------------------------------------------
// Splash Dismissal
// ---------------------------------------------------------------------------

const SESSION_KEY = 'kansha-navigating';

/**
 * Read the dismissal fade-out duration from the CSS custom property defined
 * in base.html's inline <style>. Single source of truth — CSS, inline script,
 * and this module all read the same `--kansha-splash-fade-ms` value, so
 * there's no risk of desync between transition duration and cleanup timeout.
 */
function readFadeMs() {
    try {
        const raw = getComputedStyle(document.documentElement)
            .getPropertyValue('--kansha-splash-fade-ms')
            .trim();
        const n = parseFloat(raw);
        if (Number.isFinite(n) && n > 0) return n;
    } catch (_) { /* ignore — jsdom etc. */ }
    return 300; // safe fallback matching the inline style default
}

/**
 * Fade the splash overlay out and remove all classes.
 * Used for both entry-side dismissal and bfcache restore.
 * Idempotent — safe to call multiple times; subsequent calls are no-ops
 * until the current dismissal completes.
 */
export function dismissSplash() {
    const root = document.documentElement;
    // Quick bail if already dismissed or not showing at all.
    if (!root.classList.contains('kansha-splash')) return;
    // Prevent double-dismiss race (e.g. safety timer + bfcache restore).
    // Added SYNCHRONOUSLY (not inside rAF) so back-to-back calls reliably
    // no-op — there is no frame gap between the guard check and the flag set.
    if (root.classList.contains('kansha-splash-out')) return;
    root.classList.add('kansha-splash-out');
    root.classList.remove('kansha-splash-in');

    const mm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
    const reduce = mm ? mm.matches : false;

    requestAnimationFrame(() => {
        setTimeout(() => {
            root.classList.remove('kansha-splash', 'kansha-splash-out');
            root.removeAttribute('aria-busy');
        }, reduce ? 0 : readFadeMs());
    });
}

// ---------------------------------------------------------------------------
// Core
// ---------------------------------------------------------------------------

const SAFETY_TIMEOUT_MS = 5000;

export function initPageTransition() {
    const root = document.documentElement;

    // --- Entry-side: dismiss stale overlay from previous page ---
    // If the inline <head> script added .kansha-splash (because
    // sessionStorage had the navigating flag), dismiss it now.
    if (root.classList.contains('kansha-splash')) {
        dismissSplash();
    }

    // --- Exit-side: capture phase click intercept ---
    let navigating = false;
    let safetyTimer = null;

    function onClickCapture(event) {
        // Skip synthetic clicks (programmatic .click(), jQuery .trigger())
        if (!event.isTrusted) return;

        // Quick bail if already navigating
        if (navigating) return;

        const linkEl = event.target.closest ? event.target.closest('a[href]') : null;
        if (!linkEl || !shouldIntercept(linkEl, event)) return;

        // DEFER the decision to AFTER all handlers have processed the event.
        // setTimeout(0) queues a macrotask that runs after all capture and
        // bubble handlers finish. In browsers, each user click is a separate
        // task, so the flag is always released before the next click arrives.
        navigating = true;

        setTimeout(() => {
            // After all handlers: was it prevented?
            if (event.defaultPrevented) {
                navigating = false;
                return;
            }

            // Check for InstantLoad AJAX navigation
            if (document.querySelector('.instantload-loading')) {
                navigating = false;
                return;
            }

            // Set sessionStorage flag for the NEXT page's inline script
            try { sessionStorage.setItem(SESSION_KEY, '1'); } catch (_) { /* quota / private mode */ }

            // Show overlay on current page
            root.classList.remove('kansha-splash-out');
            root.classList.add('kansha-splash', 'kansha-splash-in');
            root.setAttribute('aria-busy', 'true');

            // NOTE: We do NOT call event.preventDefault() or window.location.href.
            // The browser's default link-follow action handles navigation naturally.

            // Safety net: if navigation is cancelled (CSP block, popup blocker),
            // the overlay would get stuck forever. Dismiss after timeout.
            // Clear any prior timer first to prevent orphaned timers.
            clearTimeout(safetyTimer);
            safetyTimer = setTimeout(() => {
                navigating = false;
                dismissSplash();
                try { sessionStorage.removeItem(SESSION_KEY); } catch (_) { /* ignore */ }
            }, SAFETY_TIMEOUT_MS);
        }, 0);
    }

    function onPageShow(event) {
        if (event.persisted) {
            // bfcache restore — clear navigating state and clean up
            navigating = false;
            clearTimeout(safetyTimer);
            try { sessionStorage.removeItem(SESSION_KEY); } catch (_) { /* ignore */ }

            if (root.classList.contains('kansha-splash')) {
                dismissSplash();
            }
        }
    }

    function onPageHide() {
        // Real navigation happening — safety timer no longer needed.
        // The next page's inline script will take over the overlay.
        clearTimeout(safetyTimer);
    }

    // Register listeners — capture phase for click, so we see the event
    // BEFORE any bubble-phase handler can preventDefault().
    document.addEventListener('click', onClickCapture, true);
    window.addEventListener('pageshow', onPageShow);
    window.addEventListener('pagehide', onPageHide);

    return function destroy() {
        document.removeEventListener('click', onClickCapture, true);
        window.removeEventListener('pageshow', onPageShow);
        window.removeEventListener('pagehide', onPageHide);
        clearTimeout(safetyTimer);
        navigating = false;
    };
}
