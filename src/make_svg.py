#!/usr/bin/env python3
"""Builds terminal.svg: a looping, CSS-animated terminal session for a GitHub README."""
import os
from html import escape

W, H = 880, 346
TOTAL = 26.0          # seconds per loop
CW = 8.43             # monospace char width at 14px (~0.602em)
LH = 22               # line height
X0 = 22               # left padding
TOP = 30              # first baseline
BG = "#141414"

css, body = [], []
uid = 0

def pct(t):
    return f"{max(0, min(100, t / TOTAL * 100)):.3f}%"

def nid(p):
    global uid
    uid += 1
    return f"{p}{uid}"

def vis(on, off, fade=0.15):
    fade = max(fade, 0.02)
    """Keyframes: hidden, fade in at `on`, visible until `off`, hidden after."""
    n = nid("v")
    css.append(
        f"@keyframes {n}{{0%,{pct(on)}{{opacity:0}}{pct(on+fade)},{pct(off)}{{opacity:1}}"
        f"{pct(off+0.2)},100%{{opacity:0}}}}.{n}{{opacity:0;animation:{n} {TOTAL}s linear infinite}}"
    )
    return n

def t(x, y, s, cls="tx", extra=""):
    return f'<text x="{x:.1f}" y="{y}" class="{cls}"{extra}>{escape(s)}</text>'

def group(cls, inner):
    body.append(f'<g class="{cls}">{"".join(inner)}</g>')

def command(y, cmd, t0, off, label, status, ok=True):
    """Typed command + header bar + loader. Returns time output starts."""
    n = len(cmd)
    t_type_end = t0 + 0.35 + n * 0.075
    t_submit = t_type_end + 0.3
    t_out = t_submit + 0.75
    cx = X0 + 2 * CW  # after "❯ "
    # header bar (appears on submit)
    bar = vis(t_submit, off, 0.12)
    group(bar, [f'<rect x="0" y="{y-16}" width="{W}" height="26" fill="#1f1f1f"/>',
                f'<rect x="0" y="{y-16}" width="3" height="26" fill="#ff3355"/>'])
    # status (appears when output starts)
    st = vis(t_out, off, 0.1)
    group(st, [t(W - 22, y, status, "ok" if ok else "bad", ' text-anchor="end"')])
    # prompt + command text
    pv = vis(t0, off, 0.05)
    group(pv, [t(X0, y, "❯", "p"), t(cx, y, cmd, "cmd")])
    # typing cover: slides right in steps, one char at a time
    cn = nid("c")
    css.append(
        f"@keyframes {cn}{{0%,{pct(t0+0.35)}{{transform:translateX(0);animation-timing-function:steps({n},end)}}"
        f"{pct(t_type_end)},100%{{transform:translateX({n*CW+2:.1f}px)}}}}"
        f".{cn}{{animation:{cn} {TOTAL}s linear infinite}}"
    )
    cur = vis(t0, t_submit, 0.05)
    cv = vis(t0, t_type_end + 0.05, 0.02)
    body.append(
        f'<g class="{cv}"><g class="{cn}"><rect x="{cx-1:.1f}" y="{y-15}" width="{n*CW+30:.1f}" height="22" fill="{BG}"/>'
        f'<g class="{cur}"><rect class="blink" x="{cx-1:.1f}" y="{y-14}" width="9" height="18" fill="#ff3355"/></g></g></g>'
    )
    # loader row: spinner + label + growing bar
    ld = vis(t_submit + 0.05, t_out - 0.15, 0.05)
    ly = y + LH + 6
    gn = nid("g")
    css.append(
        f"@keyframes {gn}{{0%,{pct(t_submit)}{{transform:scaleX(0)}}{pct(t_out-0.15)},100%{{transform:scaleX(1)}}}}"
        f".{gn}{{transform-box:fill-box;transform-origin:left;animation:{gn} {TOTAL}s linear infinite}}"
    )
    lx = X0 + 2 * CW + len(label) * CW + 14
    group(ld, [f'<g transform="translate({X0+6},{ly-5})"><circle r="6" fill="none" stroke="#3a3a3a" stroke-width="2"/>'
               f'<path class="spin" d="M0 -6 A6 6 0 0 1 6 0" fill="none" stroke="#ff3355" stroke-width="2"/></g>',
               t(X0 + 2 * CW, ly, label + "…", "dim"),
               f'<rect x="{lx:.1f}" y="{ly-11}" width="180" height="12" fill="#2a2a2a"/>',
               f'<rect class="{gn}" x="{lx:.1f}" y="{ly-11}" width="180" height="12" fill="#ff3355"/>'])
    return t_out

