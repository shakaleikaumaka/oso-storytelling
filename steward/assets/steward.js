// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Shaka Lei Kaumaka & the Open Source Orchestra ʻohana
// steward.js — the two /steward doors: (1) mount the living family into [data-ohana-family] (the wallet friends of
// packages/wallet-friends, copied beside this file under friends/; the `family` lane had no report when this was built,
// so its hook is the same and the friends are what it shows), (2) the split slider (arithmetic on the page, no request),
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
  const host = document.querySelector('[data-ohana-family]');
  if (!host) return;
  try {
    const [{ mountFriend }, manifest] = await Promise.all([
      import(new URL('./friends/src/friends.mjs', import.meta.url).href),
      fetch(new URL('./friends/friends.json', import.meta.url)).then((r) => { if (!r.ok) throw new Error('friends.json ' + r.status); return r.json(); }),
    ]);
    const ids = Object.keys(manifest.friends);
    const ul = document.createElement('ul');
    ul.className = 'family';
    for (const id of ids) {
      const f = manifest.friends[id];
      const li = document.createElement('li');
      li.className = 'friend';
      const art = document.createElement('div');
      art.className = 'art';
      li.appendChild(art);
      const name = document.createElement('b'); name.textContent = `${f.emoji} ${f.name}`;
      const kind = document.createElement('span'); kind.className = 'kind'; kind.textContent = f.kind;
      const forw = document.createElement('span'); forw.className = 'for';
      forw.textContent = f.inspiredBy ? `a friend for ${f.inspiredBy}` : (id === manifest.teacher ? 'a friend for people without a wallet yet' : 'a friend for any wallet we have not met yet');
      const mach = document.createElement('span'); mach.className = 'mach'; mach.textContent = manifest.machine;
      li.append(name, kind, forw, mach);
      ul.appendChild(li);
      try { mountFriend(art, id, { size: 'auto', manifest, decorative: true }); } catch (e) { art.textContent = f.emoji; }
    }
    host.replaceChildren(ul);
    document.querySelectorAll('[data-count="friends"]').forEach((el) => { el.textContent = String(ids.length); });
    host.setAttribute('data-ohana-family', 'wallet-friends:' + ids.length);
  } catch (e) {
    host.textContent = 'The family could not be drawn here (' + String(e && e.message || e).slice(0, 80) + '). The friends live in packages/wallet-friends of the kit.';
  }
}

slider();
family();
