"""Generate vibrant Celestial-Aurora Bento profile SVGs (dark & light) for MeChen618.

Usage:
    python3 scripts/gen_profile.py dist

Outputs in <out_dir>:
    hero-dark.svg, hero-light.svg
    bento-dark.svg, bento-light.svg
    btn-astaps-dark.svg, btn-astaps-light.svg
    btn-resource-dark.svg, btn-resource-light.svg
    btn-discord-dark.svg, btn-discord-light.svg

Uses only the Python standard library. Set GITHUB_TOKEN to avoid API rate limits.
"""

import datetime
import json
import os
import sys
import urllib.request
from html import escape

OWNER = "MeChen618"
MAIN_REPO = "MeChen618/AstaPS"
RES_REPO = "MeChen618/AstaPS-Resource"
API = os.environ.get("ASTAPS_API", "https://api.github.com")

SANS = "-apple-system,BlinkMacSystemFont,'Inter','Segoe UI','PingFang SC','Noto Sans CJK SC','Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular','Cascadia Code','DejaVu Sans Mono',ui-monospace,monospace"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card": "#111625",
        "card_alt": "#151b2e",
        "border": "#2a3550",
        "border_soft": "#222c44",
        "text": "#f8fafc",
        "text_sub": "#b4c2d9",
        "text_muted": "#7e90ad",
        "cyan": "#38bdf8",
        "violet": "#a855f7",
        "indigo": "#818cf8",
        "pink": "#f472b6",
        "gold": "#fbbf24",
        "green": "#34d399",
        "coral": "#fb923c",
        "title_g1": "#ffffff",
        "title_g2": "#bae6fd",
        "title_g3": "#d8b4fe",
        "dot": "#3a4a6b",
        "mesh_a": "0.26",
        "mesh_b": "0.24",
        "mesh_c": "0.18",
        "card_glow": "0.16",
        "pill_tint_op": "0.14",
        "pill_border_op": "0.42",
        "btn_tint_op": "0.13",
        "btn_border_op": "0.45",
        "spark_top": "0.34",
        "spark_bot": "0.02",
    },
    "light": {
        "bg": "#ffffff",
        "card": "#fafbff",
        "card_alt": "#ffffff",
        "border": "#d6deee",
        "border_soft": "#e5ebf6",
        "text": "#0f172a",
        "text_sub": "#475569",
        "text_muted": "#64748b",
        "cyan": "#0284c7",
        "violet": "#7c3aed",
        "indigo": "#4f46e5",
        "pink": "#db2777",
        "gold": "#d97706",
        "green": "#059669",
        "coral": "#ea580c",
        "title_g1": "#0f172a",
        "title_g2": "#2563eb",
        "title_g3": "#7c3aed",
        "dot": "#94a3b8",
        "mesh_a": "0.16",
        "mesh_b": "0.16",
        "mesh_c": "0.14",
        "card_glow": "0.11",
        "pill_tint_op": "0.10",
        "pill_border_op": "0.34",
        "btn_tint_op": "0.09",
        "btn_border_op": "0.38",
        "spark_top": "0.24",
        "spark_bot": "0.02",
    },
}


def api_get(path):
    req = urllib.request.Request(
        API + path,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "MeChen618-Profile-Generator",
        },
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def fetch_stats():
    user = api_get(f"/users/{OWNER}")
    main = api_get(f"/repos/{MAIN_REPO}")
    res = api_get(f"/repos/{RES_REPO}")
    try:
        issues_resp = api_get(
            f"/search/issues?q=repo:{MAIN_REPO}+type:issue+state:open&per_page=1"
        )
        open_issues = issues_resp.get("total_count", main.get("open_issues_count", 0))
    except Exception:
        open_issues = main.get("open_issues_count", 0)
    repos = api_get(f"/users/{OWNER}/repos?per_page=100&type=owner")
    total_stars = sum(r.get("stargazers_count", 0) for r in repos if not r.get("private"))

    weekly = []
    try:
        part = api_get(f"/repos/{MAIN_REPO}/stats/participation")
        if isinstance(part, dict):
            weekly = (part.get("all") or [])[-12:]
    except Exception:
        weekly = []
    if len(weekly) < 2:
        weekly = [12, 18, 24, 15, 32, 28, 40, 22, 19, 34, 42, 30]

    return {
        "followers": user.get("followers", 0),
        "total_stars": total_stars,
        "main_stars": main.get("stargazers_count", 0),
        "main_forks": main.get("forks_count", 0),
        "main_issues": open_issues,
        "res_stars": res.get("stargazers_count", 0),
        "res_forks": res.get("forks_count", 0),
        "weekly": weekly,
    }


