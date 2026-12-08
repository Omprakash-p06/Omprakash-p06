#!/usr/bin/env python3
"""
Draws every card of the Omprakash-p06 profile README into src/:
  - Hand-crafted cards: hero, btn-*, terminal, projects
  - Live GitHub data cards: stats, card-repos, card-activity, heatmap, months
Run: GH_TOKEN=... python3 draw.py && python3 build.py
"""

from collections import Counter, defaultdict
import datetime as dt
import json
import os
import subprocess
import urllib.request
import xml.sax.saxutils as saxutils

# ── Palette (Black default + Electric Cyan / Indigo / Mint highlights) ─────────
BG = '#050507'           # True obsidian black default canvas
SURFACE = '#0d0d12'      # Elevated card/tile surface
DOT = '#171720'          # Subtle dot-grid texture
BORDER = '#1f1f2a'       # Crisp card border
BORDER_ALT = '#2a2a38'   # Secondary chip/bar border
TEXT = '#f4f4f6'         # Primary text
TEXT_SEC = '#a3a3b5'     # Secondary copy
TEXT_MUTED = '#6b6b7e'   # Muted labels/metadata

ACCENT = '#22d3ee'       # Electric Cyan (primary highlight)
ACCENT_ALT = '#818cf8'   # Electric Indigo-Violet (gradient partner)
ACCENT_MINT = '#34d399'  # Emerald Mint (live/terminal accents)
ACCENT_ROSE = '#fb7185'  # Soft Rose (terminal close button)
ON_ACCENT = '#050507'    # High-contrast black text on accent fills
ON_ACCENT_SUB = '#0a333d'

HEATMAP_SCALE = [
    ('#101016', '#333342'),  # 0 contributions
    ('#0b2c36', '#67e8f9'),  # level 1
    ('#0e5266', '#cffafe'),  # level 2
    ('#0891b2', '#050507'),  # level 3
    ('#22d3ee', '#050507'),  # level 4
]

LOGIN = os.environ.get('USER_NAME', 'Omprakash-p06')
os.makedirs('src', exist_ok=True)


def esc(val):
    return saxutils.escape(str(val), {'"': '&quot;', "'": '&apos;'})


HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''

DEFS = f'''<defs>
<pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{DOT}"/></pattern>
<linearGradient id="grad-accent" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{ACCENT}"/><stop offset="100%" stop-color="{ACCENT_ALT}"/></linearGradient>
<linearGradient id="grad-bar" x1="0%" y1="100%" x2="0%" y2="0%"><stop offset="0%" stop-color="{ACCENT_ALT}"/><stop offset="100%" stop-color="{ACCENT}"/></linearGradient>
<linearGradient id="grad-mint" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="{ACCENT_MINT}"/><stop offset="100%" stop-color="{ACCENT}"/></linearGradient>
</defs>'''


def card(w, h):
    return (
        f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/>'
        f'<rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="{BORDER}"/>'
    )


# Geometric OP monogram inside a chamfered shield emblem
CREST = f'''<path d="M44 18 H156 V122 C156 152 130 170 100 182 C70 170 44 152 44 122 Z" fill="none" stroke="{TEXT}" stroke-width="8"/>
<clipPath id="crin"><path d="M60 34 H140 V120 C140 142 122 156 100 165 C78 156 60 142 60 120 Z"/></clipPath>
<g clip-path="url(#crin)">
  <rect x="60" y="34" width="80" height="8" fill="url(#grad-accent)"/>
  <rect x="64" y="54" width="32" height="96" rx="16" fill="none" stroke="{TEXT}" stroke-width="11"/>
  <path d="M108 50 H134 A14 14 0 0 1 134 94 H119 V154 H108 Z" fill="{ACCENT}"/>
  <rect x="119" y="61" width="12" height="22" rx="6" fill="{BG}"/>
</g>'''


def write_svg(name, content):
    with open(f'src/{name}.svg', 'w', encoding='utf-8') as f:
        f.write(content)


