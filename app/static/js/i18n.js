/* Result Trail: language switcher for English, Hausa, Yorùbá and Igbo.

   English in the templates and scripts is the source text. This file translates the
   page in place: every text node, plus the placeholder, aria-label, title and alt
   attributes. A MutationObserver translates whatever the scripts add later
   (search results, drawers, toasts, map pop-ups), so page code keeps writing English.

   Strings live in /static/i18n/strings.js as { "English": { ha, yo, ig } }.
   A key with {name} matches text whose changing part is copied across as it is;
   {@name} also translates that part (a status, a field, a check message).

   Text inside script, style, pre, code, textarea, .mono and [translate="no"]
   is never touched, and only exact matches are translated, so names of states,
   wards, polling units and parties stay as they are. */
(function () {
  'use strict';

  const LANGS = [
    { code: 'en', name: 'English', short: 'EN' },
    { code: 'ha', name: 'Hausa',   short: 'HA' },
    { code: 'yo', name: 'Yorùbá',  short: 'YO' },
    { code: 'ig', name: 'Igbo',    short: 'IG' },
  ];
  const CODES = LANGS.map(l => l.code);
  const STORE = 'lang';
  const ATTRS = ['placeholder', 'aria-label', 'title', 'alt'];
  const SKIP = 'script,style,pre,code,textarea,noscript,.mono,[translate="no"]';
  const HAS_LETTER = /\p{L}/u;

  /* ---------- dictionary ---------- */
  const exact = new Map();
  const patterns = [];
  const escRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  for (const [key, val] of Object.entries(window.I18N_STRINGS || {})) {
    if (!/\{@?\w+\}/.test(key)) { exact.set(key, val); continue; }
    const names = [];
    const body = key.split(/(\{@?\w+\})/).map(part => {
      const m = part.match(/^\{(@?\w+)\}$/);
      if (m) { names.push(m[1]); return '(.+?)'; }
      return escRe(part);
    }).join('');
    const fixed = key.replace(/\{@?\w+\}/g, '').length;
    patterns.push({ re: new RegExp('^' + body + '$', 's'), names, val, fixed });
  }
  // Most specific first: "Result #{n} submitted · {@status}" must win over "Result #{n}".
  patterns.sort((a, b) => b.fixed - a.fixed);

  /* ---------- current language ---------- */
  function initial() {
    let saved = null;
    try { saved = localStorage.getItem(STORE); } catch (e) { /* private mode */ }
    if (CODES.includes(saved)) return saved;
    for (const l of navigator.languages || [navigator.language || '']) {
      const c = String(l).slice(0, 2).toLowerCase();
      if (CODES.includes(c)) return c;
    }
    return 'en';
  }
  let lang = initial();
  document.documentElement.lang = lang;
  if (lang !== 'en') document.documentElement.classList.add('i18n-pending');

  /* ---------- lookup ---------- */
  const missing = new Set();
  // Capitalise the first letter, stepping over a leading apostrophe (Hausa ’yan → ’Yan).
  const upperFirst = s => s.replace(/^([’']?)(\p{L})/u, (_, a, c) => a + c.toUpperCase());
  const lowerFirst = s => s.replace(/^([’']?)(\p{L})/u, (_, a, c) => a + c.toLowerCase());

  function exactOf(s) {
    const e = exact.get(s);
    return e && e[lang] != null ? e[lang] : null;
  }
  function patternOf(s) {
    for (const p of patterns) {
      const m = s.match(p.re);
      if (!m) continue;
      const out = p.val[lang];
      if (out == null) return null;
      return out.replace(/\{(@?\w+)\}/g, (all, name) => {
        const i = p.names.indexOf(name);
        if (i < 0) return all;
        const v = m[i + 1];
        return name[0] === '@' ? (lookup(v) ?? v) : v;
      });
    }
    return null;
  }
  // Ways of reading the same text, each with how to restore the case of the result:
  // as written; first letter's case flipped ("Under review" uses "under review");
  // underscores as spaces (missing_registered, pending_review).
  function variants(s) {
    const out = [[s, r => r]];
    const lo = lowerFirst(s), up = upperFirst(s);
    if (lo !== s) out.push([lo, upperFirst]);
    if (up !== s) out.push([up, lowerFirst]);
    if (s.includes('_')) out.push(...variants(s.replace(/_/g, ' ')));
    return out;
  }
  // Every exact entry is tried before any pattern, so "Missing information" finds its
  // own entry instead of the general "Missing {thing}".
  function lookup(s) {
    if (lang === 'en') return null;
    const vs = variants(s);
    for (const [v, fix] of vs) { const r = exactOf(v); if (r != null) return fix(r); }
    for (const [v, fix] of vs) { const r = patternOf(v); if (r != null) return fix(r); }
    return null;
  }
  function translate(text) {
    const m = text.match(/^(\s*)([\s\S]*?)(\s*)$/);
    const core = m[2];
    if (!core || !HAS_LETTER.test(core)) return text;
    const r = lookup(core);
    if (r == null) { if (lang !== 'en') missing.add(core); return text; }
    return m[1] + r + m[3];
  }
  // The page title reads "Page — Result Trail": translate each part on its own.
  const translateTitle = text => text.split(' — ').map(s => lookup(s) ?? s).join(' — ');

  /* ---------- applying to the DOM ---------- */
  const textSrc = new WeakMap();   // Text node -> { src, out }
  const attrSrc = new WeakMap();   // Element   -> { attr: { src, out } }

  const skipped = el => !el || !!el.closest(SKIP);

  function doText(node) {
    const el = node.parentElement;
    if (!el) return;
    const inTitle = el.tagName === 'TITLE';
    if (!inTitle && skipped(el)) return;
    let rec = textSrc.get(node);
    if (!rec || node.data !== rec.out) { rec = { src: node.data, out: node.data }; textSrc.set(node, rec); }
    const out = lang === 'en' ? rec.src : inTitle ? translateTitle(rec.src) : translate(rec.src);
    rec.out = out;
    if (node.data !== out) node.data = out;
  }
  function doAttr(el, name) {
    if (!el.hasAttribute(name) || skipped(el)) return;
    let recs = attrSrc.get(el);
    if (!recs) { recs = {}; attrSrc.set(el, recs); }
    const cur = el.getAttribute(name);
    let rec = recs[name];
    if (!rec || cur !== rec.out) { rec = recs[name] = { src: cur, out: cur }; }
    const out = lang === 'en' ? rec.src : translate(rec.src);
    rec.out = out;
    if (cur !== out) el.setAttribute(name, out);
  }
  function doElement(el) { for (const a of ATTRS) if (el.hasAttribute(a)) doAttr(el, a); }

  function walk(root) {
    if (root.nodeType === 3) { doText(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 9) return;
    if (root.nodeType === 1) {
      if (root.tagName !== 'TITLE' && skipped(root)) return;
      doElement(root);
    }
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (n.nodeType === 1 && n.tagName !== 'TITLE' && n.matches(SKIP)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    for (let n = tw.nextNode(); n; n = tw.nextNode()) n.nodeType === 3 ? doText(n) : doElement(n);
  }

  const observer = new MutationObserver(list => {
    for (const m of list) {
      if (m.type === 'childList') m.addedNodes.forEach(walk);
      else if (m.type === 'characterData') doText(m.target);
      else if (m.type === 'attributes') doAttr(m.target, m.attributeName);
    }
  });

  /* ---------- dates ----------
     Browsers ship few or no date formats for Hausa, Yorùbá and Igbo, so the month
     names are written out here: "14 Disamba 2026, 10:43". */
  const MONTHS = {
    ha: ['Janairu', 'Faburairu', 'Maris', 'Afirilu', 'Mayu', 'Yuni', 'Yuli', 'Agusta', 'Satumba', 'Oktoba', 'Nuwamba', 'Disamba'],
    yo: ['Ṣẹ́rẹ́', 'Èrèlè', 'Ẹrẹ̀nà', 'Ìgbé', 'Ẹ̀bibi', 'Òkúdu', 'Agẹmọ', 'Ògún', 'Owewe', 'Ọ̀wàrà', 'Bélú', 'Ọ̀pẹ̀'],
    ig: ['Jenụwarị', 'Febrụwarị', 'Machị', 'Eprel', 'Mee', 'Jun', 'Julaị', 'Ọgọọst', 'Septemba', 'Ọktoba', 'Novemba', 'Disemba'],
  };
  const pad = n => String(n).padStart(2, '0');
  function formatDate(d) {
    const m = MONTHS[lang];
    if (!m) return d.toLocaleString('en-NG', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
    return `${d.getDate()} ${m[d.getMonth()]} ${d.getFullYear()}, ${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }
  function refreshDates() {
    document.querySelectorAll('time[datetime][data-fmt]').forEach(t => {
      const d = new Date(t.getAttribute('datetime'));
      if (!isNaN(d)) t.textContent = formatDate(d);
    });
  }

  /* ---------- switching ---------- */
  function setLang(code) {
    if (!CODES.includes(code) || code === lang) { syncMenu(); return; }
    lang = code;
    try { localStorage.setItem(STORE, code); } catch (e) {}
    document.documentElement.lang = code;
    observer.disconnect();
    walk(document);
    refreshDates();
    start();
    syncMenu();
    document.dispatchEvent(new CustomEvent('langchange', { detail: { lang: code } }));
  }
  function start() {
    observer.observe(document.documentElement, {
      childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS
    });
  }

  /* ---------- the globe menu ---------- */
  let btn, menu;
  const items = () => [...menu.querySelectorAll('[role="menuitemradio"]')];
  function syncMenu() {
    if (!btn) return;
    const cur = LANGS.find(l => l.code === lang);
    btn.querySelector('.lang-code').textContent = cur.short;
    items().forEach(i => i.setAttribute('aria-checked', String(i.dataset.lang === lang)));
  }
  function openMenu(focusCurrent) {
    menu.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
    const target = items().find(i => i.dataset.lang === lang) || items()[0];
    if (focusCurrent) target.focus();
  }
  function closeMenu(returnFocus) {
    if (menu.hidden) return;
    menu.hidden = true;
    btn.setAttribute('aria-expanded', 'false');
    if (returnFocus) btn.focus();
  }
  function wireMenu() {
    btn = document.getElementById('langBtn');
    menu = document.getElementById('langMenu');
    if (!btn || !menu) return;
    syncMenu();
    btn.addEventListener('click', () => menu.hidden ? openMenu(true) : closeMenu(false));
    btn.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); openMenu(true); }
    });
    menu.addEventListener('click', e => {
      const item = e.target.closest('[role="menuitemradio"]');
      if (!item) return;
      setLang(item.dataset.lang);
      closeMenu(true);
    });
    menu.addEventListener('keydown', e => {
      const list = items(), i = list.indexOf(document.activeElement);
      const go = n => { e.preventDefault(); list[(n + list.length) % list.length].focus(); };
      if (e.key === 'ArrowDown') go(i + 1);
      else if (e.key === 'ArrowUp') go(i - 1);
      else if (e.key === 'Home') go(0);
      else if (e.key === 'End') go(list.length - 1);
      else if (e.key === 'Escape') { e.preventDefault(); closeMenu(true); }
      else if (e.key === 'Tab') closeMenu(false);
    });
    document.addEventListener('pointerdown', e => {
      if (!menu.hidden && !e.target.closest('#lang')) closeMenu(false);
    });
  }

  /* ---------- boot ----------
     For a language other than English the page stays hidden (.i18n-pending) until the
     first pass has run, so English never flashes up first. */
  function boot() {
    walk(document);
    refreshDates();
    start();
    wireMenu();
    document.documentElement.classList.remove('i18n-pending');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, { once: true });
  else boot();

  window.I18N = {
    get lang() { return lang; },
    languages: LANGS,
    setLang,
    formatDate,
    /** Translate a string in code (for text that never reaches the DOM). */
    t: s => lookup(s) ?? s,
    /** Text seen on the page with no translation, for checking coverage. */
    missing,
  };
})();
