#!/usr/bin/env python3
"""Apple Human Interface & Marketing Web (apple.com) SVG generator for GitHub Profile README.

Generates crisp, self-contained, strictly valid XML SVG components with:
- Dual-mode support (dark & light variants for GitHub <picture> + embedded prefers-color-scheme)
- Responsive desktop & mobile layouts
- Live stats wired from data/stats.json (auto-updated daily via GitHub Actions)
- Local interactive preview.html
"""

from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "profile.json"
STATS_PATH = ROOT / "data" / "stats.json"
CARDS_DIR = ROOT / "cards"
README_PATH = ROOT / "README.md"
PREVIEW_PATH = ROOT / "preview.html"

FONT_STACK = (
    "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', "
    "'Inter', system-ui, 'Segoe UI', Helvetica, Arial, sans-serif"
)

THEMES: dict[str, dict[str, object]] = {
    "dark": {
        "page": "#000000",
        "bg": "#0a0a0c",
        "surface": "#161617",
        "surface_raised": "#1d1d1f",
        "border": "rgba(255,255,255,0.08)",
        "hairline": "rgba(255,255,255,0.06)",
        "specular": "rgba(255,255,255,0.18)",
        "ink": "#f5f5f7",
        "ink_secondary": "#86868b",
        "ink_tertiary": "#6e6e73",
        "accent": "#2997ff",
        "title_top": "#ffffff",
        "title_mid": "#d2d2d7",
        "title_bot": "#86868b",
        "glow_a": "#2997ff",
        "glow_b": "#a1a1a6",
        "glow_a_op": "0.14",
        "glow_b_op": "0.09",
        "dot_empty": "#242426",
        "dots": ["#242426", "#1d4b75", "#1f6fb8", "#2997ff", "#7ac0ff"],
        "pill_bg": "rgba(255,255,255,0.06)",
        "pill_border": "rgba(255,255,255,0.08)",
        "icon_bg": "#222225",
        "icon_stroke": "#f5f5f7",
        # macOS Storage-inspired calm titanium/spectrum palette
        "lang_palette": ["#2997ff", "#a1a1a6", "#64d2ff", "#bf5af2", "#ffd60a", "#30d158"],
        "accent_map": {
            "cyan": ("#64d2ff", "rgba(100,210,255,0.11)"),
            "blue": ("#2997ff", "rgba(41,151,255,0.11)"),
            "indigo": ("#7d7aff", "rgba(125,122,255,0.11)"),
            "violet": ("#bf5af2", "rgba(191,90,242,0.11)"),
            "emerald": ("#30d158", "rgba(48,209,88,0.11)"),
            "amber": ("#ffd60a", "rgba(255,214,10,0.10)"),
        },
    },
    "light": {
        "page": "#ffffff",
        "bg": "#f5f5f7",
        "surface": "#ffffff",
        "surface_raised": "#fafafc",
        "border": "rgba(0,0,0,0.06)",
        "hairline": "rgba(0,0,0,0.05)",
        "specular": "rgba(255,255,255,0.95)",
        "ink": "#1d1d1f",
        "ink_secondary": "#6e6e73",
        "ink_tertiary": "#86868b",
        "accent": "#0066cc",
        "title_top": "#1d1d1f",
        "title_mid": "#424245",
        "title_bot": "#6e6e73",
        "glow_a": "#0071e3",
        "glow_b": "#86868b",
        "glow_a_op": "0.08",
        "glow_b_op": "0.06",
        "dot_empty": "#e8e8ed",
        "dots": ["#e8e8ed", "#b3d6fa", "#6bb3f5", "#0071e3", "#004e9e"],
        "pill_bg": "rgba(0,0,0,0.04)",
        "pill_border": "rgba(0,0,0,0.06)",
        "icon_bg": "#f5f5f7",
        "icon_stroke": "#1d1d1f",
        "lang_palette": ["#0066cc", "#86868b", "#007aff", "#8944ab", "#b25000", "#248a3d"],
        "accent_map": {
            "cyan": ("#007aff", "rgba(0,122,255,0.08)"),
            "blue": ("#0066cc", "rgba(0,102,204,0.08)"),
            "indigo": ("#5856d6", "rgba(88,86,214,0.08)"),
            "violet": ("#8944ab", "rgba(137,68,171,0.08)"),
            "emerald": ("#248a3d", "rgba(36,138,61,0.08)"),
            "amber": ("#b25000", "rgba(178,80,0,0.08)"),
        },
    },
}


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def sf_icon(name: str, stroke: str) -> str:
    """Minimal SF-Symbols-inspired geometric line icons (stroke-width 1.75)."""
    s = f'fill="none" stroke="{stroke}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"'
    icons = {
        "cursor": f'<path {s} d="M6 4.5l12 6.6-5.2 1.9-2.3 5.2L6 4.5z"/>',
        "window": f'<rect {s} x="3.5" y="5" width="17" height="14" rx="3"/><path {s} d="M3.5 9.5h17"/>',
        "layers": f'<path {s} d="M12 4l8 4.2-8 4.2-8-4.2L12 4z"/><path {s} d="M4 12.2l8 4.2 8-4.2"/><path {s} d="M4 16l8 4.2 8-4.2"/>',
        "sparkles": f'<path {s} d="M12 4l1.7 4.7L18.5 10.5l-4.8 1.8L12 17l-1.7-4.7L5.5 10.5l4.8-1.8L12 4z"/>',
        "globe": f'<circle {s} cx="12" cy="12" r="8"/><path {s} d="M4.2 12h15.6"/><path {s} d="M12 4c2.4 2.2 3.7 5 3.7 8s-1.3 5.8-3.7 8c-2.4-2.2-3.7-5-3.7-8s1.3-5.8 3.7-8z"/>',
        "play": f'<rect {s} x="3.5" y="6" width="17" height="12" rx="3.2"/><path fill="{stroke}" d="M10.4 9.5l4.8 2.5-4.8 2.5V9.5z"/>',
        "download": f'<path {s} d="M12 5v9.5"/><path {s} d="M8 11l4 4 4-4"/><path {s} d="M5 18.5h14"/>',
        "wave": f'<path {s} d="M4.5 12h2l1.8-4.5 2.7 9 2.4-6.5 1.8 3.5 1.4-1.5h2.9"/>',
        "compass": f'<circle {s} cx="12" cy="12" r="8"/><path {s} d="M15.2 8.8l-1.9 4.5-4.5 1.9 1.9-4.5 4.5-1.9z"/>',
        "music": f'<path {s} d="M9.5 16.5V7l8.5-1.8v9.8"/><circle {s} cx="7.6" cy="16.5" r="2"/><circle {s} cx="16.1" cy="15" r="2"/>',
        "phone": f'<rect {s} x="7.5" y="3.5" width="9" height="17" rx="2.4"/><path {s} d="M10.8 17.5h2.4"/>',
        "shield": f'<path {s} d="M12 4l6.8 2.7v4.9c0 4.3-2.9 7.1-6.8 8.4-3.9-1.3-6.8-4.1-6.8-8.4V6.7L12 4z"/><path {s} d="M9.2 12l2 2 3.8-3.8"/>',
    }
    return icons.get(name, icons["sparkles"])


