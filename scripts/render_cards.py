#!/usr/bin/env python3
"""Apple Pro Hardware / 2-Column Bento GitHub Profile SVG Generator.

- True 2-column Bento layout (zero full-width stretched project rows)
- Machined anodized-titanium slate surfaces (#1c212b -> #0d1016) with whisper steel-blue ambient light
- True 1px vertical linear-gradient specular rim stroke on EVERY card
- Dual-mode Dark & Light support (GitHub <picture> prefers-color-scheme + responsive)
- Valid XML, minimum 11px readable font sizes, clean word-wrapping, zero clipped text
"""

from __future__ import annotations

import datetime as dt
import html
import json
import textwrap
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
        "page": "#0a0c10",
        "card_top": "#1c212b",
        "card_bot": "#0f1219",
        "hero_top": "#1c212b",
        "hero_bot": "#0d1016",
        "rim_top": "rgba(255,255,255,0.20)",
        "rim_mid": "rgba(255,255,255,0.07)",
        "rim_bot": "rgba(255,255,255,0.03)",
        "divider": "rgba(255,255,255,0.08)",
        "ink": "#f5f5f7",
        "ink_soft": "#a1a1aa",
        "ink_muted": "#8e95a2",
        "title_a": "#ffffff",
        "title_b": "#d4d4d8",
        "title_c": "#a1a1aa",
        "ambient_blue": "#3b82f6",
        "ambient_blue_op": "0.14",
        "ambient_silver": "#cbd5e1",
        "ambient_silver_op": "0.08",
        "pill_bg": "rgba(255,255,255,0.065)",
        "pill_border": "rgba(255,255,255,0.11)",
        "dot_empty": "#1f2430",
        "dots": ["#1f2430", "#1e3a5f", "#2563eb", "#3b82f6", "#93c5fd"],
        "glow_color": "#3b82f6",
        "lang_palette": ["#3b82f6", "#94a3b8", "#38bdf8", "#a78bfa", "#fbbf24", "#34d399"],
        "accents": {
            "cyan": ("#38bdf8", "rgba(56,189,248,0.13)", "rgba(56,189,248,0.28)"),
            "blue": ("#60a5fa", "rgba(96,165,250,0.13)", "rgba(96,165,250,0.28)"),
            "indigo": ("#818cf8", "rgba(129,140,248,0.13)", "rgba(129,140,248,0.28)"),
            "violet": ("#c084fc", "rgba(192,132,252,0.13)", "rgba(192,132,252,0.28)"),
            "emerald": ("#34d399", "rgba(52,211,153,0.13)", "rgba(52,211,153,0.28)"),
            "amber": ("#fbbf24", "rgba(251,191,36,0.13)", "rgba(251,191,36,0.28)"),
        },
    },
    "light": {
        "page": "#f5f5f7",
        "card_top": "#ffffff",
        "card_bot": "#f8f9fb",
        "hero_top": "#ffffff",
        "hero_bot": "#f0f2f7",
        "rim_top": "rgba(0,0,0,0.08)",
        "rim_mid": "rgba(0,0,0,0.06)",
        "rim_bot": "rgba(0,0,0,0.09)",
        "divider": "rgba(0,0,0,0.07)",
        "ink": "#1d1d1f",
        "ink_soft": "#515154",
        "ink_muted": "#6e6e73",
        "title_a": "#1d1d1f",
        "title_b": "#3a3a3c",
        "title_c": "#636366",
        "ambient_blue": "#2563eb",
        "ambient_blue_op": "0.09",
        "ambient_silver": "#64748b",
        "ambient_silver_op": "0.06",
        "pill_bg": "rgba(0,0,0,0.045)",
        "pill_border": "rgba(0,0,0,0.08)",
        "dot_empty": "#e5e7eb",
        "dots": ["#e5e7eb", "#bfdbfe", "#60a5fa", "#2563eb", "#1d4ed8"],
        "glow_color": "#3b82f6",
        "lang_palette": ["#2563eb", "#64748b", "#0284c7", "#7c3aed", "#d97706", "#059669"],
        "accents": {
            "cyan": ("#0284c7", "rgba(2,132,199,0.09)", "rgba(2,132,199,0.22)"),
            "blue": ("#2563eb", "rgba(37,99,235,0.09)", "rgba(37,99,235,0.22)"),
            "indigo": ("#4f46e5", "rgba(79,70,229,0.09)", "rgba(79,70,229,0.22)"),
            "violet": ("#7c3aed", "rgba(124,58,237,0.09)", "rgba(124,58,237,0.22)"),
            "emerald": ("#059669", "rgba(5,150,105,0.09)", "rgba(5,150,105,0.22)"),
            "amber": ("#b45309", "rgba(180,83,9,0.09)", "rgba(180,83,9,0.22)"),
        },
    },
}


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def sf_icon(name: str, stroke: str) -> str:
    s = f'fill="none" stroke="{stroke}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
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


