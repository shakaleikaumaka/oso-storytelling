#!/usr/bin/env python3
"""devcon8-ring.py — the Mumbai ring: one node per artist of the Devcon 8 Music Space.

Builds Nodes 016–048 for https://opensourceorchestra.org/nodes/ from the garden's OWN PUBLIC
pages only (garden/circle/data/artists.json — the same rows the Full Circle, the profiles and
the riders already show).  Nothing private, nothing new about anyone: headline · tagline ·
public links · the public schedule line · the public photo path.  Every page carries the
consent box: one word from the artist and we change, add or remove anything.

Usage:  python3 -I devcon8-ring.py <repo-dir> [--check]
  writes nodes/<slug>/index.html + node.json (33 artists), nodes/ring-devcon8.json,
  inserts the ring (second roster strip + 33 cards) into nodes/index.html between markers
  (idempotent), adds the Devcon 8 floor line to Node 006 (Alaska × Subcult), extends
  nodes/node-spec.md (kind: steward · rings) and sitemap.xml.

Copyleft: GPL-3.0-or-later (code) · CC BY-SA 4.0 (words) — by the ʻohana.
"""
import html, json, os, re, sys, datetime

REPO = sys.argv[1] if len(sys.argv) > 1 else '.'
CHECK = '--check' in sys.argv
TODAY = datetime.date.today().isoformat()
BASE_NODE = 16

# The ring, in the order the floor heard them (public schedule: day · time), then the garden
# voices with no fixed set time (alphabetical), then the steward who held the room.
# Alaska × Subcult (Nov 4 · 1:50p) already sits at Node 006 → floor line added there, not a new chair.
ORDER = [
    '0xmentalist',                                        # Nov 3–6 · 10 min daily
    'jaydeepdan-gadhavi', 'nidhi-harihar', 'aniket-gundewar', 'vivek-teega',          # Nov 3
    'quefear', 'acoustic-avadh', 'amerge-x-subcult', 'ayyussh',                        # Nov 4
    'devv-playz', 'adegbenga', 'sounya-sharma', 'thiru',                               # Nov 5
    'naman', 'mannuu', 'huzzhouse', 'simulacra', 'itscharann', 'ekant', 'dj-chalk', 'vedz', 'dex',  # Nov 5 · 4:00p tag-team, in the roster's own order
    'perrie',                                                                          # placed · time never settled publicly
    'atharv', 'colorfly', 'even-notes', 'lazy-ninja', 'mayank', 'miami-slice', 'prehook', 'priyam', 'sarath',  # the garden
    'amogh',                                                                           # the steward who held the room
]
KIND_OVERRIDE = {'amerge-x-subcult': 'collective', 'amogh': 'steward'}
ROOT_LORE = {1: 'the root — a new beginning', 2: 'the pair — two voices side by side', 3: 'the seed of the vortex',
             4: "the builder's number — foundations", 5: 'the power fifth', 6: 'the major sixth — the embrace',
             7: 'the seventh — the leading tone, leaning home', 8: 'the octave — the return home', 9: 'the nine — the circle completes'}
SCRIPTS = ('<script src="https://shakaleikaumaka.com/assets/bl-player.js?v=7.8.1" defer></script>\n'
           '<script src="https://live.zuchiangmai.app/widget.js" async></script>\n'
           '<script src="https://frames.opensourceorchestra.org/frames.js" data-door="auto" defer></script>\n'
           '<script src="https://lang.opensourceorchestra.org/lang.js" async></script>')


def p(*a):
    return os.path.join(REPO, *a)


def esc(s):
    return html.escape(s or '', quote=True)


def full_name_law(s):
    """Write 'Open Source Orchestra' in full, never 'OSO', in prose and schedules (law, 31 Oct 2026)."""
    if not s:
        return s or ''
    s = s.replace('OSO Open / the garden', 'the Open Source Orchestra open floor · the garden')
    return re.sub(r'\bOSO\b', 'Open Source Orchestra', s)


def digital_root(n):
    steps = []
    while n > 9:
        n = sum(int(c) for c in str(n))
        steps.append(n)
    return n, steps