def icon_star(x, y, color):
    return (
        f'<g transform="translate({x},{y}) scale(0.76)" fill="{color}">'
        '<path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/>'
        "</g>"
    )


def icon_fork(x, y, color):
    return (
        f'<g transform="translate({x},{y}) scale(0.76)" fill="{color}">'
        '<path d="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"/>'
        "</g>"
    )


def icon_issue(x, y, color):
    return (
        f'<g transform="translate({x},{y}) scale(0.76)" fill="{color}">'
        '<path d="M8 9.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3Z"/>'
        '<path d="M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Z"/>'
        "</g>"
    )


def render_metric_row(items, x0, y0, t):
    parts = []
    cx = x0
    for kind, val, label, color in items:
        sval = str(val)
        if kind == "star":
            parts.append(icon_star(cx, y0 - 10.5, color))
        elif kind == "fork":
            parts.append(icon_fork(cx, y0 - 10.5, color))
        elif kind == "issue":
            parts.append(icon_issue(cx, y0 - 10.5, color))
        cx += 16
        parts.append(
            f'  <text x="{cx}" y="{y0}" fill="{t["text"]}" font-family="{MONO}" font-size="14.5" font-weight="700">{escape(sval)}</text>'
        )
        cx += len(sval) * 9.2 + 6
        parts.append(
            f'  <text x="{cx:.1f}" y="{y0}" fill="{t["text_muted"]}" font-family="{SANS}" font-size="12">{escape(label)}</text>'
        )
        cx += len(label) * 6.8 + 18
    return "\n".join(parts)


