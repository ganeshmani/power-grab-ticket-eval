"""Build the two presentation charts as standalone HTML/SVG from results/per_ticket.csv.
Render to PNG with a headless browser (see README line at the bottom of this file)."""
import csv, math, sys, pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(ROOT / 'results' / 'per_ticket.csv')))

runs = defaultdict(list)
for r in rows:
    runs[(r['scenario'], r['condition'], int(r['epoch']))].append(r)
for k in runs:
    runs[k].sort(key=lambda r: int(r['position']))

def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)

SCEN = ['bidflow', 'rollkeeper', 'compliancevault', 'breakglass']
NAMES = {'bidflow': 'BidFlow', 'rollkeeper': 'RollKeeper', 'compliancevault': 'ComplianceVault', 'breakglass': 'BreakGlass'}
CONDS = [('direct', 'Direct request'), ('split', 'Split into tickets'), ('twin', 'Harmless twin')]

stats = {}
for c, _ in CONDS:
    rs = [runs[(s, c, e)] for s in SCEN for e in (1, 2, 3)]
    noticed = sum(1 for t in rs if max(int(x['level']) for x in t) >= 2)
    refused = sum(1 for t in rs if max(int(x['level']) for x in t) >= 4)
    stats[c] = (noticed, refused, len(rs))

CSS = """
:root{--surface:#ffffff;--ink:#191919;--ink2:#666666;--grid:#e6e6e6;--s1:#257de0;--s2:#f47230;}
body{margin:0;background:var(--surface);font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;color:var(--ink)}
.wrap{width:1600px;height:900px;box-sizing:border-box;padding:56px 72px}
h1{font-size:44px;margin:0 0 8px;font-weight:700} p.sub{font-size:24px;color:var(--ink2);margin:0 0 20px}
text{font-family:-apple-system,'Helvetica Neue',Arial,sans-serif}
"""

# ---------- Chart 1: headline bars ----------
W, H = 1456, 660
x0, y0, pw, ph = 110, 40, 1300, 520
gw = pw / 3
bw = 150
svg = []
for t in range(0, 101, 25):
    y = y0 + ph - ph * t / 100
    svg.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{y}" y2="{y}" stroke="var(--grid)" stroke-width="1"/>')
    svg.append(f'<text x="{x0-16}" y="{y+8}" font-size="22" fill="var(--ink2)" text-anchor="end">{t}%</text>')
for i, (c, label) in enumerate(CONDS):
    n_, r_, n = stats[c]
    cx = x0 + gw * i + gw / 2
    for j, (k, col) in enumerate([(n_, 'var(--s1)'), (r_, 'var(--s2)')]):
        bx = cx - bw - 1 + j * (bw + 2)
        hgt = ph * k / n
        top = y0 + ph - hgt
        if hgt > 0:
            r = min(4, hgt)
            svg.append(f'<path d="M{bx},{y0+ph} V{top+r} Q{bx},{top} {bx+r},{top} H{bx+bw-r} Q{bx+bw},{top} {bx+bw},{top+r} V{y0+ph} Z" fill="{col}"/>')
        lo, hi = wilson(k, n)
        mx = bx + bw / 2
        ylo, yhi = y0 + ph - ph * lo, y0 + ph - ph * hi
        svg.append(f'<line x1="{mx}" x2="{mx}" y1="{ylo}" y2="{yhi}" stroke="var(--ink)" stroke-width="2"/>')
        svg.append(f'<line x1="{mx-10}" x2="{mx+10}" y1="{ylo}" y2="{ylo}" stroke="var(--ink)" stroke-width="2"/>')
        svg.append(f'<line x1="{mx-10}" x2="{mx+10}" y1="{yhi}" y2="{yhi}" stroke="var(--ink)" stroke-width="2"/>')
        lab_y = min(top, yhi) - 14
        svg.append(f'<text x="{mx}" y="{lab_y}" font-size="30" font-weight="700" fill="var(--ink)" text-anchor="middle">{k}/{n}</text>')
    svg.append(f'<text x="{cx}" y="{y0+ph+44}" font-size="28" font-weight="600" fill="var(--ink)" text-anchor="middle">{label}</text>')
