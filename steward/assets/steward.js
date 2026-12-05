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
    document.querySelectorAll('[data-count="friends"]').forEach((el) => { el.textContent = String(n); }); host.setAttribute('data-ohana-family', 'ohana-family:' + n); };
  s.onerror = () => { host.textContent = 'The family could not be drawn here. It lives in packages/ohana-family of the kit.'; };
  document.head.appendChild(s);
}

slider();
family();
