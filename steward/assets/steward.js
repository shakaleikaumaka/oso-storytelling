// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Shaka Lei Kaumaka & the Open Source Orchestra ʻohana
// steward.js — the two /steward doors: (1) mount the living family into [data-ohana-family] (packages/ohana-family — every member
// of the ʻohana, the wallet friends among them, copied beside this file under family/; friends/ stays as the older copy of the
// wallet friends alone), (2) the split slider (arithmetic on the page, no request),
// (3) computed counts (law L17: never a typed number). No rAF, no fetch beyond this folder, nothing before a tap but the page's own files (law L10).
// Paths resolve from import.meta.url, so the module works under /steward/ and /steward/support/ alike.
const SPLIT = { a: 0.963, s: 0.0369, n: 0.0001 }; // the canon split of the kit's Reserve — docs/WHY.md "The same split for everyone"
const $ = (id) => document.getElementById(id);
const money = (x) => x.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function slider() {
  const r = $('g-range');
  if (!r) return;
  const show = () => {
    const t = Math.max(0, Number(r.value) || 0);
    $('g-total').textContent = money(t);
    $('g-a').textContent = money(t * SPLIT.a);
    $('g-s').textContent = money(t * SPLIT.s);
    $('g-n').textContent = money(t * SPLIT.n);
  };
  r.addEventListener('input', show);
  show();
}

async function family() {
  // THE SWAP (library-family lane, 5 Dec 2026): the whole ʻohana family — packages/ohana-family, copied beside this file under family/ — mounts itself into
  // [data-ohana-family] (data-pages names this door); one classic script, zero requests of its own. The count is computed from the registry (L17).
  const host = document.querySelector('[data-ohana-family]');
  if (!host) return;
  if (!host.dataset.pages) host.dataset.pages = 'steward';
  const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = new URL('./family/family.css', import.meta.url).href; document.head.appendChild(css);
  const s = document.createElement('script'); s.src = new URL('./family/family.js', import.meta.url).href; s.defer = true;
  s.onload = () => { const F = globalThis.OhanaFamily; if (!F) return; const n = F.select(host.dataset.pages).length;  // the mount itself: F.mount(host, { pages: 'steward' }) — family.js did it on load
    const all = Object.entries((F.registry && F.registry.members) || {}); const here = new Set(F.select(host.dataset.pages));
    const away = all.filter(([id]) => !here.has(id)).map(([, m]) => m.name + (m.pages && m.pages.length ? ' (' + m.pages.join(', ') + ')' : '')); // who lives on other doors only — computed, never typed (L17)
    document.querySelectorAll('[data-count="friends"]').forEach((el) => { el.textContent = String(n); });
    document.querySelectorAll('[data-count="family-total"]').forEach((el) => { el.textContent = String(all.length); });
    document.querySelectorAll('[data-list="family-away"]').forEach((el) => { el.textContent = away.length ? away.join('; ') : 'nobody lives'; });
    host.setAttribute('data-ohana-family', 'ohana-family:' + n + '/' + all.length); };
  // (lane funnel-steward-2) rest the cards that are out of view — their idle animations pause (steward.css .of-rest) so the main thread is free the
  // moment a thumb lands; an IntersectionObserver, not requestAnimationFrame (the motion law). A pressed state on pointerdown shows at once.
  s.addEventListener('load', () => {
    const cards = host.querySelectorAll('.of-card');
    if ('IntersectionObserver' in globalThis) {
      const io = new IntersectionObserver((es) => { for (const e of es) e.target.classList.toggle('of-rest', !e.isIntersecting); }, { rootMargin: '120px 0px' });
      cards.forEach((c) => { c.classList.add('of-rest'); io.observe(c); });
    }
    host.addEventListener('pointerdown', (e) => { const t = e.target.closest('.of-tap'); if (t) { t.classList.add('of-pressed'); setTimeout(() => t.classList.remove('of-pressed'), 240); } }, { passive: true });
  });
  s.onerror = () => { host.textContent = 'The family could not be drawn here. It lives in packages/ohana-family of the kit.'; };
  document.head.appendChild(s);
}

slider();
family();

function copyButtons() {
  // (4) copy buttons on the five commands (lane funnel-steward): a button is its own grid column beside the command — never over text (law L9).
  // It says "copied" on success; when the clipboard is not available it says "select it" and selects the command so a long press copies it.
  const sel = (pre) => { try { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); pre.focus({ preventScroll: true }); } catch { /* no selection API */ } };
  document.querySelectorAll('button.copy[data-copy]').forEach((b) => {
    const pre = document.getElementById(b.dataset.copy);
    if (!pre) return;
    const done = (ok) => { b.textContent = ok ? 'copied' : 'select it'; b.classList.toggle('did', ok); b.classList.toggle('miss', !ok); clearTimeout(b._t); b._t = setTimeout(() => { b.textContent = 'copy'; b.classList.remove('did', 'miss'); }, 2200); if (!ok) sel(pre); };
    b.addEventListener('pointerdown', () => { b.classList.add('pressing'); setTimeout(() => b.classList.remove('pressing'), 240); }, { passive: true }); // pressed at once (lane funnel-steward-2)
    b.addEventListener('click', async () => {
      const text = pre.textContent.replace(/\n+$/, '');
      if (navigator.clipboard && navigator.clipboard.writeText) { try { await navigator.clipboard.writeText(text); return done(true); } catch { /* denied: fall through */ } }
      done(false);
    });
  });
}

copyButtons();

function runtimeCount() {
  // (5) lane steward-3: law L17 — how many runtime adapters pass the kit's shared suite is counted from the cards marked [data-runtime-suite], never typed.
  const n = document.querySelectorAll('[data-runtime-suite]').length;
  const words = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];
  document.querySelectorAll('[data-count="runtimes-in-suite"]').forEach((el) => { el.textContent = words[n] || String(n); });
}

runtimeCount();