def lore_line(num):
    digits = [int(c) for c in str(num)]
    first = sum(digits)
    root, steps = digital_root(first) if first > 9 else (first, [])
    expr = ' + '.join(str(d) for d in digits if d) or '0'
    if first > 9:
        expr += f' = {first} → {root}'
    else:
        expr += f' = {root}'
    return f'(quietly: {expr}: {ROOT_LORE[root]}.)', root


def h2_name(name):
    disp = name.split(' — ')[0]
    disp = re.sub(r'\s*\([^)]*\)', '', disp).strip()
    parts = disp.split(' ')
    if len(parts) == 1:
        return f'<em>{esc(parts[0])}</em>'
    return esc(' '.join(parts[:-1])) + ' <em>' + esc(parts[-1]) + '</em>'


def first_name(name):
    disp = name.split(' — ')[0]
    disp = re.sub(r'\s*\([^)]*\)', '', disp).strip()
    return disp


def floor_line(r):
    kind, set_, role = r['kind'], full_name_law(r.get('set') or ''), full_name_law(r.get('role') or '')
    role_txt = f' — {esc(role)}' if role else ''
    if kind == 'host':
        return f'{esc(set_[0].upper() + set_[1:])} — <b>{esc(role)}</b>.' if role else esc(set_)
    if kind == 'garden':
        return f'In the garden of Devcon 8 — <b>{esc(set_)}</b> — part of the circle, no fixed set time.'
    if set_.lower().startswith('not yet'):
        return 'Placed on the Devcon 8 floor; the public roster never settled the time — the chair is held from the artist\'s own words.'
    return f'On the Devcon 8 floor, as the public schedule tells it: <b>{esc(set_)}</b>{role_txt}.'


def load_rows():
    data = json.load(open(p('garden', 'circle', 'data', 'artists.json'), encoding='utf-8'))
    rows = {r['slug']: r for r in data['artists']}
    missing = [s for s in ORDER if s not in rows]
    assert not missing, f'slugs missing from artists.json: {missing}'
    assert len(ORDER) == len(set(ORDER)) == 33, 'ring must be 33 distinct chairs (016–048)'
    return rows


def build_pages(rows):
    ring = []
    for i, slug in enumerate(ORDER):
        r = rows[slug]
        num = BASE_NODE + i
        node = f'{num:03d}'
        name = r['name']
        glyph = r.get('glyph') or '🎵'
        tagline = full_name_law(r.get('tagline') or '')
        headline = full_name_law(r.get('headline') or '')
        kind = KIND_OVERRIDE.get(slug, 'artist')
        links = [l for l in (r.get('links') or []) if l.get('url', '').startswith('http')]
        photo = f'/garden/circle/img/{slug}.jpg' if os.path.exists(p('garden', 'circle', 'img', f'{slug}.jpg')) else None
        rider = f'/garden/riders/{slug}.html' if os.path.exists(p('garden', 'riders', f'{slug}.html')) else None
        profile = f'/garden/profiles/#{slug}' if r.get('profile') else None
        circle = f'/garden/circle/?who={slug}'
        lore, root = lore_line(num)
        fl = floor_line(r)
        fn = first_name(name)
        ring.append(dict(node=node, slug=slug, name=name, glyph=glyph, kind=kind, tagline=tagline, headline=headline,
                         set=full_name_law(r.get('set') or ''), role=full_name_law(r.get('role') or ''), day=r.get('day'), time=r.get('time') or None,
                         dur=r.get('dur') or None, links=links, photo=photo, rider=rider, profile=profile, circle=circle,
                         lore=lore, root=root, floor_html=fl, first=fn))
    return ring