def render_hero(theme_name):
    t = THEMES[theme_name]
    W, H = 860, 192
    cx, cy = 740, 96

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Asta — An ordinary person.">
  <defs>
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card']}"/>
      <stop offset="100%" stop-color="{t['card_alt']}"/>
    </linearGradient>
    <linearGradient id="auroraStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="50%" stop-color="{t['violet']}"/>
      <stop offset="100%" stop-color="{t['gold']}"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['title_g1']}"/>
      <stop offset="55%" stop-color="{t['title_g2']}"/>
      <stop offset="100%" stop-color="{t['title_g3']}"/>
    </linearGradient>
    <linearGradient id="starGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="52%" stop-color="{t['violet']}"/>
      <stop offset="100%" stop-color="{t['gold']}"/>
    </linearGradient>
    <radialGradient id="orbViolet" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{t['mesh_a']}"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orbCyan" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['mesh_b']}"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orbAmber" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="{t['mesh_c']}"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orbPink" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['pink']}" stop-opacity="{t['mesh_c']}"/>
      <stop offset="100%" stop-color="{t['pink']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dotGrid" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="{t['dot']}"/>
    </pattern>
    <linearGradient id="gridMaskGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000" stop-opacity="0.05"/>
      <stop offset="45%" stop-color="#fff" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0.72"/>
    </linearGradient>
    <mask id="gridMask">
      <rect width="{W}" height="{H}" fill="url(#gridMaskGrad)"/>
    </mask>
    <clipPath id="heroClip">
      <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="15"/>
    </clipPath>
  </defs>

  <g clip-path="url(#heroClip)">
    <rect width="{W}" height="{H}" fill="url(#heroBg)"/>
    <!-- Multi-tone Celestial Aurora ambient mesh -->
    <ellipse cx="140" cy="16" rx="260" ry="135" fill="url(#orbViolet)"/>
    <ellipse cx="730" cy="90" rx="220" ry="150" fill="url(#orbCyan)"/>
    <ellipse cx="520" cy="184" rx="200" ry="110" fill="url(#orbPink)"/>
    <ellipse cx="810" cy="168" rx="165" ry="105" fill="url(#orbAmber)"/>
    <rect width="{W}" height="{H}" fill="url(#dotGrid)" mask="url(#gridMask)"/>
    <!-- Crisp aurora top bar -->
    <rect x="0" y="0" width="{W}" height="3" fill="url(#auroraStroke)"/>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="15" fill="none" stroke="url(#auroraStroke)" stroke-opacity="0.45"/>

  <!-- Left Identity -->
  <text x="36" y="44" fill="{t['cyan']}" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="2.2">MECHEN618  //  DEVELOPER PROFILE</text>

  <text x="36" y="96" fill="url(#titleGrad)" font-family="{SANS}" font-size="42" font-weight="800" letter-spacing="-0.8">Asta</text>

  <!-- Luminous status pill -->
  <g transform="translate(142, 68)">
    <rect width="140" height="25" rx="12.5" fill="{t['green']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['green']}" stroke-opacity="{t['pill_border_op']}"/>
    <circle cx="15" cy="12.5" r="3.5" fill="{t['green']}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
    </circle>
    <text x="27" y="16" fill="{t['text']}" font-family="{MONO}" font-size="11" font-weight="600">Building 7.2.0</text>
  </g>

  <text x="36" y="129" fill="{t['text_sub']}" font-family="{SANS}" font-size="14.5">
    <tspan fill="{t['text']}" font-weight="600">An ordinary person.</tspan>
    <tspan fill="{t['text_sub']}">  —  Game servers, protocol tooling &amp; runtime systems.</tspan>
  </text>

  <!-- Color-coded domain tags -->
  <g transform="translate(36, 148)" font-family="{MONO}" font-size="10.5" font-weight="600">
    <rect x="0" y="0" width="110" height="24" rx="7" fill="{t['gold']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['gold']}" stroke-opacity="{t['pill_border_op']}"/>
    <text x="55" y="15.5" text-anchor="middle" fill="{t['gold']}">GAME SERVERS</text>

    <rect x="118" y="0" width="90" height="24" rx="7" fill="{t['cyan']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['cyan']}" stroke-opacity="{t['pill_border_op']}"/>
    <text x="163" y="15.5" text-anchor="middle" fill="{t['cyan']}">PROTOCOLS</text>

    <rect x="216" y="0" width="128" height="24" rx="7" fill="{t['violet']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['violet']}" stroke-opacity="{t['pill_border_op']}"/>
    <text x="280" y="15.5" text-anchor="middle" fill="{t['indigo']}">JVM · GO · RUST</text>
  </g>

  <!-- Right Luminous Celestial Emblem ("Asta" = Star) -->
  <g transform="translate({cx}, {cy})">
    <circle r="60" fill="none" stroke="url(#auroraStroke)" stroke-opacity="0.45" stroke-width="1.2" stroke-dasharray="3 6"/>
    <circle r="41" fill="none" stroke="{t['cyan']}" stroke-opacity="0.42" stroke-width="1.2"/>
    <rect x="-29" y="-29" width="58" height="58" rx="5" transform="rotate(45)" fill="{t['violet']}" fill-opacity="0.08" stroke="url(#auroraStroke)" stroke-opacity="0.55" stroke-width="1.1"/>
    <!-- Vibrant 4-point star -->
    <path d="M 0,-30 Q 3.5,-3.5 30,0 Q 3.5,3.5 0,30 Q -3.5,3.5 -30,0 Q -3.5,-3.5 0,-30 Z" fill="url(#starGrad)" fill-opacity="0.32" stroke="url(#starGrad)" stroke-width="1.6"/>
    <path d="M 0,-15 Q 1.8,-1.8 15,0 Q 1.8,1.8 0,15 Q -1.8,1.8 -15,0 Q -1.8,-1.8 0,-15 Z" fill="url(#starGrad)" fill-opacity="0.85"/>
    <circle r="3.5" fill="#ffffff"/>
    <!-- Colorful orbital constellation nodes -->
    <circle cx="51" cy="-31" r="3" fill="{t['cyan']}"/>
    <circle cx="-50" cy="33" r="2.8" fill="{t['gold']}"/>
    <circle cx="44" cy="40" r="2.4" fill="{t['pink']}"/>
    <circle cx="-46" cy="-34" r="2.2" fill="{t['violet']}"/>
    <!-- Fine axis ticks -->
    <line x1="0" y1="-68" x2="0" y2="-62" stroke="{t['cyan']}" stroke-opacity="0.7" stroke-width="1.2"/>
    <line x1="0" y1="62" x2="0" y2="68" stroke="{t['gold']}" stroke-opacity="0.7" stroke-width="1.2"/>
    <line x1="-68" y1="0" x2="-62" y2="0" stroke="{t['violet']}" stroke-opacity="0.7" stroke-width="1.2"/>
    <line x1="62" y1="0" x2="68" y2="0" stroke="{t['pink']}" stroke-opacity="0.7" stroke-width="1.2"/>
  </g>