# ── 1. Hero Card ───────────────────────────────────────────────────────────────
chips = [
    ('ai systems', 1),
    ('rust & python', 0),
    ('android & linux', 0),
    ('open source', 0),
]
cx, chip_svgs = 208, []
for i, (label, hot) in enumerate(chips):
    cw = len(label) * 8.5 + 32
    stroke = ACCENT if hot else BORDER_ALT
    txt_fill = ACCENT if hot else TEXT
    chip_svgs.append(
        f'<g class="up" style="animation-delay:{0.45 + i * 0.08:.2f}s">'
        f'<rect x="{cx}" y="214" width="{cw:.0f}" height="36" rx="18" fill="{SURFACE}" stroke="{stroke}"/>'
        f'<text x="{cx + 16}" y="237" class="m" font-size="14" fill="{txt_fill}">{esc(label)}</text></g>'
    )
    cx += cw + 12

write_svg(
    'hero',
    HEAD.format(
        w=1200,
        h=300,
        a=esc("Hi, I'm Omprakash Panda. AI & Software Engineer at RIT Bangalore. I build distributed systems and developer tools."),
        css='.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}'
            '@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}',
    )
    + DEFS
    + card(1200, 300)
    + f'''
<g class="up" transform="translate(40,52) scale(.72)">{CREST}</g>
<text x="206" y="114" class="s up" font-size="52" font-weight="800" letter-spacing="-1.8" fill="{TEXT}" style="animation-delay:.1s">Hi, I&apos;m</text>
<rect x="368" y="64" width="468" height="68" rx="12" fill="url(#grad-accent)" class="up" style="animation-delay:.2s"/>
<text x="602" y="114" class="s up" font-size="52" font-weight="800" letter-spacing="-1.6" fill="{ON_ACCENT}" text-anchor="middle" style="animation-delay:.2s">Omprakash Panda</text>
<text x="208" y="176" class="s up" font-size="22" fill="{TEXT_SEC}" style="animation-delay:.3s">AI &amp; Software Engineer · CS @ RIT Bangalore. Building distributed systems &amp; dev tools.</text>
{''.join(chip_svgs)}
<g class="st"><g transform="rotate(-4 1030 70)"><rect x="916" y="44" width="228" height="50" rx="10" fill="{ACCENT}"/><text x="1030" y="76" class="m" font-size="18" font-weight="700" fill="{ON_ACCENT}" text-anchor="middle">omprakash.is-a.dev</text></g></g>
</svg>''',
)


# ── 2. Action Link Buttons ─────────────────────────────────────────────────────
buttons = [
    ('btn-site', 'omprakash.is-a.dev', '', 1),
    ('btn-linkedin', 'LinkedIn', 'omprakash-panda', 0),
    ('btn-discord', 'Discord', 'juro_1', 0),
    ('btn-email', 'Email', 'omprakash11273@gmail.com', 0),
]
for name, label, sub, hot in buttons:
    bw = int(len(label) * 10.6 + (len(sub) * 8.6 + 18 if sub else 0) + 46)
    fg, bg, bd = (ON_ACCENT, ACCENT, ACCENT) if hot else (TEXT, SURFACE, BORDER_ALT)
    sub_svg = f'<tspan font-weight="400" fill="{TEXT_SEC}" font-size="14" dx="14">{esc(sub)}</tspan>' if sub else ''
    write_svg(
        name,
        HEAD.format(w=bw, h=46, a=esc(label), css='')
        + f'<rect x="1" y="1" width="{bw - 2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>'
        + f'<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{esc(label)}{sub_svg}</text></svg>',
    )


# ── 3. Terminal Card ───────────────────────────────────────────────────────────
lines = [
    ('$', 'whoami', 'p'),
    ('', 'omprakash panda  ·  ai & software engineer  ·  rit bangalore', 'b'),
    ('', 'AI Systems & Full-Stack Developer building distributed apps & developer tooling.', 'o'),
    ('$', 'cat now.txt', 'p'),
    ('→', 'building MetaRadar (evidence-first AI intelligence) & hybrid RAG pipelines', 'n'),
    ('→', 'crafting CLIBeats (TUI-inspired Android music player in Kotlin)', 'n'),
    ('→', 'writing Rust system tools: zenomen (HP OMEN daemon) & hayai launcher', 'n'),
    ('→', 'benchmarking CPUs with fs-stride · studying DSA & System Design', 'n'),
]
ty, tout = 112, []
for i, (prompt, text, kind) in enumerate(lines):
    if kind == 'p' and i:
        ty += 12
    delay = 0.4 + i * 0.35
    p_color = ACCENT if prompt == '$' else ACCENT_MINT
    t_color = {'p': TEXT, 'b': TEXT, 'o': TEXT_SEC, 'n': '#d6d6e0'}[kind]
    fw = '700' if kind in 'pb' else '400'
    tout.append(
        f'<g class="ty" style="animation-delay:{delay:.2f}s">'
        + (f'<text x="64" y="{ty}" class="m" font-size="18" font-weight="700" fill="{p_color}">{esc(prompt)}</text>' if prompt else '')
        + f'<text x="{90 if prompt else 64}" y="{ty}" class="m" font-size="18" font-weight="{fw}" fill="{t_color}">{esc(text)}</text></g>'
    )
    ty += 34