def page_html(n):
    links_html = ''.join(f'<a href="{esc(l["url"])}" target="_blank" rel="noopener noreferrer">{esc(l["label"])}</a>\n    ' for l in n['links'])
    garden_links = ''
    if n['profile']:
        garden_links += f'<a href="{n["profile"]}">garden profile</a>\n    '
    if n['rider']:
        garden_links += f'<a href="{n["rider"]}">tech rider</a>\n    '
    garden_links += f'<a href="{n["circle"]}">the Full Circle</a>\n    <a href="/nodes/">← all nodes</a>'
    avatar = (f'<img class="photo" src="{n["photo"]}" alt="{esc(n["name"])}" width="160" height="160" loading="lazy">'
              if n['photo'] else f'<div class="avatar">{n["glyph"]}</div>')
    sub = esc(n['tagline'])
    if ' — ' in n['name']:
        sub = esc(n['name'].split(' — ', 1)[1]) + ' · ' + sub
    vibe = f'<p class="vibe">{esc(n["headline"])}</p>' if n['headline'] else ''
    kind_line = {'collective': ' This is a collective chair — one seat, many voices.', 'steward': ' This is the steward\'s chair — the one who held the room.'}.get(n['kind'], '')
    chair_story = (f'<p>Nodes 016 to 048 are <b>the Mumbai ring</b>: one chair for every artist of the Devcon 8 Music Space '
                   f'(Jio World Centre, Mumbai, 3–6 November 2026) — not a stage, a circle on the floor.{kind_line} '
                   f'<span style="color:var(--cream-faint)">{esc(n["lore"])}</span></p>')
    desc = f'Node {n["node"]} — {n["name"]}: {n["tagline"]}. Devcon 8, Mumbai (3–6 Nov 2026): {n["set"]}.'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://shakaleikaumaka.com">