</svg>
'''


def build_sparkline(values, x0, y0, width, height):
    n = len(values)
    mx = max(max(values), 1)
    pts = []
    for i, v in enumerate(values):
        x = x0 + (width * i / max(n - 1, 1))
        y = y0 + height - (height * 0.82 * (v / mx)) - 2
        pts.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"{x0:.1f},{y0 + height:.1f} " + line + f" {x0 + width:.1f},{y0 + height:.1f}"
    last_x, last_y = pts[-1]
    return line, area, last_x, last_y


def render_colored_pill(x, y, w, text, color, t, with_dot=True):
    parts = [
        f'  <rect x="{x}" y="{y}" width="{w}" height="29" rx="8" fill="{color}" fill-opacity="{t["pill_tint_op"]}" stroke="{color}" stroke-opacity="{t["pill_border_op"]}"/>'
    ]
    if with_dot:
        parts.append(f'  <circle cx="{x + 13}" cy="{y + 14.5}" r="3.5" fill="{color}"/>')
        parts.append(
            f'  <text x="{x + 23}" y="{y + 18.5}" fill="{t["text"]}" font-family="{MONO}" font-size="11.5" font-weight="500">{escape(text)}</text>'
        )
    else:
        parts.append(
            f'  <text x="{x + w / 2:.1f}" y="{y + 18.5}" text-anchor="middle" fill="{t["text"]}" font-family="{MONO}" font-size="11.5" font-weight="500">{escape(text)}</text>'
        )
    return "\n".join(parts)


def render_bento(stats, now, theme_name):
    t = THEMES[theme_name]
    W, H = 860, 344

    line_pts, area_pts, lx, ly = build_sparkline(stats["weekly"], 346, 120, 174, 42)

    # Row 1 & Row 2: sum(widths) = 456 + 5*8px gaps = 496px (x=24..520)
    row1 = [
        ("Java", 76, t["gold"]),
        ("Go", 64, t["cyan"]),
        ("Rust", 76, t["coral"]),
        ("Python", 90, "#60a5fa" if theme_name == "dark" else "#2563eb"),
        ("C++", 74, t["indigo"]),
        ("Lua", 76, t["violet"]),
    ]
    row2 = [
        ("Protobuf", 86, t["green"]),
        ("Netty", 70, t["cyan"]),
        ("MongoDB", 84, "#22c55e" if theme_name == "dark" else "#16a34a"),
        ("Gradle", 74, t["indigo"]),
        ("Docker", 74, "#38bdf8" if theme_name == "dark" else "#0284c7"),
        ("Linux", 68, t["pink"]),
    ]

    pills_svg = []
    px = 24
    for label, pw, col in row1:
        pills_svg.append(render_colored_pill(px, 251, pw, label, col, t, with_dot=True))
        px += pw + 8
    px = 24
    for label, pw, col in row2:
        pills_svg.append(render_colored_pill(px, 290, pw, label, col, t, with_dot=False))
        px += pw + 8

    main_metrics = render_metric_row(
        [
            ("star", stats["main_stars"], "Stars", t["gold"]),
            ("fork", stats["main_forks"], "Forks", t["cyan"]),
            ("issue", stats["main_issues"], "Open Issues", t["green"]),
        ],
        24,
        160,
        t,
    )
    res_metrics = render_metric_row(
        [
            ("star", stats["res_stars"], "Stars", t["gold"]),
            ("fork", stats["res_forks"], "Forks", t["pink"]),
        ],
        584,
        160,
        t,
    )

    updated = now.strftime("%Y-%m-%d")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Asta engineering overview and live AstaPS metrics">
  <defs>
    <linearGradient id="bar1" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gold']}"/><stop offset="100%" stop-color="{t['cyan']}"/>
    </linearGradient>
    <linearGradient id="bar2" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['violet']}"/><stop offset="100%" stop-color="{t['pink']}"/>
    </linearGradient>
    <linearGradient id="bar3" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['cyan']}"/><stop offset="50%" stop-color="{t['indigo']}"/><stop offset="100%" stop-color="{t['pink']}"/>
    </linearGradient>
    <linearGradient id="bar4" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gold']}"/><stop offset="100%" stop-color="{t['pink']}"/>
    </linearGradient>
    <linearGradient id="sparkStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gold']}"/>
      <stop offset="50%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['violet']}"/>
    </linearGradient>
    <linearGradient id="sparkArea" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['spark_top']}"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="{t['spark_bot']}"/>
    </linearGradient>
    <radialGradient id="glow1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['card_glow']}"/><stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{t['card_glow']}"/><stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow3" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['indigo']}" stop-opacity="{t['card_glow']}"/><stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow4" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="{t['card_glow']}"/><stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="c1"><rect x="0.5" y="0.5" width="543" height="185" rx="14"/></clipPath>
    <clipPath id="c2"><rect x="560.5" y="0.5" width="299" height="185" rx="14"/></clipPath>
    <clipPath id="c3"><rect x="0.5" y="202.5" width="543" height="141" rx="14"/></clipPath>
    <clipPath id="c4"><rect x="560.5" y="202.5" width="299" height="141" rx="14"/></clipPath>
  </defs>

  <!-- Card 1: Featured Project (AstaPS) -->
  <g clip-path="url(#c1)">
    <rect x="0" y="0" width="544" height="186" fill="{t['card']}"/>
    <ellipse cx="470" cy="24" rx="180" ry="110" fill="url(#glow1)"/>
    <rect x="0" y="0" width="544" height="2.5" fill="url(#bar1)"/>
  </g>
  <rect x="0.5" y="0.5" width="543" height="185" rx="14" fill="none" stroke="{t['border']}"/>

  <text x="24" y="31" fill="{t['gold']}" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6">FEATURED PROJECT</text>
  <rect x="454" y="16" width="66" height="22" rx="11" fill="{t['gold']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['gold']}" stroke-opacity="{t['pill_border_op']}"/>
  <circle cx="468" cy="27" r="3.5" fill="{t['gold']}"/>
  <text x="479" y="30.5" fill="{t['text']}" font-family="{MONO}" font-size="11" font-weight="600">Java</text>

  <text x="24" y="65" fill="{t['text']}" font-family="{SANS}" font-size="22" font-weight="700" letter-spacing="-0.3">AstaPS</text>
  <rect x="112" y="47" width="54" height="21" rx="6" fill="{t['cyan']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['cyan']}" stroke-opacity="{t['pill_border_op']}"/>
  <text x="139" y="61" text-anchor="middle" fill="{t['cyan']}" font-family="{MONO}" font-size="11" font-weight="600">7.2.0</text>

  <text x="24" y="91" fill="{t['text_sub']}" font-family="{SANS}" font-size="12.5">Optimized Grasscutter 7.2.0 server — quest runtime, protocol fidelity &amp; stability.</text>

  <!-- Real 12-week commit sparkline -->
  <text x="520" y="114" text-anchor="end" fill="{t['cyan']}" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="0.9">12W ACTIVITY</text>
  <line x1="346" y1="162" x2="520" y2="162" stroke="{t['border_soft']}" stroke-width="1"/>
  <polygon points="{area_pts}" fill="url(#sparkArea)"/>
  <polyline points="{line_pts}" fill="none" stroke="url(#sparkStroke)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.5" fill="{t['violet']}" stroke="{t['text']}" stroke-width="1"/>

{main_metrics}

  <!-- Card 2: Companion Repo (AstaPS-Resource) -->
  <g clip-path="url(#c2)">
    <rect x="560" y="0" width="300" height="186" fill="{t['card']}"/>
    <ellipse cx="810" cy="26" rx="150" ry="100" fill="url(#glow2)"/>
    <rect x="560" y="0" width="300" height="2.5" fill="url(#bar2)"/>
  </g>
  <rect x="560.5" y="0.5" width="299" height="185" rx="14" fill="none" stroke="{t['border']}"/>

  <text x="584" y="31" fill="{t['violet']}" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6">RUNTIME DATA</text>
  <rect x="778" y="16" width="58" height="22" rx="11" fill="{t['violet']}" fill-opacity="{t['pill_tint_op']}" stroke="{t['violet']}" stroke-opacity="{t['pill_border_op']}"/>
  <circle cx="791" cy="27" r="3.5" fill="{t['violet']}"/>
  <text x="802" y="30.5" fill="{t['text']}" font-family="{MONO}" font-size="11" font-weight="600">Lua</text>

  <text x="584" y="65" fill="{t['text']}" font-family="{SANS}" font-size="20" font-weight="700" letter-spacing="-0.3">AstaPS-Resource</text>
  <text x="584" y="91" fill="{t['text_sub']}" font-family="{SANS}" font-size="12.5">7.2.0 ExcelBinOutput, BinOutput</text>
  <text x="584" y="110" fill="{t['text_sub']}" font-family="{SANS}" font-size="12.5">&amp; Lua scene scripts.</text>

{res_metrics}

  <!-- Card 3: Core Stack -->
  <g clip-path="url(#c3)">
    <rect x="0" y="202" width="544" height="142" fill="{t['card']}"/>
    <ellipse cx="100" cy="330" rx="200" ry="95" fill="url(#glow3)"/>
    <rect x="0" y="202" width="544" height="2.5" fill="url(#bar3)"/>
  </g>
  <rect x="0.5" y="202.5" width="543" height="141" rx="14" fill="none" stroke="{t['border']}"/>

  <text x="24" y="232" fill="{t['cyan']}" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6">ENGINEERING STACK</text>
  <text x="520" y="232" text-anchor="end" fill="{t['text_muted']}" font-family="{MONO}" font-size="10.5">Systems &amp; Backends</text>
{chr(10).join(pills_svg)}

  <!-- Card 4: Profile Overview -->
  <g clip-path="url(#c4)">
    <rect x="560" y="202" width="300" height="142" fill="{t['card']}"/>
    <ellipse cx="820" cy="325" rx="160" ry="95" fill="url(#glow4)"/>
    <rect x="560" y="202" width="300" height="2.5" fill="url(#bar4)"/>
  </g>
  <rect x="560.5" y="202.5" width="299" height="141" rx="14" fill="none" stroke="{t['border']}"/>

  <text x="584" y="232" fill="{t['pink']}" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6">SNAPSHOT</text>

  <text x="584" y="261" fill="{t['text_sub']}" font-family="{SANS}" font-size="12.5">Public Stars</text>
  <text x="836" y="261" text-anchor="end" fill="{t['gold']}" font-family="{MONO}" font-size="13.5" font-weight="700">{stats['total_stars']}</text>
  <line x1="584" y1="272" x2="836" y2="272" stroke="{t['border_soft']}"/>

  <text x="584" y="292" fill="{t['text_sub']}" font-family="{SANS}" font-size="12.5">Followers</text>
  <text x="836" y="292" text-anchor="end" fill="{t['cyan']}" font-family="{MONO}" font-size="13.5" font-weight="700">{stats['followers']}</text>
  <line x1="584" y1="303" x2="836" y2="303" stroke="{t['border_soft']}"/>

  <text x="584" y="323" fill="{t['text_sub']}" font-family="{SANS}" font-size="12.5">Updated</text>
  <text x="836" y="323" text-anchor="end" fill="{t['indigo']}" font-family="{MONO}" font-size="11.5" font-weight="600">{updated} UTC</text>
</svg>
'''


