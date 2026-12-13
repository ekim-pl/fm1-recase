// Runs before the deferred Globe script. Old localized URLs take precedence.
const wrapper = document.querySelector('.gtranslate_wrapper');
const preferred = wrapper.dataset.preferred;
// Globe calculates the flag positions from these sizes at initialization.
const compactGlobe = window.matchMedia('(max-width: 760px)').matches;
window.gtranslateSettings = {
    default_language: 'en',
    native_language_names: true,
    detect_browser_language: !preferred,
    languages: [
        'en', 'pl', 'de', 'fr', 'it', 'es', 'pt', 'nl', 'el', 'ro',
        'uk', 'sk', 'cs', 'hu', 'tr', 'ja', 'ko', 'zh-CN', 'zh-TW'
    ],
    globe_color: getComputedStyle(document.documentElement).getPropertyValue('--accent').trim(),
    globe_size: compactGlobe ? 30 : 40,
    flag_size: compactGlobe ? 24 : 32,
    horizontal_position: 'inline',
    wrapper_selector: '.gtranslate_wrapper'
};

// Keep product identifiers intact without changing links, code or section IDs.
const names = /\b(?:(?:M-VAVE )?FM-1(?: Recase)?|M-VAVE|Case Studio|OpenSCAD|OrcaSlicer|Snapmaker (?:Orca|U1|Artisan)|Anycubic (?:Kobra S1|Slicer Next))\b/g;
const walker = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
const matches = [];
while (walker.nextNode()) {
    const node = walker.currentNode;
    if (!node.parentElement.closest('code, pre, [translate="no"]') && node.data.search(names) >= 0) {
        matches.push(node);
    }
}
for (const node of matches) {
    const pieces = [];
    let start = 0;
    for (const match of node.data.matchAll(names)) {
        const name = document.createElement('span');
        name.translate = false;
        name.className = 'notranslate';
        name.textContent = match[0];
        pieces.push(node.data.slice(start, match.index), name);
        start = match.index + match[0].length;
    }
    node.replaceWith(...pieces, node.data.slice(start));
}

window.addEventListener('error', event => {
    if (event.target === window.gt_translate_script) wrapper.classList.add('unavailable');
}, true);

document.addEventListener('DOMContentLoaded', () => {
    const globe = wrapper.querySelector('.gglobe');
    if (!globe) return;

    // Globe renders a clickable span after its links. Put it first in tab order.
    wrapper.prepend(globe);
    globe.tabIndex = 0;
    globe.role = 'button';
    globe.setAttribute('aria-label', 'Translate page');
    globe.setAttribute('aria-expanded', 'false');
    wrapper.querySelectorAll('a[data-gt-lang]').forEach(link => {
        link.setAttribute('aria-label', link.title);
        link.lang = link.dataset.gtLang;
        const icon = link.querySelector('img');
        if (icon) icon.alt = '';
    });
    globe.addEventListener('click', () => {
        globe.setAttribute('aria-expanded', globe.getAttribute('aria-expanded') !== 'true');
    });
    wrapper.addEventListener('click', event => {
        if (event.target.closest('a[data-gt-lang]')) globe.setAttribute('aria-expanded', 'false');
    });
    document.addEventListener('click', event => {
        if (!wrapper.contains(event.target)) globe.setAttribute('aria-expanded', 'false');
    });
    wrapper.addEventListener('keydown', event => {
        if (event.target === globe && ['Enter', ' '].includes(event.key)) {
            event.preventDefault();
            globe.click();
        } else if (event.key === 'Escape' && globe.getAttribute('aria-expanded') === 'true') {
            globe.click();
            globe.focus();
        }
    });

    // A previous choice may already be loading the translator asynchronously.
    // Wait for that script before asking Globe to change the language.
    const choice = wrapper.querySelector('a[data-gt-lang="' + preferred + '"]');
    if (choice && !choice.classList.contains('gt-current-lang')) {
        if (window.gt_translate_script && !window.__GT?.translator) {
            window.gt_translate_script.addEventListener('load', () => choice.click(), {once: true});
        } else {
            choice.click();
        }
    }
});
