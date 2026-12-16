#!/usr/bin/env python3
"""
Auto-updates tuanha-98's four-card Bento GitHub Profile README & SVGs.

Daily rotation in Vietnam time (UTC+7):
  - 06:00 - 17:59 : qionghua (Daylight · Celestial Jade & Moonlight)
  - 18:00 - 21:59 : zilan    (Twilight · Orchid Purple & Peach Blossom)
  - 22:00 - 05:59 : xuanye   (Midnight · Obsidian Indigo, Gold & Crimson)

Every theme ships full dark-mode (primary, matching GitHub Dark) and light-mode
fallback SVGs so the active theme rotates smoothly throughout the day.
"""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import heapq
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
USERNAME = os.environ.get("GH_USERNAME", "tuanha-98")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
THEME_OVERRIDE = os.environ.get("THEME_OVERRIDE", "").strip().lower()
FORCE_UPDATE = os.environ.get("FORCE_UPDATE", "").strip().lower() in {"1", "true", "yes"}

THEMES: dict[str, dict[str, Any]] = {
    "qionghua": {
        "id": "qionghua",
        "badge_hex": "0F766E",
        "swatches": ["#134e4a", "#2dd4bf", "#7dd3fc", "#fef08a"],
        "dark": {
            "term_bg": "#09151a",
            "term_header": "#0d1f26",
            "card_bg": "#0f1c22",
            "tile_bg": "#0a1419",
            "border": "#2dd4bf",
            "border_op": "0.34",
            "card_border": "#2dd4bf",
            "card_border_op": "0.24",
            "divider": "#94a3b8",
            "divider_op": "0.18",
            "fg": "#ecfeff",
            "muted": "#8eb2b8",
            "primary": "#2dd4bf",
            "secondary": "#7dd3fc",
            "gold": "#fef08a",
            "pill_bg": "#112b30",
            "lang_colors": ["#2dd4bf", "#38bdf8", "#a7f3d0", "#94a3b8"],
            "grid": ["#162229", "#134e4a", "#0f766e", "#14b8a6", "#5eead4"],
            "snake_body": "#ff9f1c",
            "snake_head": "#ff4d4f",
        },
        "light": {
            "term_bg": "#0b1a20",
            "term_header": "#10232b",
            "card_bg": "#f5fdfc",
            "tile_bg": "#ffffff",
            "border": "#0f766e",
            "border_op": "0.40",
            "card_border": "#0f766e",
            "card_border_op": "0.22",
            "divider": "#0f766e",
            "divider_op": "0.15",
            "fg": "#0f292e",
            "muted": "#527176",
            "term_fg": "#e6f6f3",
            "term_muted": "#8eb2b8",
            "term_primary": "#2dd4bf",
            "term_secondary": "#7dd3fc",
            "term_divider": "#94a3b8",
            "primary": "#0f766e",
            "secondary": "#0284c7",
            "gold": "#fef08a",
            "pill_bg": "#dff6f2",
            "lang_colors": ["#0f766e", "#0284c7", "#14b8a6", "#64748b"],
            "grid": ["#e6f2f0", "#99f6e4", "#2dd4bf", "#0d9488", "#0f766e"],
            "snake_body": "#d97706",
            "snake_head": "#dc2626",
        },
    },
    "zilan": {
        "id": "zilan",
        "badge_hex": "7E22CE",
        "swatches": ["#2e1065", "#c084fc", "#f472b6", "#fde68a"],
        "dark": {
            "term_bg": "#110d1f",
            "term_header": "#19132d",
            "card_bg": "#171326",
            "tile_bg": "#110d1e",
            "border": "#c084fc",
            "border_op": "0.34",
            "card_border": "#c084fc",
            "card_border_op": "0.24",
            "divider": "#a78bfa",
            "divider_op": "0.18",
            "fg": "#f5f0ff",
            "muted": "#a799c4",
            "primary": "#c084fc",
            "secondary": "#f472b6",
            "gold": "#fde68a",
            "pill_bg": "#271c42",
            "lang_colors": ["#c084fc", "#f472b6", "#fbbf24", "#94a3b8"],
            "grid": ["#1d1830", "#3b0764", "#6b21a8", "#a855f7", "#f472b6"],
            "snake_body": "#facc15",
            "snake_head": "#fb923c",
        },
        "light": {
            "term_bg": "#150f26",
            "term_header": "#1d1533",
            "card_bg": "#fcf8ff",
            "tile_bg": "#ffffff",
            "border": "#7e22ce",
            "border_op": "0.40",
            "card_border": "#7e22ce",
            "card_border_op": "0.22",
            "divider": "#7e22ce",
            "divider_op": "0.14",
            "fg": "#24113b",
            "muted": "#6a5585",
            "term_fg": "#f3ebff",
            "term_muted": "#a99ac7",
            "term_primary": "#c084fc",
            "term_secondary": "#f472b6",
            "term_divider": "#94a3b8",
            "primary": "#7e22ce",
            "secondary": "#db2777",
            "gold": "#fde68a",
            "pill_bg": "#f3e8ff",
            "lang_colors": ["#7e22ce", "#db2777", "#d97706", "#64748b"],
            "grid": ["#f1e8fa", "#e9d5ff", "#c084fc", "#9333ea", "#db2777"],
            "snake_body": "#ca8a04",
            "snake_head": "#ea580c",
        },
    },
    "xuanye": {
        "id": "xuanye",
        "badge_hex": "B45309",
        "swatches": ["#0f172a", "#eab308", "#dc2626", "#fef3c7"],
        "dark": {
            "term_bg": "#0b0f1a",
            "term_header": "#101524",
            "card_bg": "#121622",
            "tile_bg": "#0d111b",
            "border": "#eab308",
            "border_op": "0.34",
            "card_border": "#eab308",
            "card_border_op": "0.24",
            "divider": "#94a3b8",
            "divider_op": "0.18",
            "fg": "#f1f5f9",
            "muted": "#8b949e",
            "primary": "#eab308",
            "secondary": "#f87171",
            "gold": "#fde68a",
            "pill_bg": "#251c12",
            "lang_colors": ["#eab308", "#f87171", "#fb923c", "#94a3b8"],
            "grid": ["#19202e", "#451a03", "#9a3412", "#d97706", "#facc15"],
            "snake_body": "#22d3ee",
            "snake_head": "#3b82f6",
        },
        "light": {
            "term_bg": "#0e1320",
            "term_header": "#151c2e",
            "card_bg": "#fffdf7",
            "tile_bg": "#ffffff",
            "border": "#b45309",
            "border_op": "0.40",
            "card_border": "#b45309",
            "card_border_op": "0.22",
            "divider": "#b45309",
            "divider_op": "0.15",
            "fg": "#1e1b18",
            "muted": "#6b6257",
            "term_fg": "#f5efe6",
            "term_muted": "#9aa3b8",
            "term_primary": "#eab308",
            "term_secondary": "#f87171",
            "term_divider": "#94a3b8",
            "primary": "#b45309",
            "secondary": "#be123c",
            "gold": "#fde68a",
            "pill_bg": "#fef3c7",
            "lang_colors": ["#b45309", "#be123c", "#d97706", "#64748b"],
            "grid": ["#f3efe6", "#fde68a", "#f59e0b", "#d97706", "#b91c1c"],
            "snake_body": "#0891b2",
            "snake_head": "#1d4ed8",
        },
    },
}