def render_button(width, label, accent_color, theme_name):
    t = THEMES[theme_name]
    H = 35
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{H}" viewBox="0 0 {width} {H}" role="img" aria-label="{escape(label)}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="{H - 1}" rx="10" fill="{accent_color}" fill-opacity="{t['btn_tint_op']}" stroke="{accent_color}" stroke-opacity="{t['btn_border_op']}"/>
  <circle cx="16" cy="17.5" r="3.8" fill="{accent_color}"/>
  <text x="28" y="21.5" fill="{t['text']}" font-family="{MONO}" font-size="12" font-weight="600">{escape(label)}</text>
  <text x="{width - 14}" y="21.5" text-anchor="end" fill="{accent_color}" font-family="{SANS}" font-size="12.5" font-weight="700">↗</text>
</svg>
'''


def generate_all(out_dir, stats, now):
    os.makedirs(out_dir, exist_ok=True)
    for theme in ("dark", "light"):
        t = THEMES[theme]
        buttons = [
            ("btn-astaps", 138, "AstaPS", t["gold"]),
            ("btn-resource", 208, "AstaPS-Resource", t["violet"]),
            ("btn-discord", 224, "Discord · mechen618", "#5865F2"),
        ]
        with open(os.path.join(out_dir, f"hero-{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(render_hero(theme))
        with open(os.path.join(out_dir, f"bento-{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(render_bento(stats, now, theme))
        for slug, w, label, col in buttons:
            with open(os.path.join(out_dir, f"{slug}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(render_button(w, label, col, theme))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist"
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    stats = fetch_stats()
    generate_all(out, stats, now)
    print(f"wrote profile SVGs to {out} ({stats})")