def lines(y, t0, off, rows, step=0.07):
    """rows: list of lists of (x, text, cls). Each row prints after the previous."""
    for i, row in enumerate(rows):
        g = vis(t0 + i * step, off, 0.04)
        group(g, [t(x, y + i * LH, s, c) for x, s, c in row])
    return y + len(rows) * LH

def rule(y, on, off):
    g = vis(on, off, 0.1)
    group(g, [f'<line x1="{X0}" x2="{W-X0}" y1="{y}" y2="{y}" stroke="#333" stroke-dasharray="3 4"/>'])

# ---------- Scene 1: whoami + ls ----------
S1_END = 8.6
lines(TOP, 0.0, S1_END, [[(X0, "Last login: Sun Dec 20 on ttys000", "dim")]])
y = TOP + LH + 18
o = command(y, "whoami", 0.4, S1_END, "resolving identity", "✓ 0.38s")
y = lines(y + LH + 6, o, S1_END, [
    [(X0, "GHCANX", "b"), (X0 + 7 * CW, "· rowenpm.work · Toronto", "dim")],
    [(X0, "Full-stack and systems developer: Cloudflare Workers, Laravel, Odoo,", "tx")],
    [(X0, "payments (Stripe, BTCPay/Monero) and hardened Linux servers.", "tx")],
])
rule(y - 8, o + 0.25, S1_END)
y += 22
o2 = command(y, "ls", o + 0.6, S1_END, "reading ~/projects", "✓ 0.71s")
cols = [X0, X0 + 215, X0 + 430, X0 + 645]
items = ["▸ melee-unlocked", "▸ melee-stagebuilder", "◆ manacle", "▸ melee-unlocked-stage…",
         "▸ postfalcon-cloudflare", "▸ GHCANX", "▸ TES3MP-DEPLOYMENT", "▸ slippi-direct-link",
         "▸ slippi-js-analyzer", "◆ ssbm.win", "◆ xmrship.com", "◆ endlesscarousel.pink"]
rows = [[(cols[c], items[r * 4 + c], "tx") for c in range(4)] for r in range(3)]
rows.append([(X0, "12 items · ◆ live site · ▸ repo", "dim")])
lines(y + LH + 6, o2, S1_END, rows)

# ---------- Scene 2: open melee-unlocked ----------
S2_START, S2_END = S1_END + 0.3, 16.4
y = TOP
o = command(y, "open melee-unlocked", S2_START, S2_END, "fetching project", "✓ 0.62s")
k = X0 + 16
card = [
    [(k, "melee-unlocked", "b"), (k + 15 * CW, "repository · Melee & Slippi", "dim")],
    [(k, "Native PC source port of Super Smash Bros. Melee. Upstreamed: Linux", "tx")],
    [(k, "launcher and AppImage, the in-game Stage Builder, replay export to MP4.", "tx")],
    [(k, "Fork adds one-file Windows release, custom and physics stages.", "tx")],
    [(k, "lang", "dim"), (k + 9 * CW, "C++", "tx")],
    [(k, "license", "dim"), (k + 9 * CW, "GPL-3.0", "tx")],
    [(k, "fork of", "dim"), (k + 9 * CW, "Hero88go/melee-unlocked", "tx")],
    [(k, "tags", "dim"), (k + 9 * CW, "#source-port #rollback #windows #linux #slippi", "r")],
    [(k, "repo", "dim"), (k + 9 * CW, "github.com/GHCANX/melee-unlocked", "u")],
]
cy = y + LH + 6
end = lines(cy, o, S2_END, card, 0.08)
bg = vis(o, S2_END, 0.1)
group(bg, [f'<rect x="{X0}" y="{cy-16}" width="3" height="{end-cy+4}" fill="#ff3355"/>'])