BENTO_SKILLS = [
    ("solidity", "Solidity"),
    ("typescript", "TypeScript"),
    ("go", "Go"),
    ("rust", "Rust"),
    ("foundry", "Foundry"),
    ("ethereum", "Ethereum"),
    ("docker", "Docker"),
    ("git", "Git"),
    ("mongodb", "MongoDB"),
    ("nodejs", "Node.js"),
    ("subgraph", "Subgraph"),
    ("grpc", "gRPC"),
]

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

GRID_COLS = 16
GRID_ROWS = 7


def get_vn_now() -> dt.datetime:
    vn = dt.timezone(dt.timedelta(hours=7))
    return dt.datetime.now(dt.timezone.utc).astimezone(vn)


def pick_theme(now_vn: dt.datetime) -> dict[str, Any]:
    if THEME_OVERRIDE in THEMES:
        return THEMES[THEME_OVERRIDE]
    hour = now_vn.hour
    if 6 <= hour < 18:
        return THEMES["qionghua"]
    if 18 <= hour < 22:
        return THEMES["zilan"]
    return THEMES["xuanye"]


def fetch_github_stats(username: str, token: str) -> dict[str, Any]:
    """Fetch live public GitHub metrics and recent contribution calendar via GraphQL."""
    # Never publish another user's sample figures when GraphQL is unavailable.
    fallback = {
        "contributions": None,
        "public_repos": None,
        "prs": None,
        "years": None,
        "languages": [],
        "weeks": [[0] * GRID_ROWS for _ in range(GRID_COLS)],
        "weekly_counts": None,
    }

    state_file = ROOT / "assets" / ".profile-state.json"
    if state_file.exists():
        try:
            saved = json.loads(state_file.read_text(encoding="utf-8"))
            if saved.get("contributions") is not None:
                fallback = {key: saved.get(key, default) for key, default in fallback.items()}
        except (OSError, ValueError, KeyError, TypeError):
            pass

    if not token:
        return fallback

    query = """
    query($login: String!) {
      user(login: $login) {
        createdAt
        allPublicRepos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
          totalCount
        }
        repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
          nodes {
            name
            languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionLevel
                contributionCount
              }
            }
          }
          totalPullRequestContributions
        }
      }
    }
    """

    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "tuanha-98-profile-updater",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        user = data.get("data", {}).get("user")
        if not user:
            return fallback

        created_year = int(user["createdAt"][:4])
        years = max(1, get_vn_now().year - created_year)
        public_repos = int(user["allPublicRepos"]["totalCount"])

        lang_bytes: dict[str, int] = {}
        ignored_langs = {"HTML", "CSS", "SCSS", "Makefile", "Shell", "Jupyter Notebook", "TeX"}
        ignored_repos = {"tuanha-98"}
        for repo in user["repositories"]["nodes"]:
            if repo.get("name") in ignored_repos:
                continue
            for edge in repo["languages"]["edges"]:
                lname = edge["node"]["name"]
                if lname in ignored_langs:
                    continue
                lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])

        total_bytes = sum(lang_bytes.values())
        if total_bytes > 0:
            ranked = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
            top3 = ranked[:3]
            other_bytes = sum(v for _, v in ranked[3:])
            langs = [(k, round(v * 100.0 / total_bytes, 1)) for k, v in top3]
            if other_bytes > 0:
                rem = round(max(0.1, 100.0 - sum(pct for _, pct in langs)), 1)
                langs.append(("Other", rem))
        else:
            langs = []

        cc = user["contributionsCollection"]
        cal = cc["contributionCalendar"]
        contributions = int(cal["totalContributions"])
        prs = int(cc["totalPullRequestContributions"])

        raw_weeks = cal.get("weeks", [])
        weeks: list[list[int]] = []
        weekly_counts: list[int] = []
        for wk in raw_weeks[-GRID_COLS:]:
            raw_days = wk.get("contributionDays", [])
            days = [LEVEL_MAP.get(d["contributionLevel"], 0) for d in raw_days]
            weekly_counts.append(sum(int(d["contributionCount"]) for d in raw_days))
            while len(days) < GRID_ROWS:
                days.append(0)
            weeks.append(days[:GRID_ROWS])
        while len(weeks) < GRID_COLS:
            weeks.insert(0, [0] * GRID_ROWS)
            weekly_counts.insert(0, 0)

        return {
            "contributions": contributions,
            "public_repos": public_repos,
            "prs": prs,
            "years": years,
            "languages": langs,
            "weeks": weeks,
            "weekly_counts": weekly_counts,
        }
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
        return fallback