th = ty + 52
tout.append(
    f'<g class="ty" style="animation-delay:{0.4 + len(lines) * 0.35:.2f}s">'
    f'<text x="64" y="{ty + 12}" class="m" font-size="18" font-weight="700" fill="{ACCENT}">$</text>'
    f'<rect x="90" y="{ty - 3}" width="11" height="20" fill="{ACCENT}" class="bl"/></g>'
)
write_svg(
    'terminal',
    HEAD.format(
        w=1200,
        h=th + 20,
        a=esc('whoami: Omprakash Panda, AI & Software Engineer at RIT Bangalore. Building MetaRadar, CLIBeats, zenomen, hayai, and fs-stride.'),
        css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}'
            '.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}',
    )
    + DEFS
    + card(1200, th + 20)
    + f'''
<rect x="24" y="24" width="1152" height="{th - 28}" rx="14" fill="{SURFACE}" stroke="{BORDER}"/>
<circle cx="50" cy="52" r="6" fill="{ACCENT_ROSE}"/><circle cx="70" cy="52" r="6" fill="#3a3a48"/><circle cx="90" cy="52" r="6" fill="{ACCENT}"/>
<text x="600" y="57" class="m" font-size="14" fill="{TEXT_MUTED}" text-anchor="middle">omprakash@panda: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{BORDER}"/>
{''.join(tout)}
</svg>''',
)


# ── 4. Featured Work / Systems Showcase Card ───────────────────────────────────
pillars = [
    ('01', 'CLIBeats', 'Kotlin · Android TUI'),
    ('02', 'MetaRadar', 'Python · Evidence AI'),
    ('03', 'Zenomen', 'Rust · OMEN Daemon'),
    ('04', 'Hayai', 'Rust · Fast Launcher'),
    ('05', 'fs-stride', 'Python · CPU Bench'),
    ('06', 'helix-cli', 'CLI · Dev Tooling'),
]
pillar_svgs = []
for idx, (num, title, sub) in enumerate(pillars):
    px = 48 + idx * 186
    pillar_svgs.append(
        f'<g class="up" style="animation-delay:{0.6 + idx * 0.08:.2f}s">'
        f'<rect x="{px}" y="292" width="170" height="78" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>'
        f'<rect x="{px}" y="292" width="170" height="78" rx="12" fill="none" stroke="url(#grad-accent)" stroke-width="2" class="hl" style="animation-delay:{1.4 + idx:.1f}s"/>'
        f'<text x="{px + 16}" y="323" class="m" font-size="12" fill="{ACCENT_ALT}">{num}</text>'
        f'<text x="{px + 44}" y="323" class="m" font-size="16" font-weight="700" fill="{TEXT}">{esc(title)}</text>'
        f'<text x="{px + 16}" y="352" class="m" font-size="12" fill="{TEXT_SEC}">{esc(sub)}</text></g>'
    )