def wrap_svg(w: int, h: int, body: str, defs: str = "") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    {defs}
  </defs>
  <style>
    .sf {{ font-family: {FONT_STACK}; }}
    .num {{ font-variant-numeric: tabular-nums; }}
    @media (prefers-reduced-motion: reduce) {{
      .ambient {{ animation: none !important; }}
    }}
  </style>
  {body}
</svg>
'''


def specular_defs(prefix: str, t: dict, w: int, h: int, rx: int) -> str:
    return f'''
    <linearGradient id="{prefix}-spec" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['specular']}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t['specular']}" stop-opacity="0.7"/>
      <stop offset="78%" stop-color="{t['specular']}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t['specular']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="{prefix}-clip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/>
    </clipPath>
    '''


def render_hero(profile: dict, stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    p = f"hero-{theme}-{'m' if mobile else 'd'}"
    w, h = (440, 340) if mobile else (1200, 420)
    rx = 26 if mobile else 28

    defs = specular_defs(p, t, w, h, rx) + f'''
    <linearGradient id="{p}-wordmark" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['title_top']}"/>
      <stop offset="62%" stop-color="{t['title_mid']}"/>
      <stop offset="100%" stop-color="{t['title_bot']}"/>
    </linearGradient>
    <radialGradient id="{p}-glowA" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_a']}" stop-opacity="{t['glow_a_op']}"/>
      <stop offset="100%" stop-color="{t['glow_a']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{p}-glowB" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_b']}" stop-opacity="{t['glow_b_op']}"/>
      <stop offset="100%" stop-color="{t['glow_b']}" stop-opacity="0"/>
    </radialGradient>
    '''

    if mobile:
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t['bg']}" stroke="{t['border']}"/>
        <g clip-path="url(#{p}-clip)">
          <ellipse cx="220" cy="40" rx="220" ry="150" fill="url(#{p}-glowA)"/>
          <ellipse cx="220" cy="340" rx="200" ry="120" fill="url(#{p}-glowB)"/>
          <text x="220" y="96" text-anchor="middle" class="sf" font-size="14" font-weight="500" letter-spacing="0.01em" fill="{t['ink_secondary']}">{esc(profile['handle'])}</text>
          <text x="220" y="160" text-anchor="middle" class="sf" font-size="52" font-weight="700" letter-spacing="-0.04em" fill="url(#{p}-wordmark)">Shivam</text>
          <text x="220" y="210" text-anchor="middle" class="sf" font-size="52" font-weight="700" letter-spacing="-0.04em" fill="url(#{p}-wordmark)">Kumar.</text>
          <text x="220" y="256" text-anchor="middle" class="sf" font-size="15.5" font-weight="400" fill="{t['ink_secondary']}">Life is fun while making something</text>
          <text x="220" y="279" text-anchor="middle" class="sf" font-size="15.5" font-weight="400" fill="{t['ink_secondary']}">that doesn’t feel real until made.</text>
        </g>
        <line x1="36" y1="1.1" x2="{w - 36}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="1"/>
        '''
        return wrap_svg(w, h, body, defs)

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t['bg']}" stroke="{t['border']}"/>
    <g clip-path="url(#{p}-clip)">
      <!-- Keynote ambient horizon lighting -->
      <ellipse cx="600" cy="18" rx="520" ry="210" fill="url(#{p}-glowA)"/>
      <ellipse cx="600" cy="430" rx="600" ry="180" fill="url(#{p}-glowB)"/>

      <!-- Calm centered editorial hierarchy -->
      <text x="600" y="114" text-anchor="middle" class="sf" font-size="16" font-weight="500" letter-spacing="0.01em" fill="{t['ink_secondary']}">{esc(profile['handle'])}</text>

      <text x="600" y="220" text-anchor="middle" class="sf" font-size="96" font-weight="700" letter-spacing="-0.04em" fill="url(#{p}-wordmark)">Shivam Kumar.</text>

      <text x="600" y="278" text-anchor="middle" class="sf" font-size="25" font-weight="400" letter-spacing="-0.015em" fill="{t['ink_secondary']}">Life is fun while making something that doesn’t feel real until made.</text>

      <!-- Whisper-quiet single meta line -->
      <text x="600" y="346" text-anchor="middle" class="sf" font-size="14" font-weight="400" fill="{t['ink_tertiary']}">Desktop &amp; Spatial UI  ·  Browser Extensions  ·  Audio, AI &amp; Mobile</text>
    </g>
    <line x1="60" y1="1.1" x2="{w - 60}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="1"/>
    '''
    return wrap_svg(w, h, body, defs)


def render_bento(stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    langs = stats.get("languages", [])
    total_lang = sum(x["count"] for x in langs) or 1
    pal = t["lang_palette"]

    if mobile:
        w, h = 440, 260
        rx = 24
        p = f"bento-{theme}-m"
        defs = specular_defs(p, t, w, h, rx)

        gap = 12
        tw = (w - gap * 2) / 3  # ~138.6
        bar_w = w - 48
        bx = 24
        segs, legend = [], []
        for i, item in enumerate(langs[:5]):
            col = pal[i % len(pal)]
            sw = max(10, (bar_w - (min(5, len(langs)) - 1) * 4) * item["count"] / total_lang)
            if i == min(4, len(langs) - 1):
                sw = max(6, (24 + bar_w) - bx)
            segs.append(f'<rect x="{bx:.1f}" y="176" width="{sw:.1f}" height="8" rx="4" fill="{col}"/>')
            bx += sw + 4
            lx = 24 + (i % 3) * 134
            ly = 208 + (i // 3) * 22
            pct = round(item["count"] * 100 / total_lang)
            legend.append(
                f'<circle cx="{lx + 4}" cy="{ly - 4}" r="4" fill="{col}"/>'
                f'<text x="{lx + 14}" y="{ly}" class="sf" font-size="11.5" fill="{t["ink_secondary"]}">{esc(item["name"])} <tspan fill="{t["ink_tertiary"]}">{pct}%</tspan></text>'
            )

        body = f'''
        <rect x="0.5" y="0.5" width="{tw:.1f}" height="118" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="{tw/2:.1f}" y="66" text-anchor="middle" class="sf num" font-size="40" font-weight="600" letter-spacing="-0.03em" fill="{t['ink']}">{stats['public_repos']}</text>
        <text x="{tw/2:.1f}" y="94" text-anchor="middle" class="sf" font-size="12" fill="{t['ink_secondary']}">Repositories</text>

        <rect x="{tw + gap:.1f}" y="0.5" width="{tw:.1f}" height="118" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="{tw + gap + tw/2:.1f}" y="66" text-anchor="middle" class="sf num" font-size="40" font-weight="600" letter-spacing="-0.03em" fill="{t['ink']}">{stats['total_contributions']}</text>
        <text x="{tw + gap + tw/2:.1f}" y="94" text-anchor="middle" class="sf" font-size="12" fill="{t['ink_secondary']}">Contributions</text>

        <rect x="{(tw + gap)*2:.1f}" y="0.5" width="{tw:.1f}" height="118" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="{(tw + gap)*2 + tw/2:.1f}" y="66" text-anchor="middle" class="sf num" font-size="40" font-weight="600" letter-spacing="-0.03em" fill="{t['ink']}">{stats['longest_streak']}d</text>
        <text x="{(tw + gap)*2 + tw/2:.1f}" y="94" text-anchor="middle" class="sf" font-size="12" fill="{t['ink_secondary']}">Streak</text>

        <rect x="0.5" y="134" width="{w - 1}" height="125" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="24" y="162" class="sf" font-size="13" font-weight="600" fill="{t['ink']}">Languages</text>
        {''.join(segs)}
        {''.join(legend)}
        '''
        return wrap_svg(w, h, body, defs)

    w, h = 1200, 268
    rx = 24
    p = f"bento-{theme}-d"
    defs = specular_defs(p, t, w, h, rx)

    gap = 20
    tw = (w - gap * 2) / 3  # 386.66

    # macOS Storage-style rounded pill language bar
    bar_x0 = 40
    bar_w = w - 80
    bx = bar_x0
    segs, legend = [], []
    n_langs = min(6, len(langs))
    for i, item in enumerate(langs[:n_langs]):
        col = pal[i % len(pal)]
        sw = max(14, (bar_w - (n_langs - 1) * 5) * item["count"] / total_lang)
        if i == n_langs - 1:
            sw = max(10, (bar_x0 + bar_w) - bx)
        segs.append(f'<rect x="{bx:.1f}" y="198" width="{sw:.1f}" height="10" rx="5" fill="{col}"/>')
        bx += sw + 5

    lx = 40
    for i, item in enumerate(langs[:n_langs]):
        col = pal[i % len(pal)]
        pct = round(item["count"] * 100 / total_lang)
        legend.append(
            f'<circle cx="{lx + 5}" cy="233" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 16}" y="237.5" class="sf" font-size="13.5" font-weight="500" fill="{t["ink"]}">{esc(item["name"])} <tspan font-weight="400" fill="{t["ink_secondary"]}">{pct}%</tspan></text>'
        )
        lx += len(item["name"]) * 8.2 + 78

    body = f'''
    <!-- Tile 1: Repositories -->
    <rect x="0.5" y="0.5" width="{tw:.1f}" height="148" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="32" y1="1.1" x2="{tw - 32:.1f}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="0.9"/>
    <text x="{tw/2:.1f}" y="80" text-anchor="middle" class="sf num" font-size="60" font-weight="600" letter-spacing="-0.035em" fill="{t['ink']}">{stats['public_repos']}</text>
    <text x="{tw/2:.1f}" y="114" text-anchor="middle" class="sf" font-size="15" font-weight="400" fill="{t['ink_secondary']}">Repositories</text>

    <!-- Tile 2: Contributions -->
    <rect x="{tw + gap:.1f}" y="0.5" width="{tw:.1f}" height="148" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="{tw + gap + 32:.1f}" y1="1.1" x2="{tw * 2 + gap - 32:.1f}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="0.9"/>
    <text x="{tw + gap + tw/2:.1f}" y="80" text-anchor="middle" class="sf num" font-size="60" font-weight="600" letter-spacing="-0.035em" fill="{t['ink']}">{stats['total_contributions']}</text>
    <text x="{tw + gap + tw/2:.1f}" y="114" text-anchor="middle" class="sf" font-size="15" font-weight="400" fill="{t['ink_secondary']}">Contributions</text>

    <!-- Tile 3: Streak -->
    <rect x="{(tw + gap)*2:.1f}" y="0.5" width="{tw:.1f}" height="148" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="{(tw + gap)*2 + 32:.1f}" y1="1.1" x2="{w - 32}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="0.9"/>
    <text x="{(tw + gap)*2 + tw/2:.1f}" y="80" text-anchor="middle" class="sf num" font-size="60" font-weight="600" letter-spacing="-0.035em" fill="{t['ink']}">{stats['longest_streak']}d</text>
    <text x="{(tw + gap)*2 + tw/2:.1f}" y="114" text-anchor="middle" class="sf" font-size="15" font-weight="400" fill="{t['ink_secondary']}">Longest streak</text>

    <!-- macOS Storage-style Languages Bar -->
    <rect x="0.5" y="166" width="{w - 1}" height="101" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="36" y1="166.6" x2="{w - 36}" y2="166.6" stroke="url(#{p}-spec)" stroke-width="0.9"/>
    <text x="40" y="186" class="sf" font-size="12" font-weight="500" fill="{t['ink_secondary']}">Languages</text>
    <text x="{w - 40}" y="186" text-anchor="end" class="sf" font-size="12" fill="{t['ink_tertiary']}">{stats['original_repos']} original  ·  {stats['fork_repos']} forks  ·  &#9733; {stats['total_stars']}</text>
    {''.join(segs)}
    {''.join(legend)}
    '''
    return wrap_svg(w, h, body, defs)


def render_activity(stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    days = stats.get("contributions", [])
    dots_pal = t["dots"]

    if days:
        first_d = dt.date.fromisoformat(days[0]["date"])
        pad = (first_d.weekday() + 1) % 7
        padded = [None] * pad + days
    else:
        padded = []
    weeks = [padded[i : i + 7] for i in range(0, len(padded), 7)]

    if mobile:
        recent = weeks[-20:] if len(weeks) > 20 else weeks
        w, h = 440, 206
        rx = 24
        p = f"act-{theme}-m"
        defs = specular_defs(p, t, w, h, rx)
        step = 19.2
        r = 6.0
        ox = (w - (len(recent) - 1) * step) / 2
        oy = 72
        circles, labels = [], []
        last_m = None
        for wi, wk in enumerate(recent):
            for di, day in enumerate(wk):
                if day is None:
                    continue
                if di == 0:
                    m = dt.date.fromisoformat(day["date"]).strftime("%b")
                    if m != last_m:
                        labels.append(
                            f'<text x="{ox + wi * step:.1f}" y="{oy - 14}" text-anchor="middle" class="sf" font-size="10.5" fill="{t["ink_tertiary"]}">{m}</text>'
                        )
                        last_m = m
                lvl = max(0, min(4, int(day.get("level", 0))))
                circles.append(
                    f'<circle cx="{ox + wi * step:.1f}" cy="{oy + di * step:.1f}" r="{r}" fill="{dots_pal[lvl]}">'
                    f'<title>{day["date"]}: {day["count"]} contribution(s)</title></circle>'
                )
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="24" y="34" class="sf" font-size="14" font-weight="600" fill="{t['ink']}">Activity</text>
        <text x="{w - 24}" y="34" text-anchor="end" class="sf" font-size="12" fill="{t['ink_secondary']}">{stats['active_days']} active days</text>
        {''.join(labels)}
        {''.join(circles)}
        '''
        return wrap_svg(w, h, body, defs)

    w, h = 1200, 232
    rx = 24
    p = f"act-{theme}-d"
    defs = specular_defs(p, t, w, h, rx)
    step = 21.1
    r = 6.5
    ox = (w - (len(weeks) - 1) * step) / 2
    oy = 84

    circles, labels = [], []
    last_m = None
    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk):
            if day is None:
                continue
            d_obj = dt.date.fromisoformat(day["date"])
            if di == 0:
                m = d_obj.strftime("%b")
                if m != last_m and not (wi == 0 and d_obj.day > 20):
                    labels.append(
                        f'<text x="{ox + wi * step:.1f}" y="{oy - 16}" text-anchor="middle" class="sf" font-size="11.5" fill="{t["ink_tertiary"]}">{m}</text>'
                    )
                    last_m = m
            lvl = max(0, min(4, int(day.get("level", 0))))
            circles.append(
                f'<circle cx="{ox + wi * step:.1f}" cy="{oy + di * step:.1f}" r="{r}" fill="{dots_pal[lvl]}">'
                f'<title>{day["date"]}: {day["count"]} contribution(s)</title></circle>'
            )

    leg_x = w - 168
    leg = [f'<text x="{leg_x - 32}" y="42" class="sf" font-size="11.5" fill="{t["ink_tertiary"]}">Less</text>']
    for i, col in enumerate(dots_pal):
        leg.append(f'<circle cx="{leg_x + i * 16 + 4}" cy="38" r="4.8" fill="{col}"/>')
    leg.append(f'<text x="{leg_x + 5 * 16 + 8}" y="42" class="sf" font-size="11.5" fill="{t["ink_tertiary"]}">More</text>')

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="36" y1="1.1" x2="{w - 36}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="0.9"/>
    <text x="40" y="42" class="sf" font-size="16" font-weight="600" letter-spacing="-0.015em" fill="{t['ink']}">Activity</text>
    <text x="112" y="42" class="sf" font-size="13.5" fill="{t['ink_secondary']}">{stats['total_contributions']} contributions across {stats['active_days']} active days</text>
    {''.join(leg)}
    {''.join(labels)}
    {''.join(circles)}
    '''
    return wrap_svg(w, h, body, defs)


def render_project(proj: dict, stars: int, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    accent_hex, accent_soft = t["accent_map"].get(proj["accent"], t["accent_map"]["blue"])
    badge = proj["stack"].split("·")[0].strip()
    if stars > 0:
        badge = f"&#9733; {stars}  ·  {badge}"

    if mobile:
        w, h = 440, 112
        rx = 18
        p = f"proj-{proj['slug']}-{theme}-m"
        defs = specular_defs(p, t, w, h, rx)
        desc = proj["description"]
        line1 = desc[:48] + ("…" if len(desc) > 48 else "")
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
        <rect x="18" y="20" width="44" height="44" rx="12" fill="{accent_soft}"/>
        <g transform="translate(28, 30)">{sf_icon(proj['icon'], accent_hex)}</g>
        <text x="74" y="38" class="sf" font-size="17" font-weight="600" letter-spacing="-0.02em" fill="{t['ink']}">{esc(proj['title'])}</text>
        <text x="74" y="58" class="sf" font-size="13" fill="{t['ink_secondary']}">{esc(line1)}</text>
        <text x="74" y="88" class="sf" font-size="11.5" font-weight="500" fill="{t['ink_tertiary']}">{badge}</text>
        <text x="{w - 22}" y="44" text-anchor="end" class="sf" font-size="16" fill="{t['ink_tertiary']}">&#8599;</text>
        '''
        return wrap_svg(w, h, body, defs)

    w, h = 1200, 96
    rx = 18
    p = f"proj-{proj['slug']}-{theme}-d"
    defs = specular_defs(p, t, w, h, rx)
    pill_w = max(84, len(badge.replace("&#9733;", "*")) * 7.8 + 28)

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="28" y1="1.1" x2="{w - 28}" y2="1.1" stroke="url(#{p}-spec)" stroke-width="0.8"/>

    <!-- SF-style squircle icon tile -->
    <rect x="26" y="22" width="52" height="52" rx="14" fill="{accent_soft}"/>
    <g transform="translate(40, 36)">{sf_icon(proj['icon'], accent_hex)}</g>

    <!-- Title + single-line description -->
    <text x="98" y="44" class="sf" font-size="20" font-weight="600" letter-spacing="-0.022em" fill="{t['ink']}">{esc(proj['title'])}</text>
    <text x="98" y="67" class="sf" font-size="15" font-weight="400" fill="{t['ink_secondary']}">{esc(proj['description'])}</text>

    <!-- Quiet platform/language pill + chevron -->
    <rect x="{w - 68 - pill_w:.1f}" y="33" width="{pill_w:.1f}" height="30" rx="15" fill="{t['pill_bg']}" stroke="{t['pill_border']}"/>
    <text x="{w - 68 - pill_w / 2:.1f}" y="52.5" text-anchor="middle" class="sf" font-size="12.5" font-weight="500" fill="{t['ink_secondary']}">{badge}</text>
    <text x="{w - 34}" y="54" text-anchor="end" class="sf" font-size="18" font-weight="400" fill="{t['ink_tertiary']}">&#8599;</text>
    '''
    return wrap_svg(w, h, body, defs)


def pic(name: str, alt: str) -> str:
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="./cards/dark/{name}-mobile.svg">\n'
        f'  <source media="(prefers-color-scheme: light) and (max-width: 600px)" srcset="./cards/light/{name}-mobile.svg">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="./cards/dark/{name}.svg">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="./cards/light/{name}.svg">\n'
        f'  <img src="./cards/dark/{name}.svg" width="100%" alt="{esc(alt)}">\n'
        "</picture>"
    )


def build_readme(profile: dict, stats: dict) -> str:
    user = profile["username"]
    lines = [
        pic("hero", f"{profile['name']} — {profile['headline']}"),
        "",
        pic("bento", f"{stats['public_repos']} repositories, {stats['total_contributions']} contributions, {stats['longest_streak']}d longest streak."),
        "",
        pic("activity", f"Activity dot matrix: {stats['total_contributions']} contributions across {stats['active_days']} active days."),
        "",
    ]

    for sec in profile["sections"]:
        lines.append(f"## {sec['title']}")
        lines.append(f"{sec['subtitle']}")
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
        "<br>",
        "",
        f'<p align="center"><sub><a href="https://github.com/{user}">GitHub</a> &nbsp;·&nbsp; <a href="https://github.com/{user}?tab=repositories">All {stats["public_repos"]} Repositories</a> &nbsp;·&nbsp; Updated {stats["updated_at"]}</sub></p>',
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

    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(profile["name"])} · Apple HIG Profile Preview</title>
  <style>
    :root {{ --bg: #000000; --fg: #f5f5f7; --muted: #86868b; --pill: rgba(255,255,255,0.08); --bd: rgba(255,255,255,0.10); }}
    :root[data-theme="light"] {{ --bg: #ffffff; --fg: #1d1d1f; --muted: #6e6e73; --pill: rgba(0,0,0,0.05); --bd: rgba(0,0,0,0.08); }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 32px 20px 72px; background: var(--bg); color: var(--fg);
      font-family: {FONT_STACK}; -webkit-font-smoothing: antialiased;
    }}
    .toolbar {{
      max-width: 900px; margin: 0 auto 24px; display: flex; justify-content: space-between; align-items: center;
      font-size: 12.5px; color: var(--muted);
    }}
    button {{
      appearance: none; border: 1px solid var(--bd); background: var(--pill); color: var(--fg);
      padding: 7px 14px; border-radius: 999px; cursor: pointer; font-size: 12px; font-weight: 500;
    }}
    .wrap {{ max-width: 900px; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; }}
    img {{ width: 100%; height: auto; display: block; }}
    .row {{ margin-top: 8px; }}
    h2 {{ margin: 28px 0 4px; font-size: 24px; font-weight: 600; letter-spacing: -0.025em; }}
    .sub {{ margin: 0 0 10px; font-size: 15px; color: var(--muted); }}
    footer {{ text-align: center; margin-top: 32px; font-size: 12.5px; color: var(--muted); }}
    footer a {{ color: var(--muted); text-decoration: none; }}
    footer a:hover {{ color: var(--fg); }}
  </style>
</head>
<body>
  <div class="toolbar">
    <span>{esc(profile["handle"])} · {stats["public_repos"]} repos · {stats["total_contributions"]} contributions</span>
    <div style="display:flex;gap:8px">
      <button onclick="toggleTheme()">Light / Dark</button>
      <button onclick="toggleWidth()">Mobile / Desktop</button>
    </div>
  </div>
  <div class="wrap" id="wrap">
    <img data-name="hero" src="./cards/dark/hero.svg" alt="Hero">
    <img data-name="bento" src="./cards/dark/bento.svg" alt="Bento">
    <img data-name="activity" src="./cards/dark/activity.svg" alt="Activity">
    {''.join(sections_html)}
    <footer><a href="https://github.com/{esc(profile['username'])}">GitHub</a> &nbsp;·&nbsp; <a href="https://github.com/{esc(profile['username'])}?tab=repositories">All {stats["public_repos"]} Repositories</a> &nbsp;·&nbsp; Updated {stats["updated_at"]}</footer>
  </div>
  <script>
    let theme = 'dark', mobile = false;
    function sync() {{
      document.documentElement.setAttribute('data-theme', theme);
      document.getElementById('wrap').style.maxWidth = mobile ? '420px' : '900px';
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


def clean_old_cards() -> None:
    if CARDS_DIR.exists():
        for f in CARDS_DIR.rglob("*.svg"):
            f.unlink()


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    stats = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    stars_map = stats.get("stars_by_repo", {})

    clean_old_cards()
    count = 0
    for theme in ("dark", "light"):
        out = CARDS_DIR / theme
        for mobile in (False, True):
            sfx = "-mobile" if mobile else ""
            write(out / f"hero{sfx}.svg", render_hero(profile, stats, theme, mobile))
            write(out / f"bento{sfx}.svg", render_bento(stats, theme, mobile))
            write(out / f"activity{sfx}.svg", render_activity(stats, theme, mobile))
            count += 3
            for proj in profile["projects"]:
                stars = int(stars_map.get(proj["slug"], 0))
                write(out / f"project-{proj['slug']}{sfx}.svg", render_project(proj, stars, theme, mobile))
                count += 1

    write(README_PATH, build_readme(profile, stats))
    write(PREVIEW_PATH, build_preview(profile, stats))
    print(f"Generated {count} Apple HIG SVG cards + README.md + preview.html")


if __name__ == "__main__":
    main()