def render_bento_top_svg(
    theme: dict[str, Any],
    mode: str,
    stats: dict[str, Any],
    now_vn: dt.datetime,
) -> str:
    """Render the terminal and profile charts."""
    p = theme[mode]
    swatches = theme["swatches"]
    langs = stats["languages"]
    lang_colors = p["lang_colors"]
    stat_value = lambda key: f"{stats[key]:,}" if stats[key] is not None else "—"
    tenure_value = f"{stats['years']}+ yrs" if stats["years"] is not None else "—"

    t_fg = p.get("term_fg", p["fg"])
    t_muted = p.get("term_muted", p["muted"])
    t_pri = p.get("term_primary", p["primary"])
    t_sec = p.get("term_secondary", p["secondary"])
    t_gold = p["gold"]
    t_div = p.get("term_divider", p["divider"])

    swatch_svg = []
    for idx, col_hex in enumerate(swatches):
        sx = 28 + idx * 26
        swatch_svg.append(
            f'<rect x="{sx}" y="294" width="20" height="11" rx="2.5" fill="{col_hex}" stroke="{t_div}" stroke-opacity="0.25" stroke-width="0.6"/>'
        )

    # Use exact weekly counts when available. Cached pre-upgrade data falls back
    # to summed GitHub intensity levels and is labelled accordingly.
    counts = stats.get("weekly_counts")
    exact_counts = isinstance(counts, list) and len(counts) == GRID_COLS
    activity = counts if exact_counts else [sum(week) for week in stats["weeks"]]
    trend_label = "Contributions / week" if exact_counts else "Activity intensity / week"
    peak_activity = max(1, *activity)
    chart_x, chart_y, chart_w, chart_h = 630.0, 126.0, 340.0, 79.0
    chart_points = [
        (chart_x + i * chart_w / (len(activity) - 1),
         chart_y + chart_h * (1 - value / peak_activity))
        for i, value in enumerate(activity)
    ]
    chart_line = " ".join(f"{x:.1f},{y:.1f}" for x, y in chart_points)
    chart_area = (
        f"M{chart_x:.1f},{chart_y + chart_h:.1f} "
        + " ".join(f"L{x:.1f},{y:.1f}" for x, y in chart_points)
        + f" L{chart_x + chart_w:.1f},{chart_y + chart_h:.1f} Z"
    )
    last_x, last_y = chart_points[-1]

    # A donut makes each language's share readable without a row of stat tiles.
    donut_x, donut_y, donut_r = 672.0, 293.0, 28.0
    circumference = 2 * 3.141592653589793 * donut_r
    language_arcs = []
    language_legend = []
    offset = 0.0
    total_pct = sum(pct for _, pct in langs) or 100.0
    for idx, (name, pct) in enumerate(langs[:4]):
        fraction = pct / total_pct
        color = lang_colors[idx % len(lang_colors)]
        arc_len = max(0.2, fraction * circumference - 1.8)
        language_arcs.append(
            f'<circle cx="{donut_x}" cy="{donut_y}" r="{donut_r}" fill="none" stroke="{color}" stroke-width="11" '
            f'stroke-dasharray="{arc_len:.2f} {circumference - arc_len:.2f}" stroke-dashoffset="{-offset:.2f}"/>'
        )
        offset += fraction * circumference
        label_y = 268 + idx * 19
        language_legend.append(
            f'<circle cx="744" cy="{label_y - 3.5}" r="3.5" fill="{color}"/>'
            f'<text x="755" y="{label_y}" class="sans fg" font-size="10.5">{html.escape(name)}</text>'
            f'<text x="970" y="{label_y}" text-anchor="end" class="mono muted" font-size="10.5">{pct:.0f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="611" viewBox="0 0 1000 382" role="img" aria-label="Tuanha-98 Terminal and Profile Activity and Language Charts">
  <defs>
    <linearGradient id="termLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t_gold}" stop-opacity="0.9"/>
      <stop offset="55%" stop-color="{t_pri}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t_sec}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="activityFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{p["primary"]}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{p["primary"]}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; }}
      .fg {{ fill: {p["fg"]}; }}
      .muted {{ fill: {p["muted"]}; }}
      .pri {{ fill: {p["primary"]}; }}
      .sec {{ fill: {p["secondary"]}; }}
      .tfg {{ fill: {t_fg}; }}
      .tmuted {{ fill: {t_muted}; }}
      .tpri {{ fill: {t_pri}; }}
      .tsec {{ fill: {t_sec}; }}
      .tgold {{ fill: {t_gold}; }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    </style>
  </defs>

  <g transform="translate(0, 12)">
  <!-- ==================== LEFT BENTO CARD: TALLER NEOFETCH TERMINAL (x=1..585, h=368) ==================== -->
  <rect x="1" y="1" width="584" height="368" rx="13" fill="{p["term_bg"]}" stroke="{p["border"]}" stroke-opacity="{p["border_op"]}" stroke-width="1"/>
  <path d="M14 1.5 H572 A12.5 12.5 0 0 1 584.5 14 V42 H1.5 V14 A12.5 12.5 0 0 1 14 1.5 Z" fill="{p["term_header"]}"/>
  <line x1="1" y1="42" x2="585" y2="42" stroke="{t_div}" stroke-opacity="0.14" stroke-width="1"/>

  <circle cx="24" cy="22" r="5.5" fill="#fb7185"/>
  <circle cx="43" cy="22" r="5.5" fill="#fbbf24"/>
  <circle cx="62" cy="22" r="5.5" fill="#34d399"/>
  <text x="82" y="26.5" class="mono tpri" font-size="13" font-weight="600">tuanha-98@web3:~</text>
  <text x="562" y="26.5" text-anchor="end" class="mono tsec" font-size="11.5" font-weight="600">AUTO-SYNC · SVG</text>

  <text x="28" y="74" class="mono" font-size="13">
    <tspan class="tsec" font-weight="700">&#10095;</tspan>
    <tspan class="tpri" font-weight="600"> neofetch</tspan>
    <tspan class="tmuted"> --user tuanha-98</tspan>
  </text>

  <text x="28" y="102" class="mono tgold" font-size="13.5" font-weight="700">tuanha-98 // Blockchain &amp; Backend Engineer</text>
  <rect x="28" y="113" width="532" height="1.2" fill="url(#termLine)"/>

  <text x="28" y="144" class="mono tpri" font-size="13" font-weight="600">Focus</text>
  <text x="148" y="144" class="mono tpri" font-size="13" font-weight="600">:</text>
  <text x="163" y="144" class="mono tfg" font-size="13">EVM Protocols · DeFi · Algorithms · Optimization</text>

  <text x="28" y="174" class="mono tpri" font-size="13" font-weight="600">Stack</text>
  <text x="148" y="174" class="mono tpri" font-size="13" font-weight="600">:</text>
  <text x="163" y="174" class="mono tfg" font-size="13">Solidity · Go · Rust · TypeScript</text>

  <text x="28" y="204" class="mono tpri" font-size="13" font-weight="600">Explore</text>
  <text x="148" y="204" class="mono tpri" font-size="13" font-weight="600">:</text>
  <text x="163" y="204" class="mono tfg" font-size="13">Backend Systems · Software Architecture</text>

  <text x="28" y="234" class="mono tpri" font-size="13" font-weight="600">Build</text>
  <text x="148" y="234" class="mono tpri" font-size="13" font-weight="600">:</text>
  <text x="163" y="234" class="mono tfg" font-size="13">DeFi Aggregator · Token Validator</text>

  <text x="28" y="264" class="mono tpri" font-size="13" font-weight="600">Location</text>
  <text x="148" y="264" class="mono tpri" font-size="13" font-weight="600">:</text>
  <text x="163" y="264" class="mono tfg" font-size="13">Vietnam · UTC+7</text>

  {"".join(swatch_svg)}
  <text x="142" y="304" class="mono tmuted" font-size="12">Fueled by coffee and questionable commits</text>

  <text x="28" y="342" class="mono" font-size="13">
    <tspan class="tsec" font-weight="700">&#10095;</tspan>
    <tspan class="tmuted"> ls ~/projects/</tspan>
  </text>
  <rect x="166" y="329" width="8" height="15.5" rx="1.5" fill="{t_pri}" class="cursor"/>

  <!-- ==================== RIGHT BENTO CARD: PROFILE CHARTS (x=603..999, h=368) ==================== -->
  <rect x="603" y="1" width="396" height="368" rx="13" fill="{p["card_bg"]}" stroke="{p["card_border"]}" stroke-opacity="{p["card_border_op"]}" stroke-width="1"/>

  <text x="630" y="36" class="sans pri" font-size="13.5" font-weight="700">&#10022; PROFILE</text>

  <!-- Contribution line chart: annual total and 16-week trend -->
  <text x="630" y="64" class="sans muted" font-size="11.5">Contributions · 1Y</text>
  <text x="630" y="100" class="mono fg" font-size="29" font-weight="700">{stat_value("contributions")}</text>
  <text x="970" y="64" text-anchor="end" class="mono muted" font-size="10.5">16-WEEK TREND</text>
  <text x="970" y="100" text-anchor="end" class="sans muted" font-size="10.5">{trend_label}</text>
  <line x1="630" y1="126" x2="970" y2="126" stroke="{p["divider"]}" stroke-opacity="0.16" stroke-width="1"/>
  <line x1="630" y1="165.5" x2="970" y2="165.5" stroke="{p["divider"]}" stroke-opacity="0.16" stroke-width="1"/>
  <line x1="630" y1="205" x2="970" y2="205" stroke="{p["divider"]}" stroke-opacity="0.22" stroke-width="1"/>
  <path d="{chart_area}" fill="url(#activityFill)"/>
  <polyline points="{chart_line}" fill="none" stroke="{p["primary"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.6" fill="{p["primary"]}" stroke="{p["card_bg"]}" stroke-width="1.3"/>
  <text x="630" y="221" class="mono muted" font-size="9.5">Older</text>
  <text x="970" y="221" text-anchor="end" class="mono muted" font-size="9.5">Recent</text>

  <!-- Language share donut with direct legend -->
  <line x1="630" y1="235" x2="970" y2="235" stroke="{p["divider"]}" stroke-opacity="{p["divider_op"]}" stroke-width="1"/>
  <text x="630" y="252" class="sans muted" font-size="11.5">Language share</text>
  <g transform="rotate(-90 {donut_x} {donut_y})">
    <circle cx="{donut_x}" cy="{donut_y}" r="{donut_r}" fill="none" stroke="{p["divider"]}" stroke-opacity="0.2" stroke-width="11"/>
    {"".join(language_arcs)}
  </g>
  <text x="{donut_x}" y="{donut_y + 3:.1f}" text-anchor="middle" class="mono pri" font-size="9.5" font-weight="700">CODE</text>
  {"".join(language_legend)}
  <line x1="630" y1="339" x2="970" y2="339" stroke="{p["divider"]}" stroke-opacity="{p["divider_op"]}" stroke-width="1"/>
  <text x="630" y="356" class="mono muted" font-size="10.5">{stat_value("public_repos")} repos · {stat_value("prs")} PRs · {tenure_value} on GitHub</text>
  </g>
</svg>
'''


def build_snake_loop(weeks: list[list[int]], cols: int = GRID_COLS, rows: int = GRID_ROWS) -> list[tuple[int, int]]:
    """Plan a cyclic game-safe route, preferring low-intensity cells."""
    start = (0, 0)
    body = tuple((0, r) for r in range(7))
    path = [start]
    remaining = {(c, r): weeks[c][r] for c in range(cols) for r in range(rows) if weeks[c][r] > 0}
    remaining.pop(start, None)

    def safe_wrap(candidate: tuple[tuple[int, int], ...]) -> bool:
        trail = candidate
        for next_cell in path[1:7]:
            if next_cell in trail[:-1]:
                return False
            trail = (next_cell,) + trail[:-1]
        return True

    def route_to(target: tuple[int, int], forbidden: set[tuple[int, int]], close: bool = False) -> list[tuple[int, int]] | None:
        queue = [(0, 0, body)]
        best = {body: 0}
        previous: dict[tuple[tuple[int, int], ...], tuple[tuple[int, int], ...]] = {}
        serial = 0
        while queue and len(best) < 80000:
            _, dist, state = heapq.heappop(queue)
            if dist != best[state]:
                continue
            head = state[0]
            if dist and head == target and (not close or safe_wrap(state)):
                steps = []
                while state != body:
                    steps.append(state[0])
                    state = previous[state]
                return steps[::-1]
            for dc, dr in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                nxt = (head[0] + dc, head[1] + dr)
                if not (0 <= nxt[0] < cols and 0 <= nxt[1] < rows):
                    continue
                if nxt in state[:-1] or nxt in forbidden:
                    continue
                new_state = (nxt,) + state[:-1]
                new_dist = dist + 1
                if new_dist >= best.get(new_state, 10**9):
                    continue
                best[new_state] = new_dist
                previous[new_state] = state
                serial += 1
                heuristic = abs(nxt[0] - target[0]) + abs(nxt[1] - target[1])
                heapq.heappush(queue, (new_dist + heuristic, new_dist, new_state))
        return None

    while remaining:
        level = min(remaining.values())
        targets = sorted((cell for cell, value in remaining.items() if value == level),
                         key=lambda cell: abs(cell[0] - body[0][0]) + abs(cell[1] - body[0][1]))
        blocked = {cell for cell, value in remaining.items() if value > level}
        route = None
        for target in targets:
            route = route_to(target, blocked)
            if route is not None:
                break
        if route is None:
            # Sparse contribution cells can occasionally seal off a lower level.
            for target in targets:
                route = route_to(target, set())
                if route is not None:
                    break
        if route is None:
            break
        for cell in route:
            body = (cell,) + body[:-1]
            path.append(cell)
            remaining.pop(cell, None)

    closing = route_to(start, set(), close=True)
    if closing:
        path.extend(closing)
        path.pop()  # Last step returns to the first frame of the loop.

    uneaten = {(c, r): weeks[c][r] for c in range(cols) for r in range(rows) if weeks[c][r] > 0}
    for cell in path:
        uneaten.pop(cell, None)
    cyclic = closing is not None and all(
        abs(path[i][0] - path[(i + 1) % len(path)][0])
        + abs(path[i][1] - path[(i + 1) % len(path)][1]) == 1
        and len({path[(i - j) % len(path)] for j in range(7)}) == 7
        for i in range(len(path))
    )
    if cyclic and not uneaten:
        return path

    # A single Hamiltonian lap is a safe fallback for dense contribution grids.
    cycle = [(0, r) for r in range(rows)]
    for c in range(1, cols):
        cycle.extend((c, r) for r in (range(rows - 1, 0, -1) if c % 2 else range(1, rows)))
    cycle.append((cols - 1, 0))
    cycle.extend((c, 0) for c in range(cols - 2, 0, -1))
    return cycle


def render_bento_bottom_svg(
    theme: dict[str, Any],
    mode: str,
    stats: dict[str, Any],
    now_vn: dt.datetime,
) -> str:
    """Render the tech stack and a 16-week contribution snake."""
    p = theme[mode]
    grid_palette = p["grid"]
    weeks = stats["weeks"]
    sync_stamp = now_vn.strftime("%Y-%m-%d %H:%M UTC+7")

    icons_dir = ROOT / "assets" / "icons"
    icon_sizes = {
        "go": 54,
        "foundry": 44,
    }
    tiles_svg = []
    for idx, (slug, label) in enumerate(BENTO_SKILLS):
        col = idx % 4
        row = idx // 4
        tx = 24 + col * 94
        ty = 56 + row * 94
        extension = "png" if slug == "foundry" else "svg"
        icon_bytes = (icons_dir / f"{slug}.{extension}").read_bytes()
        mime = "image/png" if extension == "png" else "image/svg+xml"
        b64_uri = f"data:{mime};base64," + base64.b64encode(icon_bytes).decode("ascii")
        isz = icon_sizes.get(slug, 38)
        ix = tx + (84 - isz) / 2.0
        iy = ty + 32.0 - isz / 2.0
        icon_backing = (
            f'<rect x="{ix - 2:.1f}" y="{iy - 2:.1f}" width="{isz + 4}" height="{isz + 4}" rx="8" fill="#ffffff"/>'
            if slug in {"solidity", "rust", "foundry"} else ""
        )
        tiles_svg.append(
            f'<rect x="{tx}" y="{ty}" width="84" height="84" rx="11" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-opacity="{p["divider_op"]}" stroke-width="1"/>'
            f'{icon_backing}'
            f'<image href="{b64_uri}" x="{ix:.1f}" y="{iy:.1f}" width="{isz}" height="{isz}"/>'
            f'<text x="{tx + 42}" y="{ty + 71}" text-anchor="middle" class="sans muted" font-size="11">{html.escape(label)}</text>'
        )

    gx0 = 485.0
    gy0 = 76.0
    pitch_x = 29.2
    pitch_y = 29.2
    cell_w = 24.0
    cell_h = 24.0

    path = build_snake_loop(weeks, GRID_COLS, GRID_ROWS)
    n_steps = max(1, len(path))
    duration_s = max(10.0, round(n_steps * 0.24, 2))

    eaten_at: dict[tuple[int, int], int] = {}
    uneaten = {(c, r): weeks[c][r] for c in range(GRID_COLS) for r in range(GRID_ROWS) if weeks[c][r] > 0}
    for step_idx, coord in enumerate(path):
        if coord in uneaten:
            eaten_at[coord] = step_idx
            del uneaten[coord]

    # Keep the lock on the next uneaten contribution cell. A cell at step zero
    # is already under the head when the loop starts, so target the next one.
    upcoming_hits = sorted(
        ((coord, step) for coord, step in eaten_at.items() if step > 0),
        key=lambda item: item[1],
    )
    target_css = ""
    target_svg = ""
    if upcoming_hits:
        first_c, first_r = upcoming_hits[0][0]
        first_x = gx0 + first_c * pitch_x
        first_y = gy0 + first_r * pitch_y
        target_frames = [
            f"0%{{transform:translate({first_x:.1f}px,{first_y:.1f}px);opacity:1}}"
        ]
        for hit_index, (_, step) in enumerate(upcoming_hits):
            next_coord = upcoming_hits[min(hit_index + 1, len(upcoming_hits) - 1)][0]
            next_x = gx0 + next_coord[0] * pitch_x
            next_y = gy0 + next_coord[1] * pitch_y
            opacity = 1 if hit_index + 1 < len(upcoming_hits) else 0
            target_frames.append(
                f"{step / n_steps * 100:.5f}%{{transform:translate({next_x:.1f}px,{next_y:.1f}px);opacity:{opacity}}}"
            )
        target_frames.append(
            f"100%{{transform:translate({next_x:.1f}px,{next_y:.1f}px);opacity:0}}"
        )
        target_css = (
            f".target-lock{{animation:targetTrack {duration_s}s steps(1,end) infinite;}}"
            f"@keyframes targetTrack{{{''.join(target_frames)}}}"
            ".target-pulse{animation:targetPulse .8s ease-in-out infinite alternate;}"
            "@keyframes targetPulse{from{opacity:.58}to{opacity:1}}"
        )
        brackets = "M-2 6V-2H6 M18 -2H26V6 M26 18V26H18 M6 26H-2V18"
        target_svg = (
            '<g class="target-lock">'
            '<g class="target-pulse">'
            f'<path d="{brackets}" fill="none" stroke="#0b1020" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{brackets}" fill="none" stroke="{p["gold"]}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
            '</g></g>'
        )

    eat_css_rules: list[str] = []
    cells_svg: list[str] = []
    score_css_rules: list[str] = []
    score_svg: list[str] = []
    empty_fill = grid_palette[0]
    for c in range(GRID_COLS):
        for r in range(GRID_ROWS):
            x = gx0 + c * pitch_x
            y = gy0 + r * pitch_y
            lvl = weeks[c][r] if c < len(weeks) and r < len(weeks[c]) else 0
            fill = grid_palette[lvl]
            cls = ""
            if lvl > 0 and (c, r) in eaten_at:
                step = eaten_at[(c, r)]
                t_hit = (step / n_steps) * 100.0
                cname = f"ce_{c}_{r}"
                cls = f' class="{cname}"'
                t_eat = min(99.99, t_hit + 0.05)
                kf_body = (
                    f"0%,{t_hit:.2f}%{{fill:{fill};}}"
                    f"{t_eat:.2f}%,100%{{fill:{empty_fill};}}"
                )
                eat_css_rules.append(
                    f".{cname}{{animation:k_{cname} {duration_s}s linear infinite;}}"
                    f"@keyframes k_{cname}{{{kf_body}}}"
                )
                score_name = f"score_{c}_{r}"
                popup_start = (t_hit / 100.0) * duration_s
                t_mid = min(99.98, (popup_start + 0.22) / duration_s * 100.0)
                t_end = min(99.99, (popup_start + 0.72) / duration_s * 100.0)
                hidden_frame = "opacity:0;transform:translateY(0px) scale(.65)"
                frames = []
                if step > 0:
                    frames.append(f"0%,{max(0.0, t_hit - 0.005):.5f}%{{{hidden_frame}}}")
                frames.extend([
                    f"{t_hit:.5f}%{{opacity:1;transform:translateY(0px) scale(.8)}}",
                    f"{t_mid:.5f}%{{opacity:1;transform:translateY(-8px) scale(1.12)}}",
                    f"{t_end:.5f}%,100%{{opacity:0;transform:translateY(-23px) scale(1)}}",
                ])
                score_css_rules.append(
                    f".{score_name}{{animation:pop_{score_name} {duration_s}s linear infinite;}}"
                    f"@keyframes pop_{score_name}{{{''.join(frames)}}}"
                )
                score_svg.append(
                    f'<g transform="translate({x + cell_w / 2:.1f},{y + cell_h / 2:.1f})">'
                    f'<g class="{score_name}">'
                    f'<path d="M-15 -10l-3 -3 M15 -10l3 -3 M-17 7l-3 2 M17 7l3 2" fill="none" stroke="{p["gold"]}" stroke-width="1.8" stroke-linecap="round"/>'
                    f'<text x="0" y="4" text-anchor="middle" class="mono" font-size="14" font-weight="800" fill="{p["gold"]}" stroke="{p["card_bg"]}" stroke-width="2.8" paint-order="stroke fill">+1</text>'
                    '</g></g>'
                )
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_w}" height="{cell_h}" rx="5" fill="{fill}"{cls}/>'
            )

    snake_len = 7
    snake_css_rules: list[str] = []
    snake_svg: list[str] = []

    kf_frames = []
    for i, (c, r) in enumerate(path):
        pct = (i / n_steps) * 100.0
        tx = gx0 + c * pitch_x
        ty = gy0 + r * pitch_y
        kf_frames.append(f"{pct:.5f}%{{transform:translate({tx:.1f}px,{ty:.1f}px)}}")
    c0, r0 = path[0]
    kf_frames.append(f"100%{{transform:translate({gx0 + c0 * pitch_x:.1f}px,{gy0 + r0 * pitch_y:.1f}px)}}")
    snake_css_rules.append(f"@keyframes snakeMove{{{''.join(kf_frames)}}}")

    step_time = duration_s / n_steps
    for seg in range(snake_len - 1, -1, -1):
        delay = -(duration_s - seg * step_time)
        init_c, init_r = path[(-seg) % n_steps]
        init_x = gx0 + init_c * pitch_x
        init_y = gy0 + init_r * pitch_y
        snake_css_rules.append(
            f".s{seg}{{animation:snakeMove {duration_s}s linear {delay:.5f}s infinite;}}"
        )
        if seg == 0:
            snake_svg.append(
                f'<g class="s0" transform="translate({init_x:.1f},{init_y:.1f})">'
                f'<rect x="0" y="0" width="{cell_w}" height="{cell_h}" rx="5.5" fill="{p["snake_head"]}" stroke="#0b1020" stroke-width="1.5"/>'
                f'<circle cx="8.6" cy="7.2" r="2.0" fill="#ffffff"/>'
                f'<circle cx="15.4" cy="7.2" r="2.0" fill="#ffffff"/>'
                f'</g>'
            )
        else:
            inset_x = inset_y = min(3.0, seg * 0.44)
            sw = cell_w - inset_x * 2
            sh = cell_h - inset_y * 2
            opacity = max(0.68, 0.98 - seg * 0.05)
            fill = p["snake_body"]
            snake_svg.append(
                f'<g class="s{seg}" transform="translate({init_x:.1f},{init_y:.1f})">'
                f'<rect x="{inset_x:.2f}" y="{inset_y:.2f}" width="{sw:.2f}" height="{sh:.2f}" rx="4.5" fill="{fill}" stroke="#0b1020" stroke-width="1.2" opacity="{opacity:.2f}"/>'
                f'</g>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="579" viewBox="0 0 1000 362" role="img" aria-label="Tuanha-98 Tech Stack &amp; Animated Contribution Snake Bento">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; }}
      .fg {{ fill: {p["fg"]}; }}
      .muted {{ fill: {p["muted"]}; }}
      .pri {{ fill: {p["primary"]}; }}
      .sec {{ fill: {p["secondary"]}; }}
      {"".join(eat_css_rules)}
      {target_css}
      {"".join(score_css_rules)}
      {"".join(snake_css_rules)}
    </style>
  </defs>

  <g transform="translate(0, 12)">
  <!-- ==================== LEFT BENTO CARD: TECH STACK (x=1..415) ==================== -->
  <rect x="1" y="1" width="414" height="348" rx="13" fill="{p["card_bg"]}" stroke="{p["card_border"]}" stroke-opacity="{p["card_border_op"]}" stroke-width="1"/>
  <text x="24" y="34" class="sans pri" font-size="13" font-weight="700">&#10022; TECH STACK</text>
  {"".join(tiles_svg)}

  <!-- ==================== RIGHT BENTO CARD: CONTRIBUTION SNAKE (x=433..999) ==================== -->
  <rect x="433" y="1" width="566" height="348" rx="13" fill="{p["card_bg"]}" stroke="{p["card_border"]}" stroke-opacity="{p["card_border_op"]}" stroke-width="1"/>
  <text x="464" y="34" class="sans sec" font-size="13" font-weight="700">&#10022; CONTRIBUTION SNAKE</text>
  <text x="971" y="34" text-anchor="end" class="mono muted" font-size="11">Live · Last {GRID_COLS} Weeks</text>

  {"".join(cells_svg)}
  {target_svg}
  {"".join(snake_svg)}
  {"".join(score_svg)}

  <!-- Minimal Intensity Legend (Less -> More) -->
  <text x="464" y="316" class="mono muted" font-size="11">Less</text>
  <rect x="498" y="306" width="11" height="11" rx="2.5" fill="{grid_palette[0]}"/>
  <rect x="513" y="306" width="11" height="11" rx="2.5" fill="{grid_palette[1]}"/>
  <rect x="528" y="306" width="11" height="11" rx="2.5" fill="{grid_palette[2]}"/>
  <rect x="543" y="306" width="11" height="11" rx="2.5" fill="{grid_palette[3]}"/>
  <rect x="558" y="306" width="11" height="11" rx="2.5" fill="{grid_palette[4]}"/>
  <text x="576" y="316" class="mono muted" font-size="11">More</text>
  <text x="971" y="316" text-anchor="end" class="mono pri" font-size="11">Synced {sync_stamp}</text>
  </g>
</svg>
'''


def render_readme(theme: dict[str, Any], filenames: dict[str, str]) -> str:
    raw_base = f"https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/main/assets"

    return f'''<div align="center">

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="{raw_base}/{filenames['top-dark']}" />
    <source media="(prefers-color-scheme: light)" srcset="{raw_base}/{filenames['top-light']}" />
    <img alt="Terminal with contribution and language charts" src="{raw_base}/{filenames['top-dark']}" width="100%" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="{raw_base}/{filenames['bottom-dark']}" />
    <source media="(prefers-color-scheme: light)" srcset="{raw_base}/{filenames['bottom-light']}" />
    <img alt="Tech stack and contribution snake" src="{raw_base}/{filenames['bottom-dark']}" width="100%" />
  </picture>
</p>

</div>
'''


def main() -> None:
    now_vn = get_vn_now()
    theme = pick_theme(now_vn)
    stats = fetch_github_stats(USERNAME, GITHUB_TOKEN)

    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    state_file = assets_dir / ".profile-state.json"

    cur_state = {
        "format_version": 3,
        "theme": theme["id"],
        "contributions": stats["contributions"],
        "public_repos": stats["public_repos"],
        "prs": stats["prs"],
        "years": stats["years"],
        "languages": [list(x) for x in stats["languages"]],
        "weeks": stats["weeks"],
        "weekly_counts": stats["weekly_counts"],
    }
    if not FORCE_UPDATE and THEME_OVERRIDE not in THEMES and state_file.exists():
        try:
            prev_state = json.loads(state_file.read_text(encoding="utf-8"))
            if prev_state == cur_state:
                print(
                    f"No theme or stats change for {USERNAME} "
                    f"(active={theme['id']}, {now_vn.strftime('%Y-%m-%d %H:%M UTC+7')}); skipping rewrite."
                )
                return
        except (ValueError, OSError):
            pass

    rendered = {
        "top-dark": render_bento_top_svg(theme, "dark", stats, now_vn),
        "top-light": render_bento_top_svg(theme, "light", stats, now_vn),
        "bottom-dark": render_bento_bottom_svg(theme, "dark", stats, now_vn),
        "bottom-light": render_bento_bottom_svg(theme, "light", stats, now_vn),
    }
    filenames = {}
    for key, svg in rendered.items():
        digest = hashlib.sha256(svg.encode("utf-8")).hexdigest()[:12]
        filename = f"bento-{key}-{digest}.svg"
        filenames[key] = filename
        (assets_dir / filename).write_text(svg, encoding="utf-8")
        for stale in assets_dir.glob(f"bento-{key}*.svg"):
            if stale.name != filename:
                stale.unlink()
    (ROOT / "README.md").write_text(render_readme(theme, filenames), encoding="utf-8")
    state_file.write_text(json.dumps(cur_state, indent=2) + "\n", encoding="utf-8")

    print(
        f"Updated daily rotating Bento profile for {USERNAME}: active={theme['id']} "
        f"({now_vn.strftime('%Y-%m-%d %H:%M UTC+7')}), "
        f"contributions={stats['contributions']}, repos={stats['public_repos']}"
    )


if __name__ == "__main__":
    main()
