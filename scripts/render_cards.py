#!/usr/bin/env python3
"""Render a matte midtone, Swiss-editorial GitHub profile (zero AI-slop clichés).
Generates dual-theme (dark & light) + responsive (desktop & mobile) SVG cards,
README.md, and a local preview.html from profile.json + data/stats.json.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "profile.json"
STATS_PATH = ROOT / "data" / "stats.json"
CARDS_DIR = ROOT / "cards"
README_PATH = ROOT / "README.md"
PREVIEW_PATH = ROOT / "preview.html"

FONT_SANS = (
    "'Helvetica Neue', Helvetica, Arial, -apple-system, BlinkMacSystemFont, "
    "'Segoe UI', sans-serif"
)
FONT_MONO = (
    "ui-monospace, 'SF Mono', SFMono-Regular, 'IBM Plex Mono', Menlo, Consolas, monospace"
)

# Restrained matte midtone palettes — no crushed blacks, no pure whites, no neon glows.
THEMES: dict[str, dict[str, object]] = {
    "dark": {
        "page": "#202328",
        "surface": "#2a2e34",
        "inset": "#23272c",
        "step": "#343941",
        "rule": "#434952",
        "rule_soft": "#373c44",
        "ink": "#e4e3de",
        "ink_soft": "#b7b9b4",
        "ink_muted": "#878b89",
        "accent": "#c98b5b",      # muted terracotta / signal ochre
        "accent_soft": "#7d96a8", # dusty steel slate
        "levels": ["#333840", "#4d5662", "#6d7d8c", "#a38f7c", "#c98b5b"],
        "lang_colors": ["#7d96a8", "#9a958b", "#c98b5b", "#6f8f82", "#8e8296", "#5e6a75"],
        "art_stroke": "#9da4ac",
        "art_accent": "#c98b5b",
    },
    "light": {
        "page": "#d8d5ce",
        "surface": "#e4e2dc",
        "inset": "#dad7d0",
        "step": "#cfccc4",
        "rule": "#bdb9b0",
        "rule_soft": "#cdc9c1",
        "ink": "#242629",
        "ink_soft": "#4e5052",
        "ink_muted": "#727370",
        "accent": "#9e5c33",      # deep burnt ochre
        "accent_soft": "#4f687a", # muted slate blue
        "levels": ["#cfccc4", "#b2b6b8", "#889aa8", "#b38d6f", "#9e5c33"],
        "lang_colors": ["#4f687a", "#7e7970", "#9e5c33", "#4e7064", "#6e6175", "#94999e"],
        "art_stroke": "#6d7072",
        "art_accent": "#9e5c33",
    },
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def svg_doc(w: int, h: int, body: str, defs: str = "") -> str:
    # Subtle film-grain SVG texture mixed very lightly into the matte paper background
    grain_id = f"g-{w}x{h}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    <filter id="{grain_id}" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="noise"/>
      <feColorMatrix type="saturate" values="0" in="noise" result="gray"/>
      <feComponentTransfer in="gray" result="soft">
        <feFuncA type="linear" slope="0.032"/>
      </feComponentTransfer>
      <feBlend in="SourceGraphic" in2="soft" mode="overlay"/>
    </filter>
    {defs}
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>
  <g filter="url(#{grain_id})">
    {body}
  </g>
</svg>
'''


def optical_sculpture(cx: float, cy: float, rx: float, ry: float, rings: int, t: dict) -> str:
    """Bespoke geometric wave/refraction line sculpture referencing glide & optics."""
    parts = []
    # Hairline crosshair registration marks
    parts.append(
        f'<line x1="{cx - rx - 18:.1f}" y1="{cy:.1f}" x2="{cx + rx + 18:.1f}" y2="{cy:.1f}" '
        f'stroke="{t["rule"]}" stroke-width="0.8"/>'
    )
    parts.append(
        f'<line x1="{cx:.1f}" y1="{cy - ry - 18:.1f}" x2="{cx:.1f}" y2="{cy + ry + 18:.1f}" '
        f'stroke="{t["rule"]}" stroke-width="0.8"/>'
    )

    # Concentric tilted refraction curves
    for i in range(rings):
        k = (i + 1) / rings
        # Subtle organic phase warp so it feels optically crafted, not a plain bullseye
        pts = []
        steps = 64
        for s in range(steps + 1):
            a = (s / steps) * math.tau
            warp = 1.0 + 0.08 * math.sin(a * 3 + k * 2.6) + 0.04 * math.cos(a * 2 - k * 1.9)
            x = cx + math.cos(a) * rx * k * warp
            y = cy + math.sin(a) * ry * k * warp * 0.86
            pts.append(f"{x:.1f},{y:.1f}")
        is_accent = i in (rings - 4, rings - 9)
        stroke = t["art_accent"] if is_accent else t["art_stroke"]
        opacity = 0.72 if is_accent else (0.14 + 0.36 * (1 - abs(k - 0.55)))
        sw = 1.15 if is_accent else 0.8
        parts.append(
            f'<polygon points="{" ".join(pts)}" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-opacity="{opacity:.2f}"/>'
        )

    # Minimal stipple anchor dots at key intersections
    for angle_deg, radius_k, col in [
        (-38, 0.72, t["art_accent"]),
        (142, 0.58, t["ink_soft"]),
        (28, 0.42, t["ink_soft"]),
        (-135, 0.82, t["accent_soft"]),
    ]:
        ang = math.radians(angle_deg)
        dx = cx + math.cos(ang) * rx * radius_k
        dy = cy + math.sin(ang) * ry * radius_k * 0.86
        parts.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="2.8" fill="{col}"/>')

    # Clean center cursor mark (nod to glide)
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{t["surface"]}" stroke="{t["art_accent"]}" stroke-width="1.3"/>'
    )
    return "\n".join(parts)


def render_hero(profile: dict, stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    if mobile:
        w, h = 440, 440
        art = optical_sculpture(220, 268, 130, 82, 11, t)
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
        <!-- Top index rule -->
        <text x="24" y="31" class="mono" font-size="10" letter-spacing="1.2" fill="{t['ink_muted']}">INDEX / {stats['updated_at'][:4]}</text>
        <text x="{w - 24}" y="31" text-anchor="end" class="mono" font-size="10" letter-spacing="0.8" fill="{t['ink_muted']}">{stats['public_repos']} REPOS · {stats['total_contributions']} COMMITS</text>
        <line x1="24" y1="44" x2="{w - 24}" y2="44" stroke="{t['rule_soft']}"/>

        <text x="24" y="106" class="sans" font-size="48" font-weight="700" letter-spacing="-1.8" fill="{t['ink']}">Shivam</text>
        <text x="24" y="154" class="sans" font-size="48" font-weight="400" letter-spacing="-1.8" fill="{t['ink_soft']}">Kumar<tspan fill="{t['accent']}">.</tspan></text>
        <text x="26" y="180" class="mono" font-size="11.5" fill="{t['ink_muted']}">{esc(profile['handle'])}</text>

        {art}

        <line x1="24" y1="364" x2="{w - 24}" y2="364" stroke="{t['rule_soft']}"/>
        <text x="24" y="390" class="sans" font-size="13.5" fill="{t['ink_soft']}">Life is fun while making something that</text>
        <text x="24" y="409" class="sans" font-size="13.5" fill="{t['ink_soft']}">doesn’t feel real until made.</text>
        <text x="24" y="427" class="mono" font-size="9.5" fill="{t['ink_muted']}">RUST · TS · KOTLIN · JS · PYTHON · ELECTRON</text>
        '''
        return svg_doc(w, h, body)

    w, h = 1200, 410
    art = optical_sculpture(915, 206, 188, 138, 16, t)
    stack_line = "  /  ".join(s.upper() for s in profile["stack"])

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>

    <!-- Top archival masthead bar -->
    <text x="44" y="36" class="mono" font-size="11" letter-spacing="1.4" fill="{t['ink_muted']}">PROFILE MONOGRAPH  /  {stats['updated_at'][:4]}</text>
    <text x="600" y="36" text-anchor="middle" class="mono" font-size="11" letter-spacing="0.8" fill="{t['ink_muted']}">{esc(profile['handle'])}</text>
    <text x="{w - 44}" y="36" text-anchor="end" class="mono" font-size="11" letter-spacing="1.2" fill="{t['ink_muted']}">{stats['public_repos']} REPOS  ·  {stats['total_contributions']} CONTRIBUTIONS</text>
    <line x1="44" y1="52" x2="{w - 44}" y2="52" stroke="{t['rule_soft']}"/>

    <!-- Vertical drafting divider -->
    <line x1="650" y1="52" x2="650" y2="342" stroke="{t['rule_soft']}"/>

    <!-- Left typography block -->
    <text x="44" y="160" class="sans" font-size="94" font-weight="700" letter-spacing="-3.6" fill="{t['ink']}">Shivam</text>
    <text x="44" y="246" class="sans" font-size="94" font-weight="300" letter-spacing="-3.6" fill="{t['ink_soft']}">Kumar<tspan fill="{t['accent']}">.</tspan></text>

    <text x="48" y="294" class="sans" font-size="19" font-weight="400" letter-spacing="-0.2" fill="{t['ink_soft']}">Life is fun while making something that</text>
    <text x="48" y="320" class="sans" font-size="19" font-weight="400" letter-spacing="-0.2" fill="{t['ink_soft']}">doesn’t feel real until made.</text>

    <!-- Right optical contour art -->
    {art}
    <text x="676" y="76" class="mono" font-size="10" letter-spacing="1.2" fill="{t['ink_muted']}">FIG. 01 — OPTICAL MOTION STUDY</text>
    <text x="{w - 44}" y="328" text-anchor="end" class="mono" font-size="10" letter-spacing="1.0" fill="{t['ink_muted']}">LIQUID GLASS / RUST / SPATIAL UI</text>

    <!-- Bottom colophon rule -->
    <line x1="44" y1="342" x2="{w - 44}" y2="342" stroke="{t['rule_soft']}"/>
    <text x="44" y="381" class="mono" font-size="11.5" letter-spacing="0.9" fill="{t['ink_muted']}">{stack_line}</text>
    <circle cx="{w - 198}" cy="376.8" r="3.2" fill="{t['accent']}"/>
    <text x="{w - 44}" y="381" text-anchor="end" class="mono" font-size="11.5" letter-spacing="0.8" fill="{t['ink_soft']}">UPDATED {stats['updated_at']}</text>
    '''
    return svg_doc(w, h, body)


def render_metrics(stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    langs = stats.get("languages", [])
    total_lang = sum(x["count"] for x in langs) or 1
    lc = t["lang_colors"]

    if mobile:
        w, h = 440, 210
        bar_w = w - 48
        bx = 24
        segs, legend = [], []
        for i, item in enumerate(langs[:5]):
            col = lc[i % len(lc)]
            sw = max(8, (bar_w - 8) * item["count"] / total_lang)
            segs.append(f'<rect x="{bx:.1f}" y="138" width="{sw:.1f}" height="8" rx="1" fill="{col}"/>')
            bx += sw + 2
            lx = 24 + (i % 3) * 130
            ly = 168 + (i // 3) * 18
            pct = round(item["count"] * 100 / total_lang)
            legend.append(
                f'<rect x="{lx}" y="{ly - 8}" width="7" height="7" fill="{col}"/>'
                f'<text x="{lx + 12}" y="{ly - 1}" class="mono" font-size="10.5" fill="{t["ink_soft"]}">{esc(item["name"])} {pct}%</text>'
            )

        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
        <line x1="220" y1="0.5" x2="220" y2="108" stroke="{t['rule_soft']}"/>
        <line x1="0.5" y1="108" x2="{w - 0.5}" y2="108" stroke="{t['rule_soft']}"/>

        <text x="24" y="30" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t['ink_muted']}">REPOSITORIES</text>
        <text x="24" y="76" class="sans" font-size="42" font-weight="600" letter-spacing="-1.6" fill="{t['ink']}">{stats['public_repos']}</text>
        <text x="24" y="96" class="mono" font-size="10" fill="{t['ink_muted']}">{stats['original_repos']} orig · {stats['fork_repos']} fork</text>

        <text x="244" y="30" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t['ink_muted']}">CONTRIBUTIONS</text>
        <text x="244" y="76" class="sans" font-size="42" font-weight="600" letter-spacing="-1.6" fill="{t['ink']}">{stats['total_contributions']}</text>
        <text x="244" y="96" class="mono" font-size="10" fill="{t['ink_muted']}">{stats['active_days']} active days</text>

        <text x="24" y="128" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t['ink_muted']}">LANGUAGE DISTRIBUTION</text>
        {''.join(segs)}
        {''.join(legend)}
        '''
        return svg_doc(w, h, body)

    w, h = 1200, 128
    # Unified 4-column editorial ledger with hairline dividers
    c1, c2, c3 = 230, 480, 720
    bar_x0 = c3 + 32
    bar_w = w - bar_x0 - 36
    bx = bar_x0
    segs, legend = [], []
    for i, item in enumerate(langs[:5]):
        col = lc[i % len(lc)]
        sw = max(10, (bar_w - 8) * item["count"] / total_lang)
        segs.append(f'<rect x="{bx:.1f}" y="58" width="{sw:.1f}" height="10" rx="1.5" fill="{col}"/>')
        bx += sw + 2
        lx = bar_x0 + (i % 3) * 140
        ly = 96 + (i // 3) * 18
        pct = round(item["count"] * 100 / total_lang)
        legend.append(
            f'<rect x="{lx}" y="{ly - 8}" width="7" height="7" fill="{col}"/>'
            f'<text x="{lx + 13}" y="{ly - 1}" class="mono" font-size="11" fill="{t["ink_soft"]}">{esc(item["name"])} {pct}%</text>'
        )

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
    <line x1="{c1}" y1="20" x2="{c1}" y2="{h - 20}" stroke="{t['rule_soft']}"/>
    <line x1="{c2}" y1="20" x2="{c2}" y2="{h - 20}" stroke="{t['rule_soft']}"/>
    <line x1="{c3}" y1="20" x2="{c3}" y2="{h - 20}" stroke="{t['rule_soft']}"/>

    <text x="36" y="34" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['ink_muted']}">PUBLIC REPOS</text>
    <text x="36" y="84" class="sans" font-size="46" font-weight="600" letter-spacing="-1.6" fill="{t['ink']}">{stats['public_repos']}</text>
    <text x="36" y="106" class="mono" font-size="11" fill="{t['ink_muted']}">{stats['original_repos']} original · {stats['fork_repos']} forks</text>

    <text x="{c1 + 32}" y="34" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['ink_muted']}">CONTRIBUTIONS / 12M</text>
    <text x="{c1 + 32}" y="84" class="sans" font-size="46" font-weight="600" letter-spacing="-1.6" fill="{t['ink']}">{stats['total_contributions']}</text>
    <text x="{c1 + 32}" y="106" class="mono" font-size="11" fill="{t['ink_muted']}">{stats['active_days']} active days</text>

    <text x="{c2 + 32}" y="34" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['ink_muted']}">STREAKS &amp; STARS</text>
    <text x="{c2 + 32}" y="84" class="sans" font-size="46" font-weight="600" letter-spacing="-1.6" fill="{t['ink']}">{stats['longest_streak']}<tspan font-size="22" font-weight="400" fill="{t['ink_muted']}">d</tspan></text>
    <text x="{c2 + 32}" y="106" class="mono" font-size="11" fill="{t['ink_muted']}">best · {stats['current_streak']}d now · ★ {stats['total_stars']}</text>

    <text x="{bar_x0}" y="34" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['ink_muted']}">LANGUAGE MIX</text>
    {''.join(segs)}
    {''.join(legend)}
    '''
    return svg_doc(w, h, body)


def render_tile(tile: dict, idx: int, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    w, h = (440, 128) if mobile else (386, 152)
    num = f"0{idx + 1}"
    accent_bar = t["accent"] if idx == 0 else t["rule"]
    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
    <rect x="0.5" y="0.5" width="{w - 1}" height="2.5" rx="1" fill="{accent_bar}" opacity="{'0.9' if idx == 0 else '0.5'}"/>
    <text x="26" y="34" class="mono" font-size="11" letter-spacing="1.2" fill="{t['accent'] if idx == 0 else t['ink_muted']}">{num}</text>
    <text x="{w - 26}" y="34" text-anchor="end" class="mono" font-size="13" fill="{t['ink_muted']}">↓</text>
    <line x1="26" y1="46" x2="{w - 26}" y2="46" stroke="{t['rule_soft']}"/>
    <text x="26" y="{82 if mobile else 88}" class="sans" font-size="{24 if mobile else 26}" font-weight="600" letter-spacing="-0.6" fill="{t['ink']}">{esc(tile['title'])}</text>
    <text x="26" y="{106 if mobile else 116}" class="sans" font-size="13.5" fill="{t['ink_soft']}">{esc(tile['lines'][0])}</text>
    <text x="26" y="{122 if mobile else 135}" class="sans" font-size="13.5" fill="{t['ink_soft']}">{esc(tile['lines'][1]) if not mobile else ''}</text>
    '''
    return svg_doc(w, h, body)


def render_calendar(stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    days = stats.get("contributions", [])
    levels = t["levels"]

    if days:
        first_date = dt.date.fromisoformat(days[0]["date"])
        pad = (first_date.weekday() + 1) % 7
        padded = [None] * pad + days
    else:
        padded = []
    weeks = [padded[i : i + 7] for i in range(0, len(padded), 7)]

    if mobile:
        recent = weeks[-22:] if len(weeks) > 22 else weeks
        w, h = 440, 198
        cell, step = 13, 17
        ox, oy = 32, 68
        cells, labels = [], []
        last_m = None
        for wi, wk in enumerate(recent):
            for di, day in enumerate(wk):
                if day is None:
                    continue
                if di == 0:
                    m_abbr = dt.date.fromisoformat(day["date"]).strftime("%b").upper()
                    if m_abbr != last_m:
                        labels.append(
                            f'<text x="{ox + wi * step}" y="{oy - 8}" class="mono" font-size="9" letter-spacing="0.6" fill="{t["ink_muted"]}">{m_abbr}</text>'
                        )
                        last_m = m_abbr
                lvl = max(0, min(4, int(day.get("level", 0))))
                cells.append(
                    f'<rect x="{ox + wi * step}" y="{oy + di * step}" width="{cell}" height="{cell}" rx="1.5" fill="{levels[lvl]}">'
                    f'<title>{day["date"]}: {day["count"]} contribution(s)</title></rect>'
                )
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
        <text x="24" y="30" class="mono" font-size="10" letter-spacing="1.2" fill="{t['ink_muted']}">ACTIVITY LEDGER · 22W</text>
        <text x="{w - 24}" y="30" text-anchor="end" class="mono" font-size="10" fill="{t['ink_soft']}">{stats['total_contributions']} total</text>
        <line x1="24" y1="42" x2="{w - 24}" y2="42" stroke="{t['rule_soft']}"/>
        {''.join(labels)}
        {''.join(cells)}
        '''
        return svg_doc(w, h, body)

    w, h = 1200, 224
    cell, step = 15, 20.6
    grid_w = len(weeks) * step
    ox = (w - grid_w) / 2
    oy = 80
    cells, labels = [], []
    last_m = None
    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk):
            if day is None:
                continue
            d_obj = dt.date.fromisoformat(day["date"])
            if di == 0:
                m_abbr = d_obj.strftime("%b").upper()
                if m_abbr != last_m and not (wi == 0 and d_obj.day > 20):
                    labels.append(
                        f'<text x="{ox + wi * step:.1f}" y="{oy - 10}" class="mono" font-size="10" letter-spacing="0.8" fill="{t["ink_muted"]}">{m_abbr}</text>'
                    )
                    last_m = m_abbr
            lvl = max(0, min(4, int(day.get("level", 0))))
            cells.append(
                f'<rect x="{ox + wi * step:.1f}" y="{oy + di * step:.1f}" width="{cell}" height="{cell}" rx="2" fill="{levels[lvl]}">'
                f'<title>{day["date"]}: {day["count"]} contribution(s)</title></rect>'
            )

    dr = stats.get("date_range", {})
    leg_x = w - 190
    leg = [f'<text x="{leg_x - 36}" y="36" class="mono" font-size="10" fill="{t["ink_muted"]}">LESS</text>']
    for i, c in enumerate(levels):
        leg.append(f'<rect x="{leg_x + i * 17}" y="26" width="12" height="12" rx="1.5" fill="{c}"/>')
    leg.append(f'<text x="{leg_x + 5 * 17 + 6}" y="36" class="mono" font-size="10" fill="{t["ink_muted"]}">MORE</text>')

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
    <text x="40" y="36" class="mono" font-size="10.5" letter-spacing="1.2" fill="{t['ink_muted']}">ACTIVITY LEDGER  /  {dr.get('start', '')} — {dr.get('end', '')}</text>
    {''.join(leg)}
    <line x1="40" y1="50" x2="{w - 40}" y2="50" stroke="{t['rule_soft']}"/>
    {''.join(labels)}
    {''.join(cells)}
    '''
    return svg_doc(w, h, body)


def render_project(proj: dict, index_num: int, stars: int, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    idx_str = f"{index_num:02d}"
    star_txt = f"★ {stars}  ·  " if stars > 0 else ""

    if mobile:
        w, h = 440, 108
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="5" fill="{t['surface']}" stroke="{t['rule']}"/>
        <text x="20" y="34" class="mono" font-size="11" fill="{t['ink_muted']}">{idx_str}</text>
        <text x="48" y="35" class="sans" font-size="18" font-weight="600" letter-spacing="-0.3" fill="{t['ink']}">{esc(proj['title'])}</text>
        <text x="{w - 20}" y="34" text-anchor="end" class="mono" font-size="13" fill="{t['ink_muted']}">↗</text>
        <text x="48" y="61" class="sans" font-size="12.5" fill="{t['ink_soft']}">{esc(proj['description'][:56])}</text>
        <text x="48" y="86" class="mono" font-size="10" letter-spacing="0.6" fill="{t['ink_muted']}">{esc(star_txt + proj['stack'].upper())}</text>
        '''
        return svg_doc(w, h, body)

    w, h = 1200, 92
    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="5" fill="{t['surface']}" stroke="{t['rule']}"/>
    <text x="36" y="52" class="mono" font-size="12" fill="{t['accent'] if index_num == 1 else t['ink_muted']}">{idx_str}</text>
    <line x1="76" y1="22" x2="76" y2="70" stroke="{t['rule_soft']}"/>
    <text x="104" y="42" class="sans" font-size="21" font-weight="600" letter-spacing="-0.4" fill="{t['ink']}">{esc(proj['title'])}</text>
    <text x="104" y="66" class="sans" font-size="14.5" fill="{t['ink_soft']}">{esc(proj['description'])}</text>
    <text x="{w - 78}" y="51" text-anchor="end" class="mono" font-size="11.5" letter-spacing="0.6" fill="{t['ink_muted']}">{esc(star_txt + proj['stack'].upper())}</text>
    <text x="{w - 38}" y="52" text-anchor="end" class="mono" font-size="16" fill="{t['ink_soft']}">↗</text>
    '''
    return svg_doc(w, h, body)


def render_footer(profile: dict, stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    if mobile:
        w, h = 440, 96
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
        <text x="24" y="42" class="sans" font-size="18" font-weight="600" fill="{t['ink']}">All {stats['public_repos']} repositories</text>
        <text x="24" y="66" class="mono" font-size="10.5" fill="{t['ink_muted']}">{esc(profile['handle'])} · {stats['updated_at']}</text>
        <text x="{w - 24}" y="50" text-anchor="end" class="mono" font-size="16" fill="{t['accent']}">↗</text>
        '''
        return svg_doc(w, h, body)

    w, h = 1200, 92
    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['rule']}"/>
    <text x="40" y="44" class="sans" font-size="22" font-weight="600" letter-spacing="-0.4" fill="{t['ink']}">Browse all {stats['public_repos']} repositories on GitHub</text>
    <text x="40" y="68" class="mono" font-size="11" letter-spacing="0.6" fill="{t['ink_muted']}">{esc(profile['handle'])}  ·  DAILY AUTO-REFRESH VIA GITHUB ACTIONS  ·  {stats['updated_at']}</text>
    <text x="{w - 40}" y="54" text-anchor="end" class="mono" font-size="14" letter-spacing="0.8" fill="{t['accent']}">VIEW ARCHIVE  ↗</text>
    '''
    return svg_doc(w, h, body)


def pic(name: str, alt: str, width: str = "100%") -> str:
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="./cards/dark/{name}-mobile.svg">\n'
        f'  <source media="(prefers-color-scheme: light) and (max-width: 600px)" srcset="./cards/light/{name}-mobile.svg">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="./cards/dark/{name}.svg">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="./cards/light/{name}.svg">\n'
        f'  <img src="./cards/dark/{name}.svg" width="{width}" alt="{esc(alt)}">\n'
        "</picture>"
    )


def build_readme(profile: dict, stats: dict) -> str:
    user = profile["username"]
    lines = [
        pic("hero", f"{profile['name']} — {profile['headline']}"),
        "",
        pic("metrics", f"{stats['public_repos']} repos, {stats['total_contributions']} contributions."),
        "",
        '<p align="center">',
    ]
    for i, tile in enumerate(profile["tiles"]):
        lines.append(
            f'<a href="{tile["target"]}">{pic(f"tile-{i}", f"{tile["title"]} " + " ".join(tile["lines"]), "32%")}</a>'
        )
    lines.extend([
        "</p>",
        "",
        pic("calendar", f"Activity ledger: {stats['total_contributions']} contributions."),
        "",
    ])

    for sec in profile["sections"]:
        lines.append(f"## {sec['title']}")
        lines.append("")
        lines.append(f"<sub>{sec['subtitle']}</sub>")
        lines.append("")
        for proj in profile["projects"]:
            if proj["section"] != sec["id"]:
                continue
            url = f"https://github.com/{user}/{proj['slug']}"
            lines.append(
                f'<a href="{url}">\n{pic(f"project-{proj["slug"]}", f"{proj["title"]} — {proj["description"]}")}\n</a>'
            )
            lines.append("")

    lines.extend([
        f'<a href="https://github.com/{user}?tab=repositories">',
        pic("footer", f"Browse all {stats['public_repos']} repositories on GitHub"),
        "</a>",
        "",
        f"<sub>Refreshed daily by GitHub Actions · {stats['updated_at']}</sub>",
        "",
    ])
    return "\n".join(lines)


def build_preview(profile: dict, stats: dict) -> str:
    sections_html = []
    for sec in profile["sections"]:
        cards = [
            f'<img class="row" data-name="project-{p["slug"]}" src="./cards/dark/project-{p["slug"]}.svg" alt="{esc(p["title"])}">'
            for p in profile["projects"] if p["section"] == sec["id"]
        ]
        sections_html.append(f'<h2>{esc(sec["title"])}</h2><p class="sub">{esc(sec["subtitle"])}</p>' + "".join(cards))

    tiles = "".join(
        f'<img data-name="tile-{i}" src="./cards/dark/tile-{i}.svg" alt="{esc(t["title"])}">'
        for i, t in enumerate(profile["tiles"])
    )
    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(profile["name"])} · Profile Preview</title>
  <style>
    :root {{ --bg: #202328; --fg: #e4e3de; --muted: #878b89; --bd: #434952; --pill: #2a2e34; }}
    :root[data-theme="light"] {{ --bg: #d8d5ce; --fg: #242629; --muted: #666764; --bd: #b5b1a8; --pill: #e4e2dc; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 28px 20px 64px; background: var(--bg); color: var(--fg); font-family: {FONT_SANS}; }}
    .toolbar {{ max-width: 920px; margin: 0 auto 18px; display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: var(--muted); font-family: {FONT_MONO}; }}
    button {{ appearance: none; border: 1px solid var(--bd); background: var(--pill); color: var(--fg); padding: 6px 12px; border-radius: 4px; cursor: pointer; font-family: {FONT_MONO}; font-size: 11px; }}
    .wrap {{ max-width: 920px; margin: 0 auto; display: flex; flex-direction: column; gap: 12px; }}
    .tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
    img {{ width: 100%; height: auto; display: block; }}
    .row {{ margin-top: 6px; }}
    h2 {{ margin: 22px 0 2px; font-size: 18px; font-weight: 600; letter-spacing: -0.2px; }}
    .sub {{ margin: 0 0 8px; font-size: 12.5px; color: var(--muted); }}
    @media (max-width: 600px) {{ .tiles {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <div class="toolbar">
    <span>{esc(profile["handle"])}  /  MIDTONE EDITORIAL PREVIEW</span>
    <div style="display:flex;gap:8px">
      <button onclick="toggleTheme()">LIGHT / DARK</button>
      <button onclick="toggleWidth()">MOBILE / DESKTOP</button>
    </div>
  </div>
  <div class="wrap" id="wrap">
    <img data-name="hero" src="./cards/dark/hero.svg" alt="Hero">
    <img data-name="metrics" src="./cards/dark/metrics.svg" alt="Metrics">
    <div class="tiles">{tiles}</div>
    <img data-name="calendar" src="./cards/dark/calendar.svg" alt="Calendar">
    {''.join(sections_html)}
    <img data-name="footer" src="./cards/dark/footer.svg" alt="Footer">
  </div>
  <script>
    let theme = 'dark', mobile = false;
    function sync() {{
      document.documentElement.setAttribute('data-theme', theme);
      document.getElementById('wrap').style.maxWidth = mobile ? '420px' : '920px';
      document.querySelectorAll('img[data-name]').forEach(img => {{
        img.src = `./cards/${{theme}}/${{img.dataset.name}}${{mobile ? '-mobile' : ''}}.svg`;
      }});
    }}
    function toggleTheme() {{ theme = theme === 'dark' ? 'light' : 'dark'; sync(); }}
    function toggleWidth() {{ mobile = !mobile; sync(); }}
  </script>
</body>
</html>
'''


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    stats = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    stars_map = stats.get("stars_by_repo", {})

    count = 0
    for theme in ("dark", "light"):
        out = CARDS_DIR / theme
        for mobile in (False, True):
            sfx = "-mobile" if mobile else ""
            write(out / f"hero{sfx}.svg", render_hero(profile, stats, theme, mobile))
            write(out / f"metrics{sfx}.svg", render_metrics(stats, theme, mobile))
            write(out / f"calendar{sfx}.svg", render_calendar(stats, theme, mobile))
            write(out / f"footer{sfx}.svg", render_footer(profile, stats, theme, mobile))
            count += 4
            for i, tile in enumerate(profile["tiles"]):
                write(out / f"tile-{i}{sfx}.svg", render_tile(tile, i, theme, mobile))
                count += 1
            for idx, proj in enumerate(profile["projects"], start=1):
                stars = int(stars_map.get(proj["slug"], 0))
                write(out / f"project-{proj['slug']}{sfx}.svg", render_project(proj, idx, stars, theme, mobile))
                count += 1

    write(README_PATH, build_readme(profile, stats))
    write(PREVIEW_PATH, build_preview(profile, stats))
    print(f"Generated {count} editorial midtone SVG cards + README.md + preview.html")


if __name__ == "__main__":
    main()
