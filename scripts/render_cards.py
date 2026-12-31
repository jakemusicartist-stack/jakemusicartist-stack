#!/usr/bin/env python3
"""Render dual-theme (dark & light), responsive (desktop & mobile) SVG profile cards,
README.md, and a local preview.html from profile.json + data/stats.json.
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

FONT_SANS = (
    "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', "
    "Inter, Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, monospace"
)

THEMES: dict[str, dict[str, object]] = {
    "dark": {
        "bg": "#0b0c10",
        "surface": "#11131a",
        "surface_alt": "#161923",
        "glass": "rgba(255,255,255,0.055)",
        "glass_strong": "rgba(255,255,255,0.095)",
        "border": "rgba(255,255,255,0.11)",
        "border_soft": "rgba(255,255,255,0.065)",
        "specular": "rgba(255,255,255,0.28)",
        "ink": "#f4f6fb",
        "ink_soft": "#b6bdd0",
        "ink_muted": "#7e879d",
        "dot_empty": "#191d28",
        "levels": ["#191d28", "#0e4f63", "#0b7b94", "#17b8d4", "#7df2ff"],
        "accents": {
            "cyan": ("#22d3ee", "rgba(34,211,238,0.14)", "rgba(34,211,238,0.35)"),
            "blue": ("#60a5fa", "rgba(96,165,250,0.14)", "rgba(96,165,250,0.35)"),
            "indigo": ("#818cf8", "rgba(129,140,248,0.14)", "rgba(129,140,248,0.35)"),
            "violet": ("#c084fc", "rgba(192,132,252,0.14)", "rgba(192,132,252,0.35)"),
            "emerald": ("#34d399", "rgba(52,211,153,0.14)", "rgba(52,211,153,0.35)"),
            "amber": ("#fbbf24", "rgba(251,191,36,0.14)", "rgba(251,191,36,0.35)"),
        },
        "orb_a": "#0ea5e9",
        "orb_b": "#8b5cf6",
        "orb_c": "#14b8a6",
        "orb_opacity": "0.26",
        "title_grad_a": "#ffffff",
        "title_grad_b": "#a5f3fc",
        "title_grad_c": "#c4b5fd",
        "page_bg": "#06070a",
        "lang_palette": ["#22d3ee", "#818cf8", "#c084fc", "#34d399", "#fbbf24", "#60a5fa"],
    },
    "light": {
        "bg": "#f7f9fc",
        "surface": "#ffffff",
        "surface_alt": "#f1f4fa",
        "glass": "rgba(255,255,255,0.72)",
        "glass_strong": "rgba(255,255,255,0.92)",
        "border": "rgba(15,23,42,0.10)",
        "border_soft": "rgba(15,23,42,0.06)",
        "specular": "rgba(255,255,255,0.95)",
        "ink": "#0f172a",
        "ink_soft": "#334155",
        "ink_muted": "#64748b",
        "dot_empty": "#e7edf5",
        "levels": ["#e7edf5", "#b7e9f2", "#62d0e4", "#0ea5c6", "#026b87"],
        "accents": {
            "cyan": ("#0284c7", "rgba(2,132,199,0.09)", "rgba(2,132,199,0.28)"),
            "blue": ("#2563eb", "rgba(37,99,235,0.09)", "rgba(37,99,235,0.28)"),
            "indigo": ("#4f46e5", "rgba(79,70,229,0.09)", "rgba(79,70,229,0.28)"),
            "violet": ("#7c3aed", "rgba(124,58,237,0.09)", "rgba(124,58,237,0.28)"),
            "emerald": ("#059669", "rgba(5,150,105,0.09)", "rgba(5,150,105,0.28)"),
            "amber": ("#d97706", "rgba(217,119,6,0.10)", "rgba(217,119,6,0.28)"),
        },
        "orb_a": "#38bdf8",
        "orb_b": "#a78bfa",
        "orb_c": "#2dd4bf",
        "orb_opacity": "0.18",
        "title_grad_a": "#0f172a",
        "title_grad_b": "#0284c7",
        "title_grad_c": "#6d28d9",
        "page_bg": "#eef2f7",
        "lang_palette": ["#0284c7", "#4f46e5", "#7c3aed", "#059669", "#d97706", "#2563eb"],
    },
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def icon_paths(name: str, stroke: str) -> str:
    common = f'fill="none" stroke="{stroke}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
    icons = {
        "cursor": f'<path {common} d="M5 4l13 7-5.5 2-2.5 5.5L5 4z"/><path {common} d="M12.5 13l4.5 4.5"/>',
        "window": f'<rect {common} x="3" y="4.5" width="18" height="15" rx="3"/><path {common} d="M3 9.5h18"/><circle cx="6.5" cy="7" r="0.8" fill="{stroke}"/><circle cx="9.2" cy="7" r="0.8" fill="{stroke}"/>',
        "layers": f'<path {common} d="M12 3.5l8.5 4.5L12 12.5 3.5 8 12 3.5z"/><path {common} d="M3.5 12.2L12 16.7l8.5-4.5"/><path {common} d="M3.5 16.2L12 20.7l8.5-4.5"/>',
        "sparkles": f'<path {common} d="M12 3.5l1.8 4.9L18.7 10l-4.9 1.8L12 16.7l-1.8-4.9L5.3 10l4.9-1.6L12 3.5z"/><path {common} d="M18.5 16.5l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8.8-2z"/>',
        "globe": f'<circle {common} cx="12" cy="12" r="8.5"/><path {common} d="M3.8 12h16.4"/><path {common} d="M12 3.5c2.6 2.3 3.9 5.3 3.9 8.5s-1.3 6.2-3.9 8.5c-2.6-2.3-3.9-5.3-3.9-8.5s1.3-6.2 3.9-8.5z"/>',
        "play": f'<rect {common} x="3" y="5.5" width="18" height="13" rx="3.5"/><path fill="{stroke}" d="M10.2 9.2l5.2 2.8-5.2 2.8V9.2z"/>',
        "download": f'<path {common} d="M12 4.5v10.5"/><path {common} d="M7.5 10.8L12 15.3l4.5-4.5"/><path {common} d="M4.5 18.5h15"/>',
        "wave": f'<path {common} d="M4 12h2l2-5 3 10 2.5-7 2 4 1.5-2h3"/>',
        "compass": f'<circle {common} cx="12" cy="12" r="8.5"/><path {common} d="M15.6 8.4l-2.1 5.1-5.1 2.1 2.1-5.1 5.1-2.1z"/>',
        "music": f'<path {common} d="M9 17.5V7l10-2v10.5"/><circle {common} cx="7" cy="17.5" r="2.2"/><circle {common} cx="17" cy="15.5" r="2.2"/>',
        "phone": f'<rect {common} x="7" y="3.5" width="10" height="17" rx="2.6"/><path {common} d="M11 17.5h2"/>',
        "shield": f'<path {common} d="M12 3.5l7.5 3v5.4c0 4.6-3.1 7.6-7.5 8.9-4.4-1.3-7.5-4.3-7.5-8.9V6.5L12 3.5z"/><path {common} d="M9 12l2 2 4-4"/>',
        "arrow": f'<path {common} d="M5 12h13"/><path {common} d="M13 7l5 5-5 5"/>',
    }
    return icons.get(name, icons["sparkles"])


def svg_wrap(w: int, h: int, body: str, extra_defs: str = "", extra_css: str = "") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    {extra_defs}
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    @keyframes floatSlow {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-6px); }}
    }}
    @keyframes floatMid {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(5px); }}
    }}
    @keyframes orbDrift {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50% {{ transform: translate(14px, -10px); }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    @keyframes eqA {{ 0%, 100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(1); }} }}
    @keyframes eqB {{ 0%, 100% {{ transform: scaleY(0.95); }} 50% {{ transform: scaleY(0.3); }} }}
    @keyframes eqC {{ 0%, 100% {{ transform: scaleY(0.5); }} 50% {{ transform: scaleY(0.95); }} }}
    .float-slow {{ animation: floatSlow 6s ease-in-out infinite; }}
    .float-mid {{ animation: floatMid 7s ease-in-out infinite; }}
    .orb-drift {{ animation: orbDrift 11s ease-in-out infinite; }}
    .pulse-dot {{ animation: pulseDot 2.4s ease-in-out infinite; }}
    .eq-a {{ transform-box: fill-box; transform-origin: center bottom; animation: eqA 1.1s ease-in-out infinite; }}
    .eq-b {{ transform-box: fill-box; transform-origin: center bottom; animation: eqB 0.9s ease-in-out infinite; }}
    .eq-c {{ transform-box: fill-box; transform-origin: center bottom; animation: eqC 1.3s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .float-slow, .float-mid, .orb-drift, .pulse-dot, .eq-a, .eq-b, .eq-c {{ animation: none; }}
    }}
    {extra_css}
  </style>
  {body}
</svg>
'''


def base_card_defs(prefix: str, t: dict, w: int, h: int) -> str:
    return f'''
    <linearGradient id="{prefix}-spec" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['specular']}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{t['specular']}" stop-opacity="0.85"/>
      <stop offset="72%" stop-color="{t['specular']}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{t['specular']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="{prefix}-clip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22"/>
    </clipPath>
    '''


def render_hero(profile: dict, stats: dict, theme_name: str, mobile: bool) -> str:
    t = THEMES[theme_name]
    p = f"hero-{theme_name}-{'m' if mobile else 'd'}"
    w, h = (440, 460) if mobile else (1200, 380)

    defs = base_card_defs(p, t, w, h) + f'''
    <radialGradient id="{p}-orbA" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['orb_a']}" stop-opacity="{t['orb_opacity']}"/>
      <stop offset="100%" stop-color="{t['orb_a']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{p}-orbB" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['orb_b']}" stop-opacity="{t['orb_opacity']}"/>
      <stop offset="100%" stop-color="{t['orb_b']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{p}-orbC" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['orb_c']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['orb_c']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{p}-title" x1="0" y1="0" x2="1" y2="0.2">
      <stop offset="0%" stop-color="{t['title_grad_a']}"/>
      <stop offset="55%" stop-color="{t['title_grad_b']}"/>
      <stop offset="100%" stop-color="{t['title_grad_c']}"/>
    </linearGradient>
    <linearGradient id="{p}-glassCard" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="{'0.13' if theme_name == 'dark' else '0.92'}"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="{'0.03' if theme_name == 'dark' else '0.55'}"/>
    </linearGradient>
    <linearGradient id="{p}-chipBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#22d3ee"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#c084fc"/>
    </linearGradient>
    '''

    # Stack pills
    stack_items = profile["stack"]
    pills_svg = []
    if mobile:
        px, py = 24, 240
        for item in stack_items:
            pw = max(62, len(item) * 8 + 26)
            if px + pw > w - 24:
                px = 24
                py += 34
            pills_svg.append(
                f'<rect x="{px}" y="{py}" width="{pw}" height="26" rx="13" fill="{t["glass_strong"]}" stroke="{t["border"]}"/>'
                f'<text x="{px + pw/2:.1f}" y="{py + 17}" text-anchor="middle" class="mono" font-size="11.5" font-weight="500" fill="{t["ink_soft"]}">{esc(item)}</text>'
            )
            px += pw + 8
    else:
        px, py = 54, 286
        for item in stack_items:
            pw = max(68, len(item) * 8.4 + 28)
            pills_svg.append(
                f'<rect x="{px}" y="{py}" width="{pw}" height="29" rx="14.5" fill="{t["glass_strong"]}" stroke="{t["border"]}"/>'
                f'<text x="{px + pw/2:.1f}" y="{py + 18.5}" text-anchor="middle" class="mono" font-size="12" font-weight="500" fill="{t["ink_soft"]}">{esc(item)}</text>'
            )
            px += pw + 9

    if mobile:
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t['bg']}" stroke="{t['border']}"/>
        <g clip-path="url(#{p}-clip)">
          <circle class="orb-drift" cx="350" cy="60" r="190" fill="url(#{p}-orbA)"/>
          <circle cx="90" cy="390" r="200" fill="url(#{p}-orbB)"/>
          <!-- Subtle grid -->
          <g opacity="{'0.06' if theme_name == 'dark' else '0.05'}">
            {''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{t["ink"]}" stroke-width="1"/>' for x in range(44, w, 44))}
            {''.join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{t["ink"]}" stroke-width="1"/>' for y in range(44, h, 44))}
          </g>
          <!-- Status pill -->
          <rect x="24" y="28" width="222" height="28" rx="14" fill="{t['glass_strong']}" stroke="{t['border']}"/>
          <circle class="pulse-dot" cx="40" cy="42" r="4" fill="#34d399"/>
          <text x="52" y="46" class="mono" font-size="11" font-weight="500" fill="{t['ink_soft']}">{esc(profile['status'])}</text>

          <text x="24" y="114" class="sans" font-size="44" font-weight="700" letter-spacing="-1.6" fill="url(#{p}-title)">{esc(profile['name'])}</text>
          <text x="24" y="142" class="mono" font-size="13" fill="{t['ink_muted']}">{esc(profile['handle'])}</text>

          <text x="24" y="182" class="sans" font-size="19" font-weight="500" letter-spacing="-0.3" fill="{t['ink_soft']}">making things that don't feel</text>
          <text x="24" y="208" class="sans" font-size="19" font-weight="500" letter-spacing="-0.3" fill="{t['ink_soft']}">real until made.</text>

          {''.join(pills_svg)}

          <!-- Compact liquid glass showcase strip -->
          <g class="float-slow">
            <rect x="24" y="330" width="392" height="102" rx="16" fill="url(#{p}-glassCard)" stroke="{t['border']}"/>
            <rect x="38" y="346" width="36" height="36" rx="10" fill="rgba(34,211,238,0.14)" stroke="rgba(34,211,238,0.35)"/>
            <g transform="translate(45,353) scale(0.92)">{icon_paths("cursor", "#22d3ee")}</g>
            <text x="86" y="362" class="sans" font-size="14" font-weight="600" fill="{t['ink']}">glide · Liquid Glass Cursor</text>
            <text x="86" y="381" class="mono" font-size="11" fill="{t['ink_muted']}">Rust · Windows 11 · Glass / Metal / Ink</text>
            <rect x="38" y="398" width="364" height="2" rx="1" fill="{t['border_soft']}"/>
            <rect x="38" y="398" width="160" height="2" rx="1" fill="url(#{p}-chipBar)"/>
            <text x="38" y="418" class="mono" font-size="11" fill="{t['ink_muted']}">{stats['public_repos']} public repos · {stats['total_contributions']} contributions this year</text>
          </g>
        </g>
        <line x1="24" y1="1.2" x2="{w - 24}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1.2"/>
        '''
    else:
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t['bg']}" stroke="{t['border']}"/>
        <g clip-path="url(#{p}-clip)">
          <!-- Ambient liquid orbs -->
          <circle class="orb-drift" cx="920" cy="95" r="290" fill="url(#{p}-orbA)"/>
          <circle cx="1070" cy="310" r="260" fill="url(#{p}-orbB)"/>
          <circle cx="180" cy="350" r="250" fill="url(#{p}-orbC)"/>

          <!-- Subtle drafting grid -->
          <g opacity="{'0.055' if theme_name == 'dark' else '0.045'}">
            {''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{t["ink"]}" stroke-width="1"/>' for x in range(60, w, 60))}
            {''.join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{t["ink"]}" stroke-width="1"/>' for y in range(60, h, 60))}
          </g>

          <!-- Left column -->
          <rect x="54" y="48" width="250" height="30" rx="15" fill="{t['glass_strong']}" stroke="{t['border']}"/>
          <circle class="pulse-dot" cx="72" cy="63" r="4.2" fill="#34d399"/>
          <text x="85" y="67.5" class="mono" font-size="11.5" font-weight="500" fill="{t['ink_soft']}">{esc(profile['status'])}</text>

          <text x="54" y="156" class="sans" font-size="68" font-weight="700" letter-spacing="-2.6" fill="url(#{p}-title)">{esc(profile['name'])}</text>
          <text x="56" y="196" class="sans" font-size="25" font-weight="400" letter-spacing="-0.5" fill="{t['ink_soft']}">making things that don't feel</text>
          <text x="56" y="229" class="sans" font-size="25" font-weight="400" letter-spacing="-0.5" fill="{t['ink_soft']}">real until made.</text>

          <text x="56" y="264" class="mono" font-size="12.5" fill="{t['ink_muted']}">{esc(profile['handle'])}  ·  {stats['public_repos']} public repos  ·  {stats['total_contributions']} contributions</text>

          {''.join(pills_svg)}

          <!-- Right column: Spatial Liquid Glass Stack -->
          <!-- Back tilted glass layer -->
          <g transform="translate(808, 48) rotate(5)"><g class="float-mid">
            <rect x="0" y="0" width="320" height="196" rx="22" fill="url(#{p}-glassCard)" stroke="{t['border']}"/>
            <circle cx="26" cy="24" r="5" fill="#fb7185" opacity="0.75"/>
            <circle cx="44" cy="24" r="5" fill="#fbbf24" opacity="0.75"/>
            <circle cx="62" cy="24" r="5" fill="#34d399" opacity="0.75"/>
            <text x="86" y="28" class="mono" font-size="11" fill="{t['ink_muted']}">smooth · win11 shell</text>
            <rect x="22" y="48" width="276" height="1" fill="{t['border_soft']}"/>
            <rect x="22" y="64" width="120" height="58" rx="12" fill="{t['glass']}" stroke="{t['border_soft']}"/>
            <rect x="154" y="64" width="144" height="58" rx="12" fill="{t['glass']}" stroke="{t['border_soft']}"/>
            <rect x="22" y="134" width="276" height="40" rx="12" fill="{t['glass']}" stroke="{t['border_soft']}"/>
            <rect x="34" y="150" width="120" height="8" rx="4" fill="url(#{p}-chipBar)" opacity="0.75"/>
          </g></g>

          <!-- Main foreground glass card (glide) -->
          <g transform="translate(742, 118)"><g class="float-slow">
            <rect x="0" y="0" width="332" height="164" rx="20" fill="{t['surface']}" fill-opacity="{'0.86' if theme_name == 'dark' else '0.88'}" stroke="{t['border']}"/>
            <line x1="20" y1="1" x2="312" y2="1" stroke="url(#{p}-spec)" stroke-width="1.2"/>
            <rect x="22" y="22" width="46" height="46" rx="13" fill="rgba(34,211,238,0.14)" stroke="rgba(34,211,238,0.38)"/>
            <g transform="translate(33,33)">{icon_paths("cursor", "#22d3ee")}</g>
            <text x="82" y="42" class="sans" font-size="18" font-weight="600" letter-spacing="-0.3" fill="{t['ink']}">glide</text>
            <text x="82" y="61" class="mono" font-size="11.5" fill="{t['ink_muted']}">liquid glass · metal · ink · clay</text>
            <rect x="256" y="28" width="54" height="22" rx="11" fill="rgba(34,211,238,0.14)" stroke="rgba(34,211,238,0.35)"/>
            <text x="283" y="42.5" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{'#67e8f9' if theme_name == 'dark' else '#0284c7'}">RUST</text>

            <rect x="22" y="88" width="288" height="52" rx="13" fill="{t['glass']}" stroke="{t['border_soft']}"/>
            <text x="38" y="110" class="mono" font-size="11" fill="{t['ink_muted']}">craft_profile</text>
            <text x="38" y="128" class="mono" font-size="11" font-weight="600" fill="{t['ink']}">optics="glass" · fps="120"</text>
            <rect x="228" y="102" width="66" height="24" rx="12" fill="rgba(52,211,153,0.14)" stroke="rgba(52,211,153,0.34)"/>
            <circle class="pulse-dot" cx="242" cy="114" r="3" fill="#34d399"/>
            <text x="266" y="118" text-anchor="middle" class="mono" font-size="10" font-weight="600" fill="{'#6ee7b7' if theme_name == 'dark' else '#059669'}">LIVE</text>
          </g></g>

          <!-- Floating Audio Mini-Pill (Audible) -->
          <g transform="translate(888, 298)"><g class="float-mid">
            <rect x="0" y="0" width="218" height="52" rx="16" fill="{t['surface_alt']}" fill-opacity="0.92" stroke="{t['border']}"/>
            <rect x="12" y="11" width="30" height="30" rx="9" fill="rgba(52,211,153,0.14)" stroke="rgba(52,211,153,0.35)"/>
            <!-- Animated EQ bars -->
            <rect class="eq-a" x="20" y="18" width="3" height="16" rx="1.5" fill="#34d399"/>
            <rect class="eq-b" x="25.5" y="18" width="3" height="16" rx="1.5" fill="#22d3ee"/>
            <rect class="eq-c" x="31" y="18" width="3" height="16" rx="1.5" fill="#818cf8"/>
            <text x="52" y="25" class="sans" font-size="13" font-weight="600" fill="{t['ink']}">Audible</text>
            <text x="52" y="40" class="mono" font-size="10.5" fill="{t['ink_muted']}">offline-first player</text>
          </g></g>
        </g>
        <line x1="30" y1="1.2" x2="{w - 30}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1.3"/>
        '''

    return svg_wrap(w, h, body, defs)


def render_metrics(stats: dict, theme_name: str, mobile: bool) -> str:
    t = THEMES[theme_name]
    p = f"metrics-{theme_name}-{'m' if mobile else 'd'}"
    langs = stats.get("languages", [])
    total_lang = sum(x["count"] for x in langs) or 1
    lang_palette = t["lang_palette"]

    if mobile:
        w, h = 440, 290
        defs = base_card_defs(p, t, w, h)
        # Compact 2 top boxes + language bar card
        bw = 212
        # Stacked bar
        bar_w = w - 76
        bx = 38
        segs = []
        legend = []
        for idx, item in enumerate(langs[:5]):
            color = lang_palette[idx % len(lang_palette)]
            sw = max(8, bar_w * item["count"] / total_lang)
            if idx == min(4, len(langs) - 1):
                sw = max(4, (38 + bar_w) - bx)
            segs.append(f'<rect x="{bx:.1f}" y="216" width="{sw:.1f}" height="8" rx="4" fill="{color}"/>')
            bx += sw + 3
            lx = 38 + (idx % 3) * 124
            ly = 246 + (idx // 3) * 20
            pct = round(item["count"] * 100 / total_lang)
            legend.append(
                f'<circle cx="{lx + 4}" cy="{ly - 4}" r="4" fill="{color}"/>'
                f'<text x="{lx + 14}" y="{ly}" class="mono" font-size="11" fill="{t["ink_soft"]}">{esc(item["name"])} {pct}%</text>'
            )

        body = f'''
        <rect x="0.5" y="0.5" width="{bw}" height="148" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="20" y="34" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{t['ink_muted']}">SHIPPED REPOS</text>
        <text x="20" y="92" class="sans" font-size="48" font-weight="700" letter-spacing="-1.8" fill="{t['ink']}">{stats['public_repos']}</text>
        <text x="20" y="122" class="mono" font-size="11" fill="{t['ink_muted']}">{stats['original_repos']} original · {stats['fork_repos']} forks</text>

        <rect x="{bw + 14}" y="0.5" width="{bw}" height="148" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="{bw + 34}" y="34" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{t['ink_muted']}">CONTRIBUTIONS</text>
        <text x="{bw + 34}" y="92" class="sans" font-size="48" font-weight="700" letter-spacing="-1.8" fill="{t['ink']}">{stats['total_contributions']}</text>
        <text x="{bw + 34}" y="122" class="mono" font-size="11" fill="{t['ink_muted']}">{stats['active_days']} active days · {stats['longest_streak']}d best</text>

        <rect x="0.5" y="164" width="{w - 1}" height="125" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="38" y="196" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.8" fill="{t['ink_muted']}">LANGUAGE MIX</text>
        {''.join(segs)}
        {''.join(legend)}
        '''
        return svg_wrap(w, h, body, defs)

    w, h = 1200, 146
    defs = base_card_defs(p, t, w, h)
    gap = 18
    cw = (w - gap * 2) / 3  # 388

    # Stacked language bar in card 3
    bar_x0 = cw * 2 + gap * 2 + 24
    bar_w = cw - 48
    bx = bar_x0
    segs = []
    legend = []
    for idx, item in enumerate(langs[:5]):
        color = lang_palette[idx % len(lang_palette)]
        sw = max(10, (bar_w - 16) * item["count"] / total_lang)
        segs.append(f'<rect x="{bx:.1f}" y="72" width="{sw:.1f}" height="10" rx="5" fill="{color}"/>')
        bx += sw + 4
        lx = bar_x0 + (idx % 3) * 114
        ly = 104 + (idx // 3) * 19
        pct = round(item["count"] * 100 / total_lang)
        legend.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.8" fill="{color}"/>'
            f'<text x="{lx + 12}" y="{ly}" class="mono" font-size="10.4" fill="{t["ink_soft"]}">{esc(item["name"])} {pct}%</text>'
        )

    body = f'''
    <!-- Card 1: Repos -->
    <rect x="0.5" y="0.5" width="{cw:.1f}" height="{h - 1}" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="22" y1="1.2" x2="{cw - 22:.1f}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1"/>
    <text x="28" y="34" class="mono" font-size="11" font-weight="600" letter-spacing="1.0" fill="{t['ink_muted']}">SHIPPED REPOS</text>
    <text x="28" y="92" class="sans" font-size="48" font-weight="700" letter-spacing="-1.8" fill="{t['ink']}">{stats['public_repos']}</text>
    <text x="108" y="88" class="mono" font-size="12" fill="{t['ink_muted']}">public</text>
    <text x="28" y="121" class="mono" font-size="12" fill="{t['ink_soft']}">{stats['original_repos']} original  ·  {stats['fork_repos']} forks  ·  ★ {stats['total_stars']} stars</text>

    <!-- Card 2: Contributions -->
    <rect x="{cw + gap:.1f}" y="0.5" width="{cw:.1f}" height="{h - 1}" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="{cw + gap + 22:.1f}" y1="1.2" x2="{cw * 2 + gap - 22:.1f}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1"/>
    <text x="{cw + gap + 28:.1f}" y="34" class="mono" font-size="11" font-weight="600" letter-spacing="1.0" fill="{t['ink_muted']}">CONTRIBUTIONS · 12M</text>
    <text x="{cw + gap + 28:.1f}" y="92" class="sans" font-size="48" font-weight="700" letter-spacing="-1.8" fill="{t['ink']}">{stats['total_contributions']}</text>
    <text x="{cw + gap + 114:.1f}" y="88" class="mono" font-size="12" fill="{t['ink_muted']}">this year</text>
    <text x="{cw + gap + 28:.1f}" y="121" class="mono" font-size="12" fill="{t['ink_soft']}">{stats['active_days']} active days  ·  {stats['longest_streak']}d longest  ·  {stats['current_streak']}d streak</text>

    <!-- Card 3: Language mix -->
    <rect x="{cw * 2 + gap * 2:.1f}" y="0.5" width="{cw:.1f}" height="{h - 1}" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="{cw * 2 + gap * 2 + 22:.1f}" y1="1.2" x2="{w - 22}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1"/>
    <text x="{bar_x0:.1f}" y="34" class="mono" font-size="11" font-weight="600" letter-spacing="1.0" fill="{t['ink_muted']}">LANGUAGE MIX</text>
    <text x="{bar_x0:.1f}" y="58" class="sans" font-size="14" font-weight="500" fill="{t['ink_soft']}">Across public repositories</text>
    {''.join(segs)}
    {''.join(legend)}
    '''
    return svg_wrap(w, h, body, defs)


def render_calendar(stats: dict, theme_name: str, mobile: bool) -> str:
    t = THEMES[theme_name]
    p = f"cal-{theme_name}-{'m' if mobile else 'd'}"
    days = stats.get("contributions", [])
    levels = t["levels"]

    # Group into weeks (Sunday..Saturday columns)
    if days:
        first_date = dt.date.fromisoformat(days[0]["date"])
        pad = (first_date.weekday() + 1) % 7  # Sun=0..Sat=6
        padded = [None] * pad + days
    else:
        padded = []
    weeks = [padded[i : i + 7] for i in range(0, len(padded), 7)]

    if mobile:
        # Show last 22 weeks cleanly on mobile
        recent_weeks = weeks[-22:] if len(weeks) > 22 else weeks
        w, h = 440, 212
        defs = base_card_defs(p, t, w, h)
        cell = 13
        step = 17
        ox, oy = 32, 74
        cells = []
        month_labels = []
        last_m = None
        for wi, wk in enumerate(recent_weeks):
            for di, day in enumerate(wk):
                if day is None:
                    continue
                if di == 0:
                    m_abbr = dt.date.fromisoformat(day["date"]).strftime("%b")
                    if m_abbr != last_m:
                        month_labels.append(
                            f'<text x="{ox + wi * step}" y="{oy - 9}" class="mono" font-size="10" fill="{t["ink_muted"]}">{m_abbr}</text>'
                        )
                        last_m = m_abbr
                lvl = max(0, min(4, int(day.get("level", 0))))
                cells.append(
                    f'<rect x="{ox + wi * step}" y="{oy + di * step}" width="{cell}" height="{cell}" rx="3.2" fill="{levels[lvl]}">'
                    f'<title>{day["date"]}: {day["count"]} contribution(s)</title></rect>'
                )
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="24" y="34" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.9" fill="{t['ink_muted']}">CONTRIBUTION RIVER · RECENT 22W</text>
        <text x="24" y="54" class="sans" font-size="13.5" font-weight="500" fill="{t['ink_soft']}">{stats['total_contributions']} total contributions · updated {stats['updated_at']}</text>
        {''.join(month_labels)}
        {''.join(cells)}
        '''
        return svg_wrap(w, h, body, defs)

    w, h = 1200, 232
    defs = base_card_defs(p, t, w, h)
    # Center the full 53-week grid cleanly
    cell = 15
    step = 20.4
    grid_w = len(weeks) * step
    ox = (w - grid_w) / 2
    oy = 88

    cells = []
    month_labels = []
    last_m = None
    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk):
            if day is None:
                continue
            d_obj = dt.date.fromisoformat(day["date"])
            if di == 0 or (wi == 0 and di == 0):
                m_abbr = d_obj.strftime("%b")
                if m_abbr != last_m and not (wi == 0 and d_obj.day > 20):
                    month_labels.append(
                        f'<text x="{ox + wi * step:.1f}" y="{oy - 10}" class="mono" font-size="11" fill="{t["ink_muted"]}">{m_abbr}</text>'
                    )
                    last_m = m_abbr
            lvl = max(0, min(4, int(day.get("level", 0))))
            cells.append(
                f'<rect x="{ox + wi * step:.1f}" y="{oy + di * step:.1f}" width="{cell}" height="{cell}" rx="3.8" fill="{levels[lvl]}">'
                f'<title>{day["date"]}: {day["count"]} contribution(s)</title></rect>'
            )

    # Legend (Less ... More)
    leg_x = w - 210
    leg_items = [
        f'<text x="{leg_x - 36}" y="42" class="mono" font-size="11" fill="{t["ink_muted"]}">Less</text>'
    ]
    for i, c in enumerate(levels):
        leg_items.append(
            f'<rect x="{leg_x + i * 18}" y="31" width="13" height="13" rx="3" fill="{c}"/>'
        )
    leg_items.append(
        f'<text x="{leg_x + 5 * 18 + 4}" y="42" class="mono" font-size="11" fill="{t["ink_muted"]}">More</text>'
    )

    dr = stats.get("date_range", {})
    range_label = f"{dr.get('start', '')}  →  {dr.get('end', '')}"
    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="28" y1="1.2" x2="{w - 28}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1.1"/>
    <text x="32" y="38" class="mono" font-size="11" font-weight="600" letter-spacing="1.0" fill="{t['ink_muted']}">CONTRIBUTION RIVER</text>
    <text x="32" y="60" class="sans" font-size="15" font-weight="500" fill="{t['ink_soft']}">{stats['total_contributions']} public contributions  ·  {range_label}</text>
    {''.join(leg_items)}
    {''.join(month_labels)}
    {''.join(cells)}
    '''
    return svg_wrap(w, h, body, defs)


def render_tile(tile: dict, idx: int, theme_name: str, mobile: bool) -> str:
    t = THEMES[theme_name]
    stroke, soft_bg, soft_border = t["accents"][tile["accent"]]
    p = f"tile-{idx}-{theme_name}-{'m' if mobile else 'd'}"
    w, h = (440, 152) if mobile else (386, 178)
    defs = base_card_defs(p, t, w, h) + f'''
    <radialGradient id="{p}-glow" cx="85%" cy="15%" r="65%">
      <stop offset="0%" stop-color="{stroke}" stop-opacity="{'0.18' if theme_name == 'dark' else '0.11'}"/>
      <stop offset="100%" stop-color="{stroke}" stop-opacity="0"/>
    </radialGradient>
    '''
    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
    <g clip-path="url(#{p}-clip)">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{p}-glow)"/>
      <line x1="22" y1="1.2" x2="{w - 22}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1"/>
      <text x="26" y="34" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.9" fill="{stroke}">{esc(tile['eyebrow'])}</text>
      <rect x="{w - 66}" y="22" width="42" height="42" rx="12" fill="{soft_bg}" stroke="{soft_border}"/>
      <g transform="translate({w - 57}, 31)">{icon_paths(tile['icon'], stroke)}</g>

      <text x="26" y="{78 if mobile else 86}" class="sans" font-size="{24 if mobile else 27}" font-weight="700" letter-spacing="-0.8" fill="{t['ink']}">{esc(tile['title'])}</text>
      <text x="26" y="{106 if mobile else 118}" class="sans" font-size="{13.5 if mobile else 14.5}" fill="{t['ink_soft']}">{esc(tile['lines'][0])}</text>
      <text x="26" y="{126 if mobile else 140}" class="sans" font-size="{13.5 if mobile else 14.5}" fill="{t['ink_soft']}">{esc(tile['lines'][1])}</text>
    </g>
    '''
    return svg_wrap(w, h, body, defs)


def render_project(proj: dict, stars: int, theme_name: str, mobile: bool) -> str:
    t = THEMES[theme_name]
    stroke, soft_bg, soft_border = t["accents"][proj["accent"]]
    p = f"proj-{proj['slug']}-{theme_name}-{'m' if mobile else 'd'}"
    w, h = (440, 146) if mobile else (1200, 118)
    defs = base_card_defs(p, t, w, h) + f'''
    <linearGradient id="{p}-accentRail" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{stroke}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{stroke}" stop-opacity="0.25"/>
    </linearGradient>
    '''

    badge_text = f"★ {stars} · {proj['badge']}" if stars > 0 else proj["badge"]
    badge_w = max(84, len(badge_text) * 7.6 + 24)

    if mobile:
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{t['surface']}" stroke="{t['border']}"/>
        <rect x="1.5" y="24" width="3" height="{h - 48}" rx="1.5" fill="url(#{p}-accentRail)"/>
        <rect x="20" y="22" width="40" height="40" rx="11" fill="{soft_bg}" stroke="{soft_border}"/>
        <g transform="translate(28, 30)">{icon_paths(proj['icon'], stroke)}</g>
        <text x="72" y="39" class="sans" font-size="18" font-weight="700" letter-spacing="-0.4" fill="{t['ink']}">{esc(proj['title'])}</text>
        <text x="72" y="57" class="mono" font-size="11" fill="{t['ink_muted']}">{esc(proj['stack'])}</text>
        <text x="20" y="88" class="sans" font-size="13.5" fill="{t['ink_soft']}">{esc(proj['description'][:54])}</text>
        <text x="20" y="106" class="sans" font-size="13.5" fill="{t['ink_soft']}">{esc(proj['description'][54:] if len(proj['description']) > 54 else '')}</text>
        <rect x="20" y="114" width="{badge_w}" height="21" rx="10.5" fill="{soft_bg}" stroke="{soft_border}"/>
        <text x="{20 + badge_w / 2:.1f}" y="128" text-anchor="middle" class="mono" font-size="9.5" font-weight="600" fill="{stroke}">{esc(badge_text)}</text>
        '''
        return svg_wrap(w, h, body, defs)

    stack_w = max(92, len(proj["stack"]) * 7.6 + 26)
    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{t['surface']}" stroke="{t['border']}"/>
    <line x1="22" y1="1.2" x2="{w - 22}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="0.9"/>
    <rect x="1.5" y="24" width="3.5" height="{h - 48}" rx="1.75" fill="url(#{p}-accentRail)"/>

    <rect x="28" y="31" width="56" height="56" rx="15" fill="{soft_bg}" stroke="{soft_border}"/>
    <g transform="translate(44, 47)">{icon_paths(proj['icon'], stroke)}</g>

    <text x="106" y="51" class="sans" font-size="21" font-weight="700" letter-spacing="-0.4" fill="{t['ink']}">{esc(proj['title'])}</text>
    <text x="106" y="77" class="sans" font-size="15" fill="{t['ink_soft']}">{esc(proj['description'])}</text>

    <!-- Right metadata pills -->
    <rect x="{w - 64 - stack_w - 10 - badge_w:.1f}" y="45" width="{badge_w:.1f}" height="28" rx="14" fill="{soft_bg}" stroke="{soft_border}"/>
    <text x="{w - 64 - stack_w - 10 - badge_w / 2:.1f}" y="63" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" letter-spacing="0.4" fill="{stroke}">{esc(badge_text)}</text>

    <rect x="{w - 64 - stack_w:.1f}" y="45" width="{stack_w:.1f}" height="28" rx="14" fill="{t['glass_strong']}" stroke="{t['border']}"/>
    <text x="{w - 64 - stack_w / 2:.1f}" y="63" text-anchor="middle" class="mono" font-size="11.5" font-weight="500" fill="{t['ink_soft']}">{esc(proj['stack'])}</text>

    <g transform="translate({w - 48}, 47)">{icon_paths("arrow", t['ink_muted'])}</g>
    '''
    return svg_wrap(w, h, body, defs)


def render_footer(profile: dict, stats: dict, theme_name: str, mobile: bool) -> str:
    t = THEMES[theme_name]
    p = f"footer-{theme_name}-{'m' if mobile else 'd'}"
    w, h = (440, 124) if mobile else (1200, 118)
    defs = base_card_defs(p, t, w, h) + f'''
    <linearGradient id="{p}-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['orb_a']}" stop-opacity="{'0.20' if theme_name == 'dark' else '0.11'}"/>
      <stop offset="50%" stop-color="{t['orb_b']}" stop-opacity="{'0.16' if theme_name == 'dark' else '0.09'}"/>
      <stop offset="100%" stop-color="{t['orb_c']}" stop-opacity="{'0.18' if theme_name == 'dark' else '0.10'}"/>
    </linearGradient>
    '''
    if mobile:
        body = f'''
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="{t['surface']}" stroke="{t['border']}"/>
        <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="url(#{p}-grad)"/>
        <text x="24" y="48" class="sans" font-size="20" font-weight="700" letter-spacing="-0.4" fill="{t['ink']}">Explore all {stats['public_repos']} repositories</text>
        <text x="24" y="74" class="mono" font-size="11.5" fill="{t['ink_muted']}">{esc(profile['handle'])} · updated {stats['updated_at']}</text>
        <g transform="translate({w - 50}, 44)">{icon_paths("arrow", t['ink'])}</g>
        '''
        return svg_wrap(w, h, body, defs)

    body = f'''
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="{t['surface']}" stroke="{t['border']}"/>
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="url(#{p}-grad)"/>
    <line x1="28" y1="1.2" x2="{w - 28}" y2="1.2" stroke="url(#{p}-spec)" stroke-width="1.1"/>
    <text x="40" y="54" class="sans" font-size="24" font-weight="700" letter-spacing="-0.6" fill="{t['ink']}">Explore all {stats['public_repos']} repositories on GitHub</text>
    <text x="40" y="82" class="mono" font-size="12.5" fill="{t['ink_muted']}">{esc(profile['handle'])}  ·  Refreshed daily by GitHub Actions  ·  {stats['updated_at']}</text>
    <rect x="{w - 208}" y="37" width="168" height="44" rx="22" fill="{t['glass_strong']}" stroke="{t['border']}"/>
    <text x="{w - 134}" y="64" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{t['ink']}">View all repos</text>
    <g transform="translate({w - 78}, 47)">{icon_paths("arrow", t['ink'])}</g>
    '''
    return svg_wrap(w, h, body, defs)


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
        pic(
            "hero",
            f"{profile['name']} — {profile['headline']} ({profile['status']})",
        ),
        "",
        pic(
            "metrics",
            f"{stats['public_repos']} public repos, {stats['total_contributions']} contributions, {stats['active_days']} active days.",
        ),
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
        pic(
            "calendar",
            f"Contribution river: {stats['total_contributions']} public contributions ({stats['date_range']['start']} to {stats['date_range']['end']}).",
        ),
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
        pic("footer", f"Explore all {stats['public_repos']} repositories on GitHub"),
        "</a>",
        "",
        f"<sub>Auto-updated daily via GitHub Actions · Last refresh: {stats['updated_at']} · Designed with custom dual-theme SVG cards (Light &amp; Dark adaptive).</sub>",
        "",
    ])
    return "\n".join(lines)


def build_preview(profile: dict, stats: dict) -> str:
    sections_html = []
    for sec in profile["sections"]:
        cards = []
        for proj in profile["projects"]:
            if proj["section"] != sec["id"]:
                continue
            cards.append(
                f'<img class="card" data-name="project-{proj["slug"]}" src="./cards/dark/project-{proj["slug"]}.svg" alt="{esc(proj["title"])}">'
            )
        sections_html.append(
            f'<h2>{esc(sec["title"])}</h2><p class="sub">{esc(sec["subtitle"])}</p>'
            + "".join(cards)
        )

    tiles = "".join(
        f'<img class="tile" data-name="tile-{i}" src="./cards/dark/tile-{i}.svg" alt="{esc(tile["title"])}">'
        for i, tile in enumerate(profile["tiles"])
    )

    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(profile["name"])} · GitHub Profile Preview</title>
  <style>
    :root {{ --bg: #06070a; --fg: #f4f6fb; --muted: #8b95ad; --pill: rgba(255,255,255,0.08); --bd: rgba(255,255,255,0.14); }}
    :root[data-theme="light"] {{ --bg: #eef2f7; --fg: #0f172a; --muted: #475569; --pill: rgba(15,23,42,0.06); --bd: rgba(15,23,42,0.12); }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 28px 20px 60px; background: var(--bg); color: var(--fg);
      font-family: {FONT_SANS}; transition: background .25s ease, color .25s ease;
    }}
    .toolbar {{
      max-width: 920px; margin: 0 auto 20px; display: flex; justify-content: space-between; align-items: center;
      font-size: 13px; color: var(--muted);
    }}
    button {{
      appearance: none; border: 1px solid var(--bd); background: var(--pill); color: var(--fg);
      padding: 7px 14px; border-radius: 999px; cursor: pointer; font-weight: 600; font-size: 12px;
    }}
    .wrap {{ max-width: 920px; margin: 0 auto; display: flex; flex-direction: column; gap: 14px; }}
    .tiles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
    img {{ width: 100%; height: auto; display: block; border-radius: 20px; }}
    .card {{ margin-top: 8px; border-radius: 16px; }}
    h2 {{ margin: 22px 0 2px; font-size: 20px; letter-spacing: -0.3px; }}
    .sub {{ margin: 0 0 8px; font-size: 13px; color: var(--muted); }}
    @media (max-width: 600px) {{ .tiles {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <div class="toolbar">
    <span>GitHub Profile Live Preview · {esc(profile["handle"])} ({stats["public_repos"]} repos, {stats["total_contributions"]} contributions)</span>
    <div style="display:flex;gap:8px">
      <button onclick="toggleTheme()">Toggle Light / Dark</button>
      <button onclick="toggleWidth()">Toggle Mobile / Desktop</button>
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
    let theme = 'dark';
    let mobile = false;
    function sync() {{
      document.documentElement.setAttribute('data-theme', theme);
      document.getElementById('wrap').style.maxWidth = mobile ? '420px' : '920px';
      document.querySelectorAll('img[data-name]').forEach(img => {{
        const suffix = mobile ? '-mobile' : '';
        img.src = `./cards/${{theme}}/${{img.dataset.name}}${{suffix}}.svg`;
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
    for theme_name in ("dark", "light"):
        out = CARDS_DIR / theme_name
        for mobile in (False, True):
            sfx = "-mobile" if mobile else ""
            write(out / f"hero{sfx}.svg", render_hero(profile, stats, theme_name, mobile))
            write(out / f"metrics{sfx}.svg", render_metrics(stats, theme_name, mobile))
            write(out / f"calendar{sfx}.svg", render_calendar(stats, theme_name, mobile))
            write(out / f"footer{sfx}.svg", render_footer(profile, stats, theme_name, mobile))
            count += 4
            for i, tile in enumerate(profile["tiles"]):
                write(out / f"tile-{i}{sfx}.svg", render_tile(tile, i, theme_name, mobile))
                count += 1
            for proj in profile["projects"]:
                stars = int(stars_map.get(proj["slug"], 0))
                write(
                    out / f"project-{proj['slug']}{sfx}.svg",
                    render_project(proj, stars, theme_name, mobile),
                )
                count += 1

    write(README_PATH, build_readme(profile, stats))
    write(PREVIEW_PATH, build_preview(profile, stats))
    print(f"Generated {count} SVG cards + README.md + preview.html")


if __name__ == "__main__":
    main()