def svg_wrap(w: int, h: int, body: str, defs: str = "") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    {defs}
  </defs>
  <style>
    .sf {{ font-family: {FONT_STACK}; }}
    .num {{ font-variant-numeric: tabular-nums; }}
  </style>
  {body}
</svg>
'''


def card_defs(prefix: str, t: dict, w: int, h: int, rx: int, is_hero: bool = False) -> str:
    top_c = t["hero_top"] if is_hero else t["card_top"]
    bot_c = t["hero_bot"] if is_hero else t["card_bot"]
    return f'''
    <linearGradient id="{prefix}-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{top_c}"/>
      <stop offset="100%" stop-color="{bot_c}"/>
    </linearGradient>
    <linearGradient id="{prefix}-rim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['rim_top']}"/>
      <stop offset="35%" stop-color="{t['rim_mid']}"/>
      <stop offset="100%" stop-color="{t['rim_bot']}"/>
    </linearGradient>
    <clipPath id="{prefix}-clip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}"/>
    </clipPath>
    '''


def render_hero(profile: dict, stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    p = f"hero-{theme}-{'m' if mobile else 'd'}"
    w, h, rx = (440, 276, 24) if mobile else (1200, 260, 26)

    defs = card_defs(p, t, w, h, rx, is_hero=True) + f'''
    <linearGradient id="{p}-title" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['title_a']}"/>
      <stop offset="60%" stop-color="{t['title_b']}"/>
      <stop offset="100%" stop-color="{t['title_c']}"/>
    </linearGradient>
    <radialGradient id="{p}-orb1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['ambient_blue']}" stop-opacity="{t['ambient_blue_op']}"/>
      <stop offset="100%" stop-color="{t['ambient_blue']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{p}-orb2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['ambient_silver']}" stop-opacity="{t['ambient_silver_op']}"/>
      <stop offset="100%" stop-color="{t['ambient_silver']}" stop-opacity="0"/>
    </radialGradient>
    '''

    if mobile:
        body = f'''
        <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p}-bg)"/>
        <g clip-path="url(#{p}-clip)">
          <ellipse cx="360" cy="40" rx="220" ry="180" fill="url(#{p}-orb1)"/>
          <ellipse cx="90" cy="240" rx="180" ry="140" fill="url(#{p}-orb2)"/>

          <rect x="28" y="34" width="182" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['pill_border']}"/>
          <text x="119" y="52.5" text-anchor="middle" class="sf" font-size="12" font-weight="500" fill="{t['ink_soft']}">{esc(profile['username'])}</text>

          <text x="28" y="132" class="sf" font-size="50" font-weight="700" letter-spacing="-0.04em" fill="url(#{p}-title)">Shivam</text>
          <text x="28" y="182" class="sf" font-size="50" font-weight="700" letter-spacing="-0.04em" fill="url(#{p}-title)">Kumar.</text>

          <text x="28" y="218" class="sf" font-size="14.5" fill="{t['ink_soft']}">Life is fun while making something</text>
          <text x="28" y="239" class="sf" font-size="14.5" fill="{t['ink_soft']}">that doesn’t feel real until made.</text>
        </g>
        <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
        '''
        return svg_wrap(w, h, body, defs)

    body = f'''
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p}-bg)"/>
    <g clip-path="url(#{p}-clip)">
      <!-- Restrained titanium & steel-blue ambient light sweep -->
      <ellipse cx="960" cy="80" rx="440" ry="260" fill="url(#{p}-orb1)"/>
      <ellipse cx="1090" cy="240" rx="340" ry="200" fill="url(#{p}-orb2)"/>
      <ellipse cx="220" cy="-20" rx="360" ry="180" fill="url(#{p}-orb2)"/>

      <!-- Quiet pill eyebrow -->
      <rect x="52" y="42" width="194" height="30" rx="15" fill="{t['pill_bg']}" stroke="{t['pill_border']}"/>
      <text x="149" y="61.5" text-anchor="middle" class="sf" font-size="12.5" font-weight="500" letter-spacing="0.01em" fill="{t['ink_soft']}">{esc(profile['username'])}</text>

      <!-- Titanium gradient display wordmark -->
      <text x="52" y="160" class="sf" font-size="78" font-weight="700" letter-spacing="-0.04em" fill="url(#{p}-title)">Shivam Kumar.</text>

      <!-- Clean calm tagline -->
      <text x="54" y="206" class="sf" font-size="21" font-weight="400" letter-spacing="-0.01em" fill="{t['ink_soft']}">Life is fun while making something that doesn’t feel real until made.</text>
    </g>
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
    '''
    return svg_wrap(w, h, body, defs)


def render_overview(stats: dict, theme: str, mobile: bool) -> str:
    """2-column Bento Overview: Left (3-stat strip) + Right (macOS Language pill bar)."""
    t = THEMES[theme]
    langs = stats.get("languages", [])
    total_lang = sum(x["count"] for x in langs) or 1
    pal = t["lang_palette"]

    if mobile:
        w, h, rx = 440, 266, 22
        p = f"ov-{theme}-m"
        defs = card_defs(p, t, w, h, rx)
        bar_w = w - 48
        bx = 24
        segs, legend = [], []
        n = min(5, len(langs))
        for i, item in enumerate(langs[:n]):
            col = pal[i % len(pal)]
            sw = max(10, (bar_w - (n - 1) * 4) * item["count"] / total_lang)
            if i == n - 1:
                sw = max(6, (24 + bar_w) - bx)
            segs.append(f'<rect x="{bx:.1f}" y="176" width="{sw:.1f}" height="10" rx="5" fill="{col}"/>')
            bx += sw + 4
            lx = 24 + (i % 3) * 134
            ly = 212 + (i // 3) * 24
            pct = round(item["count"] * 100 / total_lang)
            legend.append(
                f'<circle cx="{lx + 4.5}" cy="{ly - 4}" r="4.5" fill="{col}"/>'
                f'<text x="{lx + 15}" y="{ly}" class="sf" font-size="12" font-weight="500" fill="{t["ink"]}">{esc(item["name"])} <tspan font-weight="400" fill="{t["ink_soft"]}">{pct}%</tspan></text>'
            )

        body = f'''
        <rect x="0.75" y="0.75" width="{w - 1.5}" height="118" rx="{rx}" fill="url(#{p}-bg)"/>
        <rect x="0.75" y="0.75" width="{w - 1.5}" height="118" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
        <text x="74" y="64" text-anchor="middle" class="sf num" font-size="38" font-weight="700" letter-spacing="-0.03em" fill="{t['ink']}">{stats['public_repos']}</text>
        <text x="74" y="92" text-anchor="middle" class="sf" font-size="12.5" fill="{t['ink_soft']}">Repos</text>
        <line x1="147" y1="26" x2="147" y2="94" stroke="{t['divider']}"/>
        <text x="220" y="64" text-anchor="middle" class="sf num" font-size="38" font-weight="700" letter-spacing="-0.03em" fill="{t['ink']}">{stats['total_contributions']}</text>
        <text x="220" y="92" text-anchor="middle" class="sf" font-size="12.5" fill="{t['ink_soft']}">Commits</text>
        <line x1="293" y1="26" x2="293" y2="94" stroke="{t['divider']}"/>
        <text x="366" y="64" text-anchor="middle" class="sf num" font-size="38" font-weight="700" letter-spacing="-0.03em" fill="{t['ink']}">{stats['longest_streak']}d</text>
        <text x="366" y="92" text-anchor="middle" class="sf" font-size="12.5" fill="{t['ink_soft']}">Streak</text>

        <rect x="0.75" y="132" width="{w - 1.5}" height="133" rx="{rx}" fill="url(#{p}-bg)"/>
        <rect x="0.75" y="132" width="{w - 1.5}" height="133" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
        <text x="24" y="162" class="sf" font-size="13" font-weight="600" fill="{t['ink']}">Languages</text>
        {''.join(segs)}
        {''.join(legend)}
        '''
        return svg_wrap(w, h, body, defs)

    # Desktop: True 2-column Bento split (590px + 20px gap + 590px = 1200px)
    w, h, rx = 1200, 148, 22
    cw = 590
    p1 = f"ovL-{theme}"
    p2 = f"ovR-{theme}"
    defs = card_defs(p1, t, cw, h, rx) + card_defs(p2, t, cw, h, rx)

    # Right card: macOS Storage-style pill bar + tight inline legend
    rx0 = cw + 20
    bar_x = rx0 + 34
    bar_w = cw - 68
    bx = bar_x
    n = min(5, len(langs))
    segs, legend = [], []
    for i, item in enumerate(langs[:n]):
        col = pal[i % len(pal)]
        sw = max(14, (bar_w - (n - 1) * 5) * item["count"] / total_lang)
        if i == n - 1:
            sw = max(10, (bar_x + bar_w) - bx)
        segs.append(f'<rect x="{bx:.1f}" y="66" width="{sw:.1f}" height="12" rx="6" fill="{col}"/>')
        bx += sw + 5

    for i, item in enumerate(langs[:n]):
        col = pal[i % len(pal)]
        pct = round(item["count"] * 100 / total_lang)
        col_i = i % 3
        row_i = i // 3
        lx = bar_x + col_i * 174
        ly = 104 + row_i * 22
        legend.append(
            f'<circle cx="{lx + 4.5}" cy="{ly - 4}" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 15}" y="{ly}" class="sf" font-size="12.5" font-weight="500" fill="{t["ink"]}">{esc(item["name"])} <tspan font-weight="400" fill="{t["ink_soft"]}">{pct}%</tspan></text>'
        )

    body = f'''
    <!-- Left Bento Card: 3-stat strip -->
    <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p1}-bg)"/>
    <g>
      <text x="98" y="78" text-anchor="middle" class="sf num" font-size="50" font-weight="700" letter-spacing="-0.035em" fill="{t['ink']}">{stats['public_repos']}</text>
      <text x="98" y="108" text-anchor="middle" class="sf" font-size="13.5" font-weight="500" fill="{t['ink_soft']}">Repos</text>

      <line x1="197" y1="34" x2="197" y2="114" stroke="{t['divider']}"/>

      <text x="295" y="78" text-anchor="middle" class="sf num" font-size="50" font-weight="700" letter-spacing="-0.035em" fill="{t['ink']}">{stats['total_contributions']}</text>
      <text x="295" y="108" text-anchor="middle" class="sf" font-size="13.5" font-weight="500" fill="{t['ink_soft']}">Contributions</text>

      <line x1="393" y1="34" x2="393" y2="114" stroke="{t['divider']}"/>

      <text x="492" y="78" text-anchor="middle" class="sf num" font-size="50" font-weight="700" letter-spacing="-0.035em" fill="{t['ink']}">{stats['longest_streak']}d</text>
      <text x="492" y="108" text-anchor="middle" class="sf" font-size="13.5" font-weight="500" fill="{t['ink_soft']}">Streak</text>
    </g>
    <rect x="0.75" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p1}-rim)" stroke-width="1"/>

    <!-- Right Bento Card: macOS Storage/Language bar -->
    <rect x="{rx0 + 0.75}" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p2}-bg)"/>
    <text x="{bar_x}" y="44" class="sf" font-size="14" font-weight="600" letter-spacing="-0.01em" fill="{t['ink']}">Languages</text>
    <text x="{rx0 + cw - 34}" y="44" text-anchor="end" class="sf" font-size="12.5" fill="{t['ink_muted']}">{stats['original_repos']} original · {stats['fork_repos']} forks · &#9733; {stats['total_stars']}</text>
    {''.join(segs)}
    {''.join(legend)}
    <rect x="{rx0 + 0.75}" y="0.75" width="{cw - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p2}-rim)" stroke-width="1"/>
    '''
    return svg_wrap(w, h, body, defs)


def render_project_card(proj: dict, stars: int, theme: str) -> str:
    """Crisp, taller 2-column Apple Bento card (590x216 viewBox)."""
    t = THEMES[theme]
    w, h, rx = 590, 216, 22
    p = f"pc-{proj['slug']}-{theme}"
    accent_hex, accent_bg, accent_bd = t["accents"].get(proj["accent"], t["accents"]["blue"])

    lang = proj["stack"].split("·")[0].strip()
    if stars > 0:
        lang = f"&#9733; {stars} · {lang}"
    pill_w = max(84, len(lang.replace("&#9733;", "*")) * 8.2 + 28)

    wrapped = textwrap.wrap(proj["description"], width=48)[:2]
    desc_svg = []
    for i, line in enumerate(wrapped):
        desc_svg.append(
            f'<text x="32" y="{134 + i * 21}" class="sf" font-size="14.5" font-weight="400" fill="{t["ink_soft"]}">{esc(line)}</text>'
        )

    defs = card_defs(p, t, w, h, rx) + f'''
    <radialGradient id="{p}-glow" cx="15%" cy="15%" r="55%">
      <stop offset="0%" stop-color="{accent_hex}" stop-opacity="{'0.11' if theme == 'dark' else '0.07'}"/>
      <stop offset="100%" stop-color="{accent_hex}" stop-opacity="0"/>
    </radialGradient>
    '''

    body = f'''
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p}-bg)"/>
    <g clip-path="url(#{p}-clip)">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{p}-glow)"/>

      <!-- Top row: accent squircle icon + quiet language pill -->
      <rect x="32" y="28" width="46" height="46" rx="13" fill="{accent_bg}" stroke="{accent_bd}"/>
      <g transform="translate(43, 39)">{sf_icon(proj['icon'], accent_hex)}</g>

      <rect x="{w - 32 - pill_w:.1f}" y="35" width="{pill_w:.1f}" height="30" rx="15" fill="{t['pill_bg']}" stroke="{t['pill_border']}"/>
      <text x="{w - 32 - pill_w / 2:.1f}" y="54.5" text-anchor="middle" class="sf" font-size="12.5" font-weight="500" fill="{t['ink_soft']}">{lang}</text>

      <!-- Middle: bold project title + wrapped description -->
      <text x="32" y="108" class="sf" font-size="21" font-weight="600" letter-spacing="-0.025em" fill="{t['ink']}">{esc(proj['title'])}</text>
      {''.join(desc_svg)}

      <!-- Bottom: quiet repository hint -->
      <text x="32" y="190" class="sf" font-size="13" font-weight="500" fill="{t['ink_muted']}">View repository &#8599;</text>
    </g>
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
    '''
    return svg_wrap(w, h, body, defs)


def render_activity(stats: dict, theme: str, mobile: bool) -> str:
    t = THEMES[theme]
    days = stats.get("contributions", [])
    pal = t["dots"]

    if days:
        first_d = dt.date.fromisoformat(days[0]["date"])
        pad = (first_d.weekday() + 1) % 7
        padded = [None] * pad + days
    else:
        padded = []
    weeks = [padded[i : i + 7] for i in range(0, len(padded), 7)]

    if mobile:
        recent = weeks[-20:] if len(weeks) > 20 else weeks
        w, h, rx = 440, 198, 22
        p = f"act-{theme}-m"
        defs = card_defs(p, t, w, h, rx)
        step = 19.2
        r = 6.0
        ox = (w - (len(recent) - 1) * step) / 2
        oy = 66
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
                            f'<text x="{ox + wi * step:.1f}" y="{oy - 13}" text-anchor="middle" class="sf" font-size="11" fill="{t["ink_muted"]}">{m}</text>'
                        )
                        last_m = m
                lvl = max(0, min(4, int(day.get("level", 0))))
                circles.append(
                    f'<circle cx="{ox + wi * step:.1f}" cy="{oy + di * step:.1f}" r="{r}" fill="{pal[lvl]}">'
                    f'<title>{day["date"]}: {day["count"]} contribution(s)</title></circle>'
                )
        body = f'''
        <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p}-bg)"/>
        <text x="24" y="34" class="sf" font-size="14" font-weight="600" fill="{t['ink']}">Activity</text>
        <text x="{w - 24}" y="34" text-anchor="end" class="sf" font-size="12" fill="{t['ink_soft']}">{stats['active_days']} active days</text>
        {''.join(labels)}
        {''.join(circles)}
        <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
        '''
        return svg_wrap(w, h, body, defs)

    w, h, rx = 1200, 214, 22
    p = f"act-{theme}-d"
    defs = card_defs(p, t, w, h, rx) + f'''
    <filter id="{p}-halo" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    '''
    step = 21.1
    r = 6.2
    ox = (w - (len(weeks) - 1) * step) / 2
    oy = 74

    base_dots, glow_dots, labels = [], [], []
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
                        f'<text x="{ox + wi * step:.1f}" y="{oy - 14}" text-anchor="middle" class="sf" font-size="11.5" fill="{t["ink_muted"]}">{m}</text>'
                    )
                    last_m = m
            lvl = max(0, min(4, int(day.get("level", 0))))
            cx, cy = ox + wi * step, oy + di * step
            node = (
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{pal[lvl]}">'
                f'<title>{day["date"]}: {day["count"]} contribution(s)</title></circle>'
            )
            if lvl >= 2:
                glow_dots.append(node)
            else:
                base_dots.append(node)

    leg_x = w - 168
    leg = [f'<text x="{leg_x - 32}" y="38" class="sf" font-size="11.5" fill="{t["ink_muted"]}">Less</text>']
    for i, col in enumerate(pal):
        leg.append(f'<circle cx="{leg_x + i * 16 + 4}" cy="34" r="4.6" fill="{col}"/>')
    leg.append(f'<text x="{leg_x + 5 * 16 + 8}" y="38" class="sf" font-size="11.5" fill="{t["ink_muted"]}">More</text>')

    body = f'''
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#{p}-bg)"/>
    <text x="38" y="38" class="sf" font-size="15.5" font-weight="600" letter-spacing="-0.015em" fill="{t['ink']}">Activity</text>
    <text x="108" y="38" class="sf" font-size="13.5" fill="{t['ink_soft']}">{stats['total_contributions']} contributions across {stats['active_days']} active days</text>
    {''.join(leg)}
    {''.join(labels)}
    {''.join(base_dots)}
    <g filter="url(#{p}-halo)">
      {''.join(glow_dots)}
    </g>
    <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="none" stroke="url(#{p}-rim)" stroke-width="1"/>
    '''
    return svg_wrap(w, h, body, defs)


def pic_full(name: str, alt: str) -> str:
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="./cards/dark/{name}-mobile.svg">\n'
        f'  <source media="(prefers-color-scheme: light) and (max-width: 600px)" srcset="./cards/light/{name}-mobile.svg">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="./cards/dark/{name}.svg">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="./cards/light/{name}.svg">\n'
        f'  <img src="./cards/dark/{name}.svg" width="100%" alt="{esc(alt)}">\n'
        "</picture>"
    )


def pic_bento(name: str, alt: str) -> str:
    return (
        "<picture>"
        f'<source media="(prefers-color-scheme: dark)" srcset="./cards/dark/{name}.svg">'
        f'<source media="(prefers-color-scheme: light)" srcset="./cards/light/{name}.svg">'
        f'<img src="./cards/dark/{name}.svg" width="49%" alt="{esc(alt)}">'
        "</picture>"
    )


def build_readme(profile: dict, stats: dict) -> str:
    user = profile["username"]
    lines = [
        pic_full("hero", f"{profile['name']} — {profile['headline']}"),
        "",
        pic_full("overview", f"{stats['public_repos']} Repos, {stats['total_contributions']} Contributions, {stats['longest_streak']}d Streak, and Languages breakdown."),
        "",
    ]

    for sec in profile["sections"]:
        lines.append(f"### {sec['title']}")
        lines.append(f"<sub>{sec['subtitle']}</sub>")
        lines.append("")
        projs = [p for p in profile["projects"] if p["section"] == sec["id"]]
        for i in range(0, len(projs), 2):
            pair = projs[i : i + 2]
            row_parts = [
                f'<a href="https://github.com/{user}/{pr["slug"]}">{pic_bento(f"project-{pr["slug"]}", f"{pr["title"]} — {pr["description"]}")}</a>'
                for pr in pair
            ]
            lines.append('<p align="center">' + "&nbsp;&nbsp;".join(row_parts) + "</p>")
        lines.append("")

    lines.extend([
        pic_full("activity", f"Activity dot matrix: {stats['total_contributions']} contributions across {stats['active_days']} active days."),
        "",
        f'<p align="center"><sub><a href="https://github.com/{user}">GitHub</a> &nbsp;·&nbsp; <a href="https://github.com/{user}?tab=repositories">All {stats["public_repos"]} Repositories</a> &nbsp;·&nbsp; Updated {stats["updated_at"]}</sub></p>',
        "",
    ])
    return "\n".join(lines)


def build_preview(profile: dict, stats: dict) -> str:
    sections_html = []
    for sec in profile["sections"]:
        projs = [p for p in profile["projects"] if p["section"] == sec["id"]]
        cards = "".join(
            f'<a href="https://github.com/{esc(profile["username"])}/{p["slug"]}"><img data-name="project-{p["slug"]}" src="./cards/dark/project-{p["slug"]}.svg" alt="{esc(p["title"])}"></a>'
            for p in projs
        )
        sections_html.append(
            f'<h3>{esc(sec["title"])}</h3><p class="sub">{esc(sec["subtitle"])}</p>'
            f'<div class="bento-grid">{cards}</div>'
        )

    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(profile["name"])} · Apple 2-Column Bento Preview</title>
  <style>
    :root {{ --bg: #0a0c10; --fg: #f5f5f7; --muted: #a1a1aa; --pill: rgba(255,255,255,0.08); --bd: rgba(255,255,255,0.12); }}
    :root[data-theme="light"] {{ --bg: #f5f5f7; --fg: #1d1d1f; --muted: #6e6e73; --pill: rgba(0,0,0,0.05); --bd: rgba(0,0,0,0.09); }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 30px 20px 64px; background: var(--bg); color: var(--fg);
      font-family: {FONT_STACK}; -webkit-font-smoothing: antialiased;
    }}
    .toolbar {{
      max-width: 910px; margin: 0 auto 20px; display: flex; justify-content: space-between; align-items: center;
      font-size: 12.5px; color: var(--muted);
    }}
    button {{
      appearance: none; border: 1px solid var(--bd); background: var(--pill); color: var(--fg);
      padding: 7px 14px; border-radius: 999px; cursor: pointer; font-size: 12px; font-weight: 500;
    }}
    .wrap {{ max-width: 910px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }}
    .bento-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
    img {{ width: 100%; height: auto; display: block; }}
    h3 {{ margin: 22px 0 2px; font-size: 20px; font-weight: 600; letter-spacing: -0.02em; }}
    .sub {{ margin: 0 0 8px; font-size: 13.5px; color: var(--muted); }}
    footer {{ text-align: center; margin-top: 22px; font-size: 12.5px; color: var(--muted); }}
    footer a {{ color: var(--muted); text-decoration: none; }}
    @media (max-width: 600px) {{ .bento-grid {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <div class="toolbar">
    <span>{esc(profile["handle"])} · 2-Column Apple Bento Preview</span>
    <div style="display:flex;gap:8px">
      <button onclick="toggleTheme()">Light / Dark</button>
      <button onclick="toggleWidth()">Mobile / Desktop</button>
    </div>
  </div>
  <div class="wrap" id="wrap">
    <img data-name="hero" data-resp="1" src="./cards/dark/hero.svg" alt="Hero">
    <img data-name="overview" data-resp="1" src="./cards/dark/overview.svg" alt="Overview">
    {''.join(sections_html)}
    <img data-name="activity" data-resp="1" src="./cards/dark/activity.svg" alt="Activity">
    <footer><a href="https://github.com/{esc(profile['username'])}">GitHub</a> &nbsp;·&nbsp; <a href="https://github.com/{esc(profile['username'])}?tab=repositories">All {stats["public_repos"]} Repositories</a> &nbsp;·&nbsp; Updated {stats["updated_at"]}</footer>
  </div>
  <script>
    let theme = 'dark', mobile = false;
    function sync() {{
      document.documentElement.setAttribute('data-theme', theme);
      document.getElementById('wrap').style.maxWidth = mobile ? '420px' : '910px';
      document.querySelectorAll('img[data-name]').forEach(img => {{
        const sfx = (mobile && img.dataset.resp) ? '-mobile' : '';
        img.src = `./cards/${{theme}}/${{img.dataset.name}}${{sfx}}.svg`;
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
            write(out / f"overview{sfx}.svg", render_overview(stats, theme, mobile))
            write(out / f"activity{sfx}.svg", render_activity(stats, theme, mobile))
            count += 3
        for proj in profile["projects"]:
            stars = int(stars_map.get(proj["slug"], 0))
            write(out / f"project-{proj['slug']}.svg", render_project_card(proj, stars, theme))
            count += 1

    write(README_PATH, build_readme(profile, stats))
    write(PREVIEW_PATH, build_preview(profile, stats))
    print(f"Generated {count} Apple 2-column Bento SVG cards + README.md + preview.html")


if __name__ == "__main__":
    main()