<title>Node {n['node']} · {esc(n['name'])} {n['glyph']} — Open Source Orchestra</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>
:root{{
  --night:#0b0612; --deep:#150b22; --violet:#2a1740; --plum:#3d1c42;
  --cream:#f7ecd9; --cream-dim:rgba(247,236,217,.72); --cream-faint:rgba(247,236,217,.45);
  --gold:#f0c464; --gold-bright:#ffd97a; --gold-soft:rgba(240,196,100,.35);
  --coral:#ff8a5c; --rose:#e86a92; --teal:#2dd4bf;
  --serif:'Iowan Old Style','Palatino Linotype',Palatino,'Book Antiqua',Georgia,'Times New Roman',serif;
  --sans:ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{scroll-behavior:smooth}}
body{{background:var(--night);color:var(--cream);font-family:var(--serif);line-height:1.65;
  background-image:
    radial-gradient(ellipse 120% 50% at 50% 112%,rgba(255,138,92,.13),transparent 60%),
    radial-gradient(ellipse 90% 45% at 50% 108%,rgba(240,196,100,.10),transparent 55%),
    radial-gradient(ellipse 90% 60% at 50% -10%,rgba(61,28,66,.55),transparent 70%)}}
h1,h2,h3{{font-weight:600;line-height:1.15}}
a{{color:var(--gold-bright)}}
.wrap{{max-width:880px;margin:0 auto;padding:0 20px}}
.hero{{position:relative;text-align:center;padding:70px 20px 30px}}
.kicker{{font-family:var(--sans);font-size:.72rem;letter-spacing:.34em;text-transform:uppercase;color:var(--gold)}}
.hero h1{{font-size:clamp(2.2rem,6vw,3.4rem);margin:.5rem 0 .3rem;overflow-wrap:anywhere}}
.hero h1 em{{color:var(--gold);font-style:italic}}
.hero .sub{{font-family:var(--sans);font-size:.95rem;color:var(--cream-dim)}}
.hero .vibe{{margin-top:1.1rem;font-style:italic;color:var(--gold-bright);font-size:clamp(1rem,2.2vw,1.15rem)}}
.avatar{{font-size:3.2rem;line-height:1;margin-bottom:.4rem}}
.photo{{width:160px;height:160px;border-radius:50%;object-fit:cover;border:2px solid var(--gold-soft);display:block;margin:0 auto .8rem;background:var(--deep)}}
section{{padding:26px 0}}
.sec-head{{display:flex;align-items:baseline;gap:14px;border-bottom:1px solid var(--gold-soft);padding-bottom:10px;margin-bottom:18px;flex-wrap:wrap}}
.sec-head .num{{font-family:var(--sans);font-size:.7rem;letter-spacing:.3em;text-transform:uppercase;color:var(--gold)}}
.sec-head h2{{font-size:clamp(1.3rem,3.4vw,1.8rem)}}
.sec-head h2 em{{color:var(--gold);font-style:italic}}
.card{{background:rgba(21,11,34,.66);border:1px solid rgba(240,196,100,.18);border-radius:14px;padding:22px 24px;margin-bottom:16px}}
.card h3{{color:var(--gold-bright);margin-bottom:.6rem;font-size:1.08rem}}
.card p{{margin-bottom:.8rem;color:var(--cream-dim);overflow-wrap:anywhere}}
.card p:last-child{{margin-bottom:0}}
.card p b{{color:var(--cream)}}
.linkrow{{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:18px 0}}
.linkrow a{{font-family:var(--sans);font-size:.78rem;letter-spacing:.06em;text-decoration:none;color:var(--cream-dim);
  border:1px solid var(--gold-soft);border-radius:999px;padding:.5em 1.2em;background:rgba(21,11,34,.6);max-width:100%;overflow-wrap:anywhere}}
.linkrow a:hover{{border-color:var(--gold-bright);color:var(--gold-bright)}}
.dedication{{font-style:italic;color:var(--gold-bright);text-align:center;margin:.6rem 0}}
.back{{font-family:var(--sans);font-size:.8rem;color:var(--cream-faint);text-decoration:none}}
.back:hover{{color:var(--gold-bright)}}
.buildyour{{border:1px dashed var(--gold-soft);border-radius:14px;padding:22px 24px;text-align:center;background:rgba(21,11,34,.4)}}
footer{{padding:36px 0 46px;text-align:center;font-family:var(--sans);font-size:.75rem;color:var(--cream-faint)}}
footer a{{color:var(--cream-dim)}}
@media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
</style>
</head>
<body>

<div class="hero">
  {avatar}
  <p class="kicker">Open Source Orchestra · Node {n['node']} · the Mumbai ring</p>
  <h1>{h2_name(n['name'])} {n['glyph']}</h1>
  <p class="sub">{sub}</p>
  {vibe}
  <div class="linkrow">
    {links_html}{garden_links}
  </div>
</div>

<div class="wrap">

<section id="chair">
  <div class="sec-head"><span class="num">The chair</span><h2>Node {n['node']} · <em>Devcon 8, Mumbai</em> 🌺</h2></div>
  <div class="card">
    <h3>{esc(n['headline']) if n['headline'] else esc(n['tagline'])}</h3>
    <p><b>{esc(n['tagline'])}</b></p>
    {chair_story}
  </div>
</section>

<section id="floor">
  <div class="sec-head"><span class="num">On the floor</span><h2>The Music Space · <em>3–6 November 2026</em></h2></div>
  <div class="card">
    <p>{n['floor_html']}</p>
    <p>The Open Source Orchestra drew its biggest circle yet at Devcon 8 (<a href="https://forum.devcon.org/t/open-source-orchestra-music-space-at-devcon-8-mumbai/8576">DIP #8576</a>): no stage and crowd, just voices answering each other. The <a href="/garden/circle/">Full Circle</a> keeps every chair of that week; the <a href="/schedule/">schedule</a> stays as the public record.</p>
  </div>
</section>

<section id="consent" style="padding-top:0">
  <div class="buildyour" style="border-color:var(--gold-bright)">
    <h3 style="color:var(--gold-bright);margin-bottom:.6rem">🌺 The consent law of this page</h3>
    <p style="color:var(--gold-bright);font-style:italic;font-size:1.05rem;margin-bottom:.8rem">This is YOUR node, Node {n['node']} — {esc(n['first'])}: one word and we change, add or remove anything. The artist signs the truth.</p>
    <p style="color:var(--cream-dim);font-size:.9rem">Everything above is taken from the garden's own public pages — the words of the application and the public schedule, nothing more. No song, chart, photo or recording appears here until it is blessed, item by item.</p>
  </div>
</section>

<section id="build-your-node">
  <div class="buildyour">
    <h3 style="color:var(--gold-bright);margin-bottom:.6rem">🎻 Make this chair your home</h3>
    <p style="color:var(--cream-dim);margin-bottom:.8rem">A <b>profile node</b> is a home its owner controls: your songs, your videos, your words, your links — blessed item by item, under your own license. No feed, no ads, no gate. Send what you want here, or fork the repo and open a pull request.</p>
    <p style="font-family:var(--sans);font-size:.85rem"><a href="/nodes/node-spec.md">read the node spec 📄</a> &nbsp;·&nbsp; <a href="mailto:contribute@opensourceorchestra.org">contribute@opensourceorchestra.org 📮</a> &nbsp;·&nbsp; <a href="https://github.com/shakaleikaumaka/oso-storytelling">fork the format</a></p>
  </div>
</section>

<p style="text-align:center;margin:10px 0 30px"><a class="back" href="/nodes/">← back to the nodes</a> &nbsp;&nbsp; <a class="back" href="/">← the orchestra</a></p>

</div>

<footer>
  <div class="wrap">
    Node {n['node']} · Open Source Orchestra · Devcon 8 Mumbai, Nov 3–6 2026 · copyleft, blessed item by item 🌺 · <a href="/nodes/{n['slug']}/node.json">node.json</a> · <a href="/nodes/ring-devcon8.json">the ring</a>
  </div>
</footer>

{SCRIPTS}
</body>
</html>
'''


def node_json(n):
    bio = ' '.join(x for x in [n['headline'], n['tagline'] + '.' if n['tagline'] and not n['tagline'].endswith('.') else n['tagline']] if x)
    bio += f' Devcon 8, Mumbai (3–6 Nov 2026): {n["set"]}.'
    d = {
        'oso_node_spec': '0.1', 'node': n['node'], 'slug': n['slug'], 'name': n['name'], 'emoji': n['glyph'], 'kind': n['kind'],
        'ring': 'mumbai-devcon8-2026', 'tagline': n['tagline'], 'headline': n['headline'] or None, 'bio': bio,
        'links': [{'label': l['label'], 'url': l['url']} for l in n['links']],
        'garden': {k: v for k, v in {'profile': n['profile'], 'rider': n['rider'], 'circle': n['circle'], 'photo': n['photo']}.items() if v},
        'devcon8': {k: v for k, v in {'set': n['set'], 'role': n['role'] or None, 'day': n['day'], 'time': n['time'], 'dur': n['dur']}.items() if v},
        'songs': [], 'songs_note': f'No chord charts until {n["first"]} blesses them, item by item.',
        'media': [],
        'license_default': 'CC BY-SA 4.0 for node content — anything not listed here stays with the artist',
        'source': 'garden/circle/data/artists.json (the public Full Circle roster) · built by tools/devcon8-ring.py',
        'updated': TODAY,
    }
    return json.dumps(d, ensure_ascii=False, indent=2) + '\n'


def index_card(n):
    extra = ''
    if n['profile']:
        extra += f' — <a href="{n["profile"]}">garden profile</a>'
    if n['rider']:
        extra += f' · <a href="{n["rider"]}">tech rider</a>'
    extra += f' · <a href="{n["circle"]}">the Full Circle</a>'
    return f'''<section id="node-{n['node']}">
  <div class="sec-head">
    <span class="num">Node {n['node']}</span>
    <h2>{h2_name(n['name'])} {n['glyph']}</h2>
  </div>
  <div class="card">
    <h3>{esc(n['headline']) if n['headline'] else esc(n['tagline'])}</h3>
    <p><b>{esc(n['tagline'])}</b></p>
    <p>{n['floor_html']} <span style="color:var(--cream-faint)">{esc(n['lore'])}</span></p>
    <p style="text-align:center"><a href="/nodes/{n['slug']}/"><b>→ visit the node {n['glyph']}</b></a>{extra} (<a href="/nodes/node-spec.md">build yours</a>)</p>
  </div>
</section>
'''


RING_INTRO = '''<section id="ring-devcon8">
  <div class="sec-head">
    <span class="num">The Mumbai ring</span>
    <h2>Devcon 8 · <em>thirty-three chairs</em> 🌺</h2>
  </div>
  <div class="card">
    <p>From <b>3 to 6 November 2026</b> the Music Space at Devcon 8 (Jio World Centre, Mumbai) was not a stage but a circle on the floor. Every artist who was part of it has a chair here — <b>Nodes 016 to 048</b>, in the order the floor heard them: the daily trick, the opening raga, the Songs of India, the live coders and the co-op, the Thursday DJ tag-team (Nov 5), the garden voices with no fixed set time, and the steward who held the room. Alaska × Subcult's live-coding hour (Nov 4 · 1:50p) sits with <a href="#node-006">Node 006</a>, and the bard who opened the circle is <a href="#node-003">Node 003</a>. Node 048 closes the ring: 4 + 8 = 12 → 3 — the seed of the vortex, home again.</p>
    <p>Every word below is taken from the garden's own public pages — <a href="/garden/circle/">the Full Circle</a>, <a href="/garden/profiles/">the profiles</a>, <a href="/garden/riders/">the riders</a> — nothing more. A chair is an honour held, not a claim: one word from any artist and we change, add or remove anything. Four more voices stayed in the garden this year; their chairs wait for the next floor. Machine-readable: <a href="/nodes/ring-devcon8.json">ring-devcon8.json</a>.</p>
  </div>
</section>
'''

RING_CSS = '''/* the Mumbai ring · Devcon 8 · 016–048 */
.roster.ring{margin-top:6px}
.roster.ring .node-chip{background:rgba(240,196,100,.14);color:var(--gold-bright);border-color:var(--gold-soft);font-weight:600}
.roster.ring .node-chip:hover{background:rgba(240,196,100,.26);color:#1a1206}
.roster.ring .ring-label{font-family:var(--sans);font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--cream-faint);padding:.45em .6em;flex-basis:100%;text-align:center}
'''


def splice(text, start, end, block, anchor_before=None, anchor_after=None, what=''):
    """Replace the marked block if present; else insert it at the anchor (idempotent)."""
    if start in text:
        i, j = text.index(start), text.index(end) + len(end)
        return text[:i] + start + block + end + text[j:]
    if anchor_after:
        assert text.count(anchor_after) == 1, f'{what}: anchor_after not unique: {anchor_after[:40]!r}'
        k = text.index(anchor_after) + len(anchor_after)
        return text[:k] + start + block + end + text[k:]
    assert text.count(anchor_before) == 1, f'{what}: anchor_before not unique: {anchor_before[:40]!r}'
    k = text.index(anchor_before)
    return text[:k] + start + block + end + text[k:]


def update_index(ring):
    f = p('nodes', 'index.html')
    t = open(f, encoding='utf-8').read()
    chips = ''.join(f'    <a class="node-chip" href="/nodes/{n["slug"]}/">{n["node"]} · {esc(first_name(n["name"]))} {n["glyph"]}</a>\n' for n in ring)
    nav = ('\n  <nav class="roster ring" aria-label="The Mumbai ring · Devcon 8 · Nodes 016–048">\n'
           '    <span class="ring-label">the Mumbai ring · Devcon 8 · 016–048</span>\n' + chips + '  </nav>')
    t = splice(t, '<!-- ring:devcon8 nav start -->', '<!-- ring:devcon8 nav end -->', nav,
               anchor_after='  </nav>\n', what='nav')
    cards = '\n' + RING_INTRO + '\n' + '\n'.join(index_card(n) for n in ring) + '\n<p style="text-align:center"><a class="back" href="/">← back to the orchestra</a></p>\n\n'
    t = splice(t, '<!-- ring:devcon8 start -->', '<!-- ring:devcon8 end -->', cards,
               anchor_before='</div>\n\n<div class="oso-staff"', what='cards')
    t = splice(t, '/* ring:devcon8 css start */', '/* ring:devcon8 css end */', '\n' + RING_CSS,
               anchor_before='section{padding:36px 0 8px}', what='css')
    # meta description
    if 'the Mumbai ring' not in t.split('</head>')[0]:
        t = re.sub(r'(<meta name="description" content=")([^"]*)(")',
                   lambda m: m.group(1) + m.group(2).rstrip('.').rstrip() + ' — and the Mumbai ring: Nodes 016–048, one chair for every artist of the Devcon 8 Music Space, Mumbai, 3–6 Nov 2026."',
                   t, count=1)
    # Node 006 — Alaska × Subcult's Devcon 8 floor line
    if '<!-- devcon8-floor -->' not in t:
        anchor = '<p class="dedication">"The master six — the man with the sax." — Shaka 🌺</p>'
        assert t.count(anchor) == 1, 'Node 006 dedication anchor not unique'
        line = ('<p><!-- devcon8-floor -->On the Devcon 8 floor, as the public schedule tells it: <b>Nov 4 · 1:50p · 60 min — Alaska × Subcult, live coding</b> '
                '— music written in public, in front of the room (<a href="/garden/profiles/#alaska-x-subcult">garden profile</a> · <a href="/garden/circle/?who=alaska-x-subcult">the Full Circle</a>). '
                'His chair in <a href="#ring-devcon8">the Mumbai ring</a> is this one.</p>\n    ')
        t = t.replace(anchor, line + anchor)
    return t


def update_alaska_json():
    f = p('nodes', 'alaska', 'node.json')
    d = json.load(open(f, encoding='utf-8'))
    d['devcon8'] = {'set': 'Nov 4 · 1:50p · 60 min', 'act': 'Alaska × Subcult — live coding', 'garden': '/garden/profiles/#alaska-x-subcult', 'circle': '/garden/circle/?who=alaska-x-subcult'}
    d['updated'] = TODAY
    return json.dumps(d, ensure_ascii=False, indent=2) + '\n'


def update_spec():
    f = p('nodes', 'node-spec.md')
    t = open(f, encoding='utf-8').read()
    if 'the Mumbai ring' in t:
        return t
    t = t.replace('individual\n   nodes are `"kind": "artist"`, implicit when omitted).',
                  'individual\n   nodes are `"kind": "artist"`, implicit when omitted). Since the Mumbai ring a chair can also be\n   `"kind": "steward"` — the one who held the room (Node 048).')
    t = t.replace('## v0 — today (folder nodes)',
                  '## Rings\n\nNodes 016–048 are **the Mumbai ring**: one chair for every artist of the Devcon 8 Music Space\n'
                  '(Mumbai, 3–6 Nov 2026), built from the garden\'s own public pages by `tools/devcon8-ring.py`\n'
                  '(manifest: [`ring-devcon8.json`](/nodes/ring-devcon8.json)). A ring node carries `"ring"` and a\n'
                  '`"devcon8"` block (the public schedule line) and nothing the artist has not already made public;\n'
                  'the consent box on every page is the law — one word and it changes.\n\n## v0 — today (folder nodes)')
    return t


def update_sitemap(ring):
    f = p('sitemap.xml')
    t = open(f, encoding='utf-8').read()
    urls = ['https://opensourceorchestra.org/nodes/'] + [f'https://opensourceorchestra.org/nodes/{n["slug"]}/' for n in ring]
    add = ''.join(f'  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls if f'<loc>{u}</loc>' not in t)
    return t.replace('</urlset>', add + '</urlset>') if add else t


def main():
    rows = load_rows()
    ring = build_pages(rows)
    out = {}
    for n in ring:
        out[p('nodes', n['slug'], 'index.html')] = page_html(n)
        out[p('nodes', n['slug'], 'node.json')] = node_json(n)
    out[p('nodes', 'ring-devcon8.json')] = json.dumps({
        'ring': 'mumbai-devcon8-2026', 'title': 'The Mumbai ring — Devcon 8 Music Space, 3–6 Nov 2026', 'nodes_range': '016–048',
        'built': TODAY, 'source': 'garden/circle/data/artists.json (public) · tools/devcon8-ring.py', 'license': 'CC BY-SA 4.0 (words) · GPL-3.0-or-later (code)',
        'also_on_the_floor': [{'node': '003', 'slug': 'shaka', 'role': 'host · the bard'}, {'node': '006', 'slug': 'alaska', 'act': 'Alaska × Subcult — live coding', 'set': 'Nov 4 · 1:50p · 60 min'}],
        'nodes': [{'node': n['node'], 'slug': n['slug'], 'name': n['name'], 'emoji': n['glyph'], 'kind': n['kind'], 'set': n['set'], 'role': n['role'] or None, 'url': f'/nodes/{n["slug"]}/'} for n in ring],
    }, ensure_ascii=False, indent=1) + '\n'
    out[p('nodes', 'index.html')] = update_index(ring)
    out[p('nodes', 'alaska', 'node.json')] = update_alaska_json()
    out[p('nodes', 'node-spec.md')] = update_spec()
    out[p('sitemap.xml')] = update_sitemap(ring)
    changed = 0
    for f, body in out.items():
        old = open(f, encoding='utf-8').read() if os.path.exists(f) else None
        if old == body:
            continue
        changed += 1
        if not CHECK:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, 'w', encoding='utf-8').write(body)
    print(f'{"would write" if CHECK else "wrote"} {changed} file(s) · ring = {len(ring)} chairs · Nodes {ring[0]["node"]}–{ring[-1]["node"]}')
    for n in ring:
        print(f'  {n["node"]} {n["glyph"]:3} {n["name"][:34]:34} {n["kind"]:10} {n["set"][:60]}')


if __name__ == '__main__':
    main()