# ---------- Scene 3: log + call to action ----------
S3_START, S3_END = S2_END + 0.3, TOTAL - 0.4
y = TOP
o = command(y, "log", S3_START, S3_END, "reading git log", "✓ 0.54s")
log = [("2026-12-20", "GHCANX"), ("2026-12-20", "melee-unlocked"), ("2026-12-19", "melee-stagebuilder"), ("2026-12-19", "manacle"),
       ("2026-12-17", "melee-unlocked-stagebuilder"), ("2026-12-17", "postfalcon-cloudflare"),
       ("2026-12-10", "TES3MP-DEPLOYMENT"), ("2026-11-25", "slippi-direct-link"),
       ("2026-10-16", "slippi-js-analyzer")]
end = lines(y + LH + 6, o, S3_END, [[(X0, d, "r"), (X0 + 12 * CW, "▸ " + n, "tx")] for d, n in log], 0.06)
cta_t = o + 0.06 * len(log) + 0.5
cta = vis(cta_t, S3_END, 0.3)
group(cta, [f'<rect x="{X0}" y="{end-2}" width="{W-2*X0}" height="40" fill="#ff3355"/>',
            t(X0 + 16, end + 23, "▶  Click to open the live terminal and explore every project", "cta")])

# ---------- assemble ----------
style = f"""
.tx,.dim,.p,.cmd,.b,.r,.u,.ok,.bad,.cta,.title{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono","Liberation Mono",monospace;font-size:14px}}
.tx{{fill:#e6e6e6}}.dim{{fill:#8a8a8a}}.p{{fill:#ff3355;font-weight:700}}.cmd{{fill:#fff;font-weight:700}}
.b{{fill:#fff;font-weight:700}}.r{{fill:#ff6680}}.u{{fill:#e6e6e6;text-decoration:underline}}
.ok{{fill:#7ddc9a;font-size:12.5px}}.bad{{fill:#ff3355;font-size:12.5px}}
.cta{{fill:#fff;font-weight:700}}.title{{fill:#8a8a8a;font-size:12.5px}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.spin{{transform-box:view-box;animation:spin .7s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation-duration:0s!important;animation-iteration-count:1!important}}}}
""" + "\n".join(css)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H+36}" role="img" aria-labelledby="ttl desc">
<title id="ttl">GHCANX projects terminal</title>
<desc id="desc">An animated terminal that types whoami, ls, open melee-unlocked and log to tour the projects on rowenpm.work and github.com/GHCANX.</desc>
<style>{style}</style>
<rect width="{W}" height="{H+36}" rx="12" fill="{BG}"/>
<path d="M0 12a12 12 0 0 1 12-12h{W-24}a12 12 0 0 1 12 12v24H0z" fill="#222"/>
<circle cx="22" cy="18" r="6" fill="#ff3355"/><circle cx="42" cy="18" r="6" fill="#444"/><circle cx="62" cy="18" r="6" fill="#444"/>
<text x="84" y="22" class="title">guest@rowenpm.work: ~/projects</text>
<g transform="translate(0,36)">
{chr(10).join(body)}
</g>
</svg>'''
# viewBox includes title bar; content group is shifted down by 36
svg = svg.replace(f'height="{H}" viewBox', f'height="{H+36}" viewBox')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "terminal.svg")
open(OUT, "w").write(svg)
print("wrote terminal.svg", len(svg), "bytes")