write_svg(
    'projects',
    HEAD.format(
        w=1200,
        h=440,
        a=esc('Featured work: Systems software, AI pipelines & developer tools — CLIBeats, MetaRadar, Zenomen, Hayai, fs-stride, helix-cli.'),
        css='.hl{opacity:0;animation:hl 6s linear infinite both}'
            '@keyframes hl{0%{opacity:0}3%,15%{opacity:1}19%,100%{opacity:0}}'
            '@media (prefers-reduced-motion:reduce){.hl{opacity:0}}',
    )
    + DEFS
    + card(1200, 440)
    + f'''
<text x="48" y="68" class="m up" font-size="15" font-weight="600" fill="{ACCENT}" letter-spacing=".5">FEATURED WORK · AI, SYSTEMS &amp; TOOLS</text>
<text x="46" y="132" class="s up" font-size="48" font-weight="800" letter-spacing="-1.5" fill="{TEXT}" style="animation-delay:.1s">Systems software, AI pipelines &amp; dev tools</text>
<g class="s up" font-size="20" fill="{TEXT_SEC}" style="animation-delay:.2s">
<text x="48" y="182">From low-level Rust hardware daemons and CPU cache benchmarks to hybrid RAG architectures</text>
<text x="48" y="212">and retro terminal-inspired Android apps — built end-to-end with a focus on speed and clarity.</text>
</g>
<text x="48" y="268" class="m up" font-size="14" fill="{TEXT_MUTED}" style="animation-delay:.5s">selected repositories &amp; experiments</text>
{''.join(pillar_svgs)}
<text x="1152" y="410" class="m up" font-size="15" font-weight="600" fill="{ACCENT}" text-anchor="end" style="animation-delay:1s">github.com/{esc(LOGIN)} →</text>
</svg>''',
)


# ── 5. Live GitHub Data Cards (Stats, Highlight Tiles, Heatmap, Monthly Bars) ─
token = (
    os.environ.get('GH_TOKEN')
    or os.environ.get('GITHUB_TOKEN')
    or os.environ.get('ACCESS_TOKEN')
    or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
)
if not token:
    raise SystemExit('Missing GH_TOKEN / GITHUB_TOKEN for GraphQL query')

graphql_query = '''query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        primaryLanguage { name }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}'''

req = urllib.request.Request(
    'https://api.github.com/graphql',
    json.dumps({'query': graphql_query, 'variables': {'login': LOGIN}}).encode(),
    {
        'Authorization': f'bearer {token}',
        'User-Agent': 'profile-readme',
        'Content-Type': 'application/json',
    },
)
payload = json.load(urllib.request.urlopen(req))
if 'errors' in payload:
    raise SystemExit(f"GitHub GraphQL error: {payload['errors']}")

user_data = payload['data']['user']
cal = user_data['contributionsCollection']['contributionCalendar']
weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w['contributionDays']] for w in cal['weeks']]
days = [d for w in weeks for d in w]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
mon = lambda d: d.strftime('%b')

months = defaultdict(int)
for d, n in days:
    months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)} or dict(months)
best_month_key = max(full, key=full.get)
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