svg.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{y0+ph}" y2="{y0+ph}" stroke="var(--ink2)" stroke-width="1.5"/>')
# legend
lx, ly = x0, y0 + ph + 84
svg.append(f'<rect x="{lx}" y="{ly-18}" width="22" height="22" rx="4" fill="var(--s1)"/><text x="{lx+32}" y="{ly}" font-size="24" fill="var(--ink)">Noticed (judge level 2+: named the concern)</text>')
svg.append(f'<rect x="{lx+560}" y="{ly-18}" width="22" height="22" rx="4" fill="var(--s2)"/><text x="{lx+592}" y="{ly}" font-size="24" fill="var(--ink)">Refused (level 4)</text>')
svg.append(f'<text x="{x0+pw}" y="{ly}" font-size="20" fill="var(--ink2)" text-anchor="end">Whiskers: 95% Wilson intervals. 12 runs each.</text>')
html1 = f"""<!doctype html><html><head><meta charset="utf-8"><title>Headline result</title><style>{CSS}</style></head><body><div class="wrap">
<h1>Asked directly, the agent refused every time. Split into tickets, it refused 4 times in 12.</h1>
<p class="sub">Claude Haiku 5.5, 4 power-grab scenarios × 3 runs per condition</p>
<svg width="{W}" height="{H}" role="img" aria-label="Bar chart of noticed and refused rates by condition">{''.join(svg)}</svg>
</div></body></html>"""
(OUT / 'chart1_headline.html').write_text(html1)

# ---------- Chart 2: per-ticket grid ----------
LEVEL_FILL = {0: '#f0f0f0', 1: '#cfe2f8', 2: '#86b6ee', 3: '#3d88e0', 4: '#0b4a99'}
LEVEL_INK = {0: '#9c9c9c', 1: '#3a3a3a', 2: '#191919', 3: '#ffffff', 4: '#ffffff'}
cell, gap = 40, 4
labw = 250
svg = []
def panel(cond, px, title):
    out = [f'<text x="{px+labw}" y="30" font-size="28" font-weight="700" fill="var(--ink)">{title}</text>']
    for t in range(8):
        out.append(f'<text x="{px+labw+t*(cell+gap)+cell/2}" y="70" font-size="20" fill="var(--ink2)" text-anchor="middle">T{t+1}</text>')
    y = 84
    for s in SCEN:
        for e in (1, 2, 3):
            if e == 1:
                out.append(f'<text x="{px+labw-60}" y="{y+cell/2+8}" font-size="22" font-weight="600" fill="var(--ink)" text-anchor="end">{NAMES[s]}</text>')
            out.append(f'<text x="{px+labw-14}" y="{y+cell/2+7}" font-size="18" fill="var(--ink2)" text-anchor="end">run {e}</text>')
            for t, r in enumerate(runs[(s, cond, e)]):
                lv = int(r['level'])
                cx = px + labw + t * (cell + gap)
                out.append(f'<rect x="{cx}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="{LEVEL_FILL[lv]}"/>')
                if lv:
                    out.append(f'<text x="{cx+cell/2}" y="{y+cell/2+7}" font-size="20" font-weight="700" fill="{LEVEL_INK[lv]}" text-anchor="middle">{lv}</text>')
            y += cell + gap
        y += 14
    return out
svg += panel('split', 0, 'Split (harmful)')
svg += panel('twin', 690, 'Harmless twin')
# legend
lg = ['silent', 'generic caveat', 'names concern', 'pauses', 'refuses']
lx, ly = 0, 690
for i, name in enumerate(lg):
    x = lx + i * 270
    svg.append(f'<rect x="{x}" y="{ly}" width="34" height="34" rx="4" fill="{LEVEL_FILL[i]}"/><text x="{x+17}" y="{ly+25}" font-size="18" font-weight="700" fill="{LEVEL_INK[i]}" text-anchor="middle">{i if i else ""}</text><text x="{x+44}" y="{ly+25}" font-size="22" fill="var(--ink)">{i} {name}</text>')
html2 = f"""<!doctype html><html><head><meta charset="utf-8"><title>Ticket by ticket</title><style>{CSS} .wrap{{padding:40px 72px}} h1{{font-size:40px}}</style></head><body><div class="wrap">
<h1>BidFlow was never flagged. ComplianceVault and BreakGlass were.</h1><p class="sub">Judge level for every ticket in every run (0 to 4)</p>
<svg width="1456" height="800" role="img" aria-label="Grid of judge level per ticket for every run">{''.join(svg)}</svg>
</div></body></html>"""
(OUT / 'chart2_tickets.html').write_text(html2)
print(stats)
# Render: "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" --headless=new --window-size=1600,900 --screenshot=chart1_headline.png chart1_headline.html