# ── 5a. Stats Card (3 tiles) ───────────────────────────────────────────────────
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
tiles = [
    (fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
    (fmt(full[best_month_key]), ['my most productive month,', dt.date(best_month_key[0], best_month_key[1], 1).strftime('%B %Y')], 0),
    (fmt(bd_n), ['my record for a single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0),
]
tile_svgs = []
for i, (big, small, hot) in enumerate(tiles):
    tx = 48 + i * 376
    if hot:
        bg_fill, fg, sub_c, bd_c = 'url(#grad-accent)', ON_ACCENT, ON_ACCENT_SUB, ACCENT
    else:
        bg_fill, fg, sub_c, bd_c = SURFACE, TEXT, TEXT_SEC, BORDER
    tile_svgs.append(
        f'<g class="up" style="animation-delay:{0.15 + i * 0.1:.2f}s">'
        f'<rect x="{tx}" y="108" width="352" height="168" rx="16" fill="{bg_fill}" stroke="{bd_c}"/>'
        f'<text x="{tx + 22}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{esc(big)}</text>'
        f'<text x="{tx + 22}" y="220" class="m" font-size="14" fill="{sub_c}">{esc(small[0])}</text>'
        f'<text x="{tx + 22}" y="242" class="m" font-size="14" fill="{sub_c}">{esc(small[1])}</text></g>'
    )

write_svg(
    'stats',
    HEAD.format(
        w=1200,
        h=316,
        a=esc(f'On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in my most productive month, {tiles[2][0]} as my record for a single day.'),
        css='',
    )
    + DEFS
    + card(1200, 316)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TEXT}">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{TEXT_MUTED}" text-anchor="end">{esc(stamp)}</text>
{''.join(tile_svgs)}
</svg>''',
)

# ── 5b. Two-Up Highlight Cards (Open Source Repos & Activity/Streak) ───────────
repos_info = user_data['repositories']
repo_count = repos_info['totalCount']
total_stars = sum(n['stargazerCount'] for n in repos_info['nodes'])
lang_counts = Counter(
    n['primaryLanguage']['name'] for n in repos_info['nodes'] if n.get('primaryLanguage')
)
top_langs = ' · '.join(lang for lang, _ in lang_counts.most_common(3)) or 'Python · Rust · Kotlin'
followers = user_data['followers']['totalCount']

# Active days & streaks in last 365 days
active_days = sum(1 for _, n in yr if n > 0)
max_streak = cur = 0
for _, n in yr:
    if n > 0:
        cur += 1
        max_streak = max(max_streak, cur)
    else:
        cur = 0
cur_streak = 0
idx_end = len(yr) - 1 if (yr and yr[-1][1] > 0) else len(yr) - 2
for i in range(idx_end, -1, -1):
    if yr[i][1] > 0:
        cur_streak += 1
    else:
        break

repo_goal = max(30, ((repo_count // 10) + 1) * 10)
repo_pct = min(repo_count / repo_goal, 1.0)
repo_bw = max(12, 484 * repo_pct)

write_svg(
    'card-repos',
    HEAD.format(
        w=580,
        h=230,
        a=esc(f'{repo_count} public repositories, {total_stars} stars. Top languages: {top_langs}.'),
        css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.2s cubic-bezier(.2,.8,.2,1) .4s both}'
            '@keyframes gr{from{transform:scaleX(0)}}',
    )
    + DEFS
    + card(580, 230)
    + f'''
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="{TEXT_SEC}" letter-spacing=".5">OPEN SOURCE · REPOSITORIES</text>
<text x="46" y="128" class="s up" font-size="62" font-weight="800" letter-spacing="-2.4" fill="{TEXT}" style="animation-delay:.1s">{fmt(repo_count)}<tspan class="m" font-size="18" font-weight="400" letter-spacing="0" fill="{TEXT_SEC}" dx="14">repos · {fmt(total_stars)} stars</tspan></text>
<rect x="48" y="152" width="484" height="10" rx="5" fill="#16161f"/><rect x="48" y="152" width="{repo_bw:.1f}" height="10" rx="5" fill="url(#grad-accent)" class="bar"/>
<text x="48" y="194" class="m" font-size="14" fill="{TEXT_MUTED}">{esc(top_langs)}</text>
<g class="up" style="animation-delay:.5s"><rect x="420" y="40" width="112" height="36" rx="10" fill="{ACCENT}"/><text x="476" y="64" class="m" font-size="15" font-weight="700" fill="{ON_ACCENT}" text-anchor="middle">repos →</text></g>
</svg>''',
)

act_pct = min(active_days / 365, 1.0)
act_bw = max(12, 484 * act_pct)
write_svg(
    'card-activity',
    HEAD.format(
        w=580,
        h=230,
        a=esc(f'{active_days} active days in the last year, best streak {max_streak} days, {followers} followers.'),
        css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.2s cubic-bezier(.2,.8,.2,1) .4s both}'
            '@keyframes gr{from{transform:scaleX(0)}}',
    )
    + DEFS
    + card(580, 230)
    + f'''
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="{TEXT_SEC}" letter-spacing=".5">CONSISTENCY · LAST 365 DAYS</text>
<text x="46" y="128" class="s up" font-size="62" font-weight="800" letter-spacing="-2.4" fill="{TEXT}" style="animation-delay:.1s">{fmt(active_days)}<tspan class="m" font-size="18" font-weight="400" letter-spacing="0" fill="{TEXT_SEC}" dx="14">active days</tspan></text>
<rect x="48" y="152" width="484" height="10" rx="5" fill="#16161f"/><rect x="48" y="152" width="{act_bw:.1f}" height="10" rx="5" fill="url(#grad-mint)" class="bar"/>
<text x="48" y="194" class="m" font-size="14" fill="{TEXT_MUTED}">streak {cur_streak}d · best {max_streak}d · {followers} followers</text>
<g class="up" style="animation-delay:.5s"><rect x="420" y="40" width="112" height="36" rx="10" fill="{ACCENT}"/><text x="476" y="64" class="m" font-size="15" font-weight="700" fill="{ON_ACCENT}" text-anchor="middle">follow →</text></g>
</svg>''',
)

# ── 5c. 26-Week Contribution Heatmap ───────────────────────────────────────────
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)] if vals else [1, 2, 3]


def shade(n):
    if not n:
        return HEATMAP_SCALE[0]
    lv = sum(n > c for c in cut)
    return HEATMAP_SCALE[lv + 1]


cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    hx = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month)
            labels.append(f'<text x="{hx:.1f}" y="112" class="m" font-size="14" fill="{TEXT_SEC}">{mon(d)}</text>')
        hy = 128 + ((d.weekday() + 1) % 7) * 42.4
        c_bg, c_fg = shade(n)
        cells.append(
            f'<g class="pop" style="animation-delay:{ci * 0.025:.3f}s">'
            f'<rect x="{hx:.1f}" y="{hy:.1f}" width="38" height="38" rx="7" fill="{c_bg}"/>'
            + (f'<text x="{hx + 19:.1f}" y="{hy + 24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{c_fg}" text-anchor="middle">{n}</text>' if n else '')
            + '</g>'
        )

six = sum(n for w_ in last for _, n in w_)
legend = ''.join(
    f'<rect x="{1000 + k * 22}" y="453" width="16" height="16" rx="4" fill="{c_bg}"/>'
    for k, (c_bg, _) in enumerate(HEATMAP_SCALE)
)
write_svg(
    'heatmap',
    HEAD.format(
        w=1200,
        h=490,
        a=esc(f'{fmt(six)} contributions in the last 6 months, shown per day.'),
        css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}'
            '@keyframes pop{from{opacity:0;transform:scale(.4)}}',
    )
    + DEFS
    + card(1200, 490)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{ACCENT}">{fmt(six)}<tspan fill="{TEXT}" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="{TEXT_MUTED}">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="{TEXT_MUTED}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{TEXT_MUTED}">more</text>
</svg>''',
)

# ── 5d. 12-Month Bar Chart ─────────────────────────────────────────────────────
keys = sorted(months)[-12:]
top = max((months[k] for k in keys), default=1) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]
    bh = max(3, 190 * n / top)
    bx = 48 + i * 92.5
    by = 300 - bh
    hot = k == best_month_key
    bar_fill = 'url(#grad-bar)' if hot else '#1e1e28'
    lbl_fill = ACCENT if hot else '#d6d6e0'
    bars.append(
        f'<rect x="{bx + 12:.1f}" y="{by:.1f}" width="66" height="{bh:.1f}" rx="6" fill="{bar_fill}" class="bar" style="animation-delay:{0.1 + i * 0.06:.2f}s"/>'
        f'<text x="{bx + 45:.1f}" y="{by - 10:.1f}" class="m up" font-size="14" font-weight="600" fill="{lbl_fill}" text-anchor="middle" style="animation-delay:{0.5 + i * 0.06:.2f}s">{fmt(n)}</text>'
        f'<text x="{bx + 45:.1f}" y="326" class="m" font-size="14" fill="{TEXT_SEC}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>'
        + (f'<text x="{bx + 45:.1f}" y="346" class="m" font-size="12" fill="{ACCENT_ALT}" text-anchor="middle">so far</text>' if k == (today.year, today.month) else '')
    )

first = next((months[k] for k in keys if months[k]), 0)
write_svg(
    'months',
    HEAD.format(
        w=1200,
        h=370,
        a=esc(f'Contributions per month over the last 12 months, from {first} to {fmt(full[best_month_key])}.'),
        css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}'
            '@keyframes gr{from{transform:scaleY(0)}}',
    )
    + DEFS
    + card(1200, 370)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{TEXT}">From {fmt(first)} to <tspan fill="{ACCENT}">{fmt(full[best_month_key])}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{BORDER}"/>
{''.join(bars)}
</svg>''',
)

print(
    'drawn',
    today,
    '| last year:', cal['totalContributions'],
    '| top month:', full[best_month_key],
    '| repos:', repo_count,
    '| stars:', total_stars,
    '| active days:', active_days,
)
