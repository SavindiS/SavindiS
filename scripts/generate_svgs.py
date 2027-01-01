import html
import json
import math
import os
import re
import ssl
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone

USERNAME = "SavindiS"
DISPLAY_NAME = "Savindi Samarakoon"
TAGLINE = "python · javascript · duckdb · react"
ABOUT_LINES = [
    "Aspiring Data Scientist from Kandy, SL.",
    "Data Science undergraduate at SLIIT.",
    "Data engineering, analytics &amp; ML apps.",
]
NOW_PROMPT = "savindi.now()"
NOW_COMMENT = 'building data pipelines &amp; VibeLanka'

LINKEDIN_URL = "https://www.linkedin.com/in/savindisamarakoon"
EMAIL_URL = "mailto:savindi.smsp@gmail.com"
GITHUB_URL = f"https://github.com/{USERNAME}"
TIMELINE_WAVE_MD = (
    "[![SavindiS's contribution wave]"
    "(https://timeline-readme.vercel.app/api/timeline"
    "?user=SavindiS&theme=grape&cell=3&speed=34&smooth=1.7&rider=flag&border=1)]"
    "(https://timeline-readme.vercel.app)"
)

# Dark Magenta / Violet / Pink Analytics Palette
BG = "#08070d"
PANEL = "#0e0b16"
CARD_BG = "#110d1b"
LINE = "#261e36"
DIM = "#877d9c"
MID = "#544a68"
TEXT = "#d6d0e6"
WHITE = "#f5f3ff"

ACC = "#e845f5"    # primary neon magenta-pink
ACC2 = "#a855f7"   # vivid violet
ACC3 = "#f43f8e"   # hot rose pink
ACC4 = "#818cf8"   # periwinkle indigo
ACC_GLOW = "#ff66f7"

MONO = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"
CH = 0.602

# Curated metadata for Savindi's public repositories
REPO_META = {
    "inside-airbnb-data-engineering": {
        "title": "Airbnb Market Intelligence",
        "desc": "End-to-end ETL pipeline, DuckDB star schema, EDA & hypothesis tests",
        "stack": "Python · DuckDB · Pandas · SciPy",
        "live": None,
    },
    "Vibe-Lanka": {
        "title": "VibeLanka",
        "desc": "Personality-driven Sri Lanka travel planner with Thompson Sampling RL",
        "stack": "React · Flask · Python · PostgreSQL",
        "live": None,
    },
    "WMT_LabTest": {
        "title": "MERN Item Manager (Lab)",
        "desc": "Full-stack item management web app with Express REST API & React UI",
        "stack": "React · Express · MongoDB · Node.js",
        "live": None,
    },
    "item-manager": {
        "title": "Item Manager",
        "desc": "CRUD inventory application built with Vite React & Mongoose",
        "stack": "React · Express · MongoDB · Vite",
        "live": None,
    },
    "WMT_test2": {
        "title": "MERN Stack Prototype",
        "desc": "Full-stack MERN CRUD & API web application",
        "stack": "React · Express · MongoDB · Node.js",
        "live": None,
    },
}

PRIORITY_REPOS = [
    "inside-airbnb-data-engineering",
    "Vibe-Lanka",
    "WMT_LabTest",
    "item-manager",
    "WMT_test2",
]

LANG_COLORS = [
    ACC,       # primary neon magenta
    ACC2,      # vivid violet
    ACC3,      # hot rose pink
    ACC4,      # periwinkle indigo
    "#64587a", # muted plum
    "#3a304d", # other
]

BASE_HEADERS = {
    "User-Agent": f"profile-readme-generator/{USERNAME}",
}


def http_get(url: str) -> str:
    """Fetch URL text with GitHub token auth when available, falling back to curl if local SSL certs are missing."""
    headers = dict(BASE_HEADERS)
    if "api.github.com" in url:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except (ssl.SSLError, urllib.error.URLError):
        cmd = ["curl", "-fsSL", "-H", f"User-Agent: {BASE_HEADERS['User-Agent']}"]
        for k, v in headers.items():
            if k != "User-Agent":
                cmd.extend(["-H", f"{k}: {v}"])
        cmd.append(url)
        return subprocess.check_output(cmd, text=True)


def fetch_repos_and_languages():
    repos_raw = json.loads(
        http_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed")
    )
    repos = [r for r in repos_raw if not r.get("fork") and r["name"].lower() != USERNAME.lower()]
    lang_totals = {}
    for r in repos:
        try:
            langs = json.loads(http_get(r["languages_url"]))
            for lang, b in langs.items():
                lang_totals[lang] = lang_totals.get(lang, 0) + b
        except Exception:
            if r.get("language"):
                lang_totals[r["language"]] = lang_totals.get(r["language"], 0) + 1
    return repos, lang_totals


def fetch_contributions():
    page = http_get(f"https://github.com/users/{USERNAME}/contributions")
    tips = dict(
        re.findall(r'for="contribution-day-component-([^"]+)"[^>]*>([^<]+)</tool-tip>', page)
    )
    tds = re.findall(
        r'<td[^>]*?id="contribution-day-component-([^"\s]+)"[^>]*?data-date="(\d{4}-\d{2}-\d{2})"[^>]*>',
        page,
    )
    if not tds:
        tds = [
            (b, a)
            for a, b in re.findall(
                r'<td[^>]*?data-date="(\d{4}-\d{2}-\d{2})"[^>]*?id="contribution-day-component-([^"\s]+)"[^>]*>',
                page,
            )
        ]

    days = []
    for cid, dt in tds:
        tip = html.unescape(tips.get(cid, "")).strip()
        m = re.match(r"^(\d+)\s+contribution", tip)
        cnt = int(m.group(1)) if m else 0
        days.append((dt, cnt))

    days.sort(key=lambda x: x[0])
    if len(days) > 365:
        days = days[-365:]

    total = sum(c for _, c in days)
    active_days = sum(1 for _, c in days if c > 0)
    best_day_date, best_day_count = max(days, key=lambda x: x[1]) if days else ("", 0)

    cur_streak = 0
    for i, (_, c) in enumerate(reversed(days)):
        if c > 0:
            cur_streak += 1
        elif i == 0:
            continue
        else:
            break

    longest_streak = 0
    run = 0
    for _, c in days:
        if c > 0:
            run += 1
            if run > longest_streak:
                longest_streak = run
        else:
            run = 0

    weekly = []
    padded = list(days)
    while len(padded) < 364:
        first_dt = (
            datetime.strptime(padded[0][0], "%Y-%m-%d").date() - timedelta(days=1)
            if padded
            else datetime.now(timezone.utc).date()
        )
        padded.insert(0, (first_dt.isoformat(), 0))
    last_364 = padded[-364:]
    for w in range(52):
        chunk = last_364[w * 7 : (w + 1) * 7]
        weekly.append(sum(c for _, c in chunk))

    peak_week = max(weekly) if weekly else 0
    return {
        "days": days,
        "weekly": weekly,
        "total": total,
        "active_days": active_days,
        "best_day": best_day_count,
        "best_day_date": best_day_date,
        "current_streak": cur_streak,
        "longest_streak": longest_streak,
        "peak_week": peak_week,
    }


# ---------------------------------------------------------------- SVG helpers

def svg_text(x, y, s, fill=TEXT, size=13, weight=None, anchor=None, extra=""):
    a = f' font-weight="{weight}"' if weight else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}"{a}{extra}>{s}</text>'


def rise(inner, begin, dy=10, dur=0.6):
    """Fade in while sliding up."""
    return (
        f'<g opacity="0" transform="translate(0 {dy})">{inner}'
        f'<animate attributeName="opacity" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" to="0 0" begin="{begin:.2f}s" '
        f'dur="{dur}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/></g>'
    )


def typed_line(x, y, s, size, begin, cps=28):
    n = len(s)
    dur = max(0.4, n / cps)
    w = n * size * CH
    kt = ";".join(f"{k/n:.4f}" for k in range(n + 1))
    vals = ";".join(f"{k*size*CH:.1f}" for k in range(n)) + f";{w+2:.1f}"
    return (
        f'<clipPath id="tp"><rect x="{x}" y="{y-size}" width="0" height="{size*1.5}">'
        f'<animate attributeName="width" begin="{begin:.2f}s" dur="{dur:.2f}s" calcMode="discrete" keyTimes="{kt}" values="{vals}" fill="freeze"/>'
        f'</rect></clipPath>'
        f'<text x="{x}" y="{y}" fill="{TEXT}" font-size="{size}" xml:space="preserve" clip-path="url(#tp)">{html.escape(s)}</text>'
        f'<rect x="{x}" y="{y-size+2}" width="{size*CH*0.9:.1f}" height="{size}" fill="{ACC}" opacity="0">'
        f'<animate attributeName="x" begin="{begin:.2f}s" dur="{dur:.2f}s" calcMode="discrete" keyTimes="{kt}" '
        f'values="{";".join(f"{x + k*size*CH:.1f}" for k in range(n + 1))}" fill="freeze"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" begin="{begin:.2f}s" repeatCount="indefinite"/></rect>'
    )


# ---------------------------------------------------------------- Animated ASCII surface

RAMP = " .,:-=+*#%@"
PEAK = 1.75
LOOP = 32


def _surface(x, y, t):
    return (
        0.95 * math.sin(0.85 * x + t)
        + 0.75 * math.cos(0.65 * y - t)
        + 0.45 * math.sin(0.55 * (x + y) + 2 * t)
    ) * 1.7 * math.exp(-(x * x + y * y) / 60)


def _project(t, amp, n, yaw=0.62, pitch=0.62, span=7.0):
    cy, sy_ = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    lx, ly, lz = -0.45, 0.35, 0.82
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll
    D, e = 22.0, 1e-3
    for i in range(n):
        x = -span + 2 * span * i / (n - 1)
        for j in range(n):
            y = -span + 2 * span * j / (n - 1)
            if x * x + y * y > span * span:
                continue
            z = amp * _surface(x, y, t)
            fx = amp * (_surface(x + e, y, t) - _surface(x - e, y, t)) / (2 * e)
            fy = amp * (_surface(x, y + e, t) - _surface(x, y - e, t)) / (2 * e)
            x1 = x * cy - y * sy_
            y1 = x * sy_ + y * cy
            dep = y1 * cp - z * sp + D
            nl = math.sqrt(fx * fx + fy * fy + 1)
            lum = (-fx * lx - fy * ly + lz) / nl
            lum = max(0.0, min(1.0, lum * 0.8 + (z + 3) * 0.05))
            yield x1 / dep, (z * cp + y1 * sp) / dep, dep, z, lum


def _fit(cols, rows, aspect):
    xs, ys = [], []
    for i in range(0, LOOP, 2):
        for sx, sy, *_ in _project(i * 2 * math.pi / LOOP, 1.0, 50):
            xs.append(sx)
            ys.append(sy)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    scale = min((cols - 2) / (x1 - x0), (rows - 1) / ((y1 - y0) * aspect))
    ou = (cols - (x1 - x0) * scale) / 2 - x0 * scale
    ov = (rows - (y1 - y0) * scale * aspect) / 2 + y1 * scale * aspect
    return scale, ou, ov, aspect


def _render(t, amp, cols, rows, fitted):
    scale, ou, ov, aspect = fitted
    depth = [[1e9] * cols for _ in range(rows)]
    out = [[" "] * cols for _ in range(rows)]
    hgt = [[0.0] * cols for _ in range(rows)]
    for sx, sy, dep, z, lum in _project(t, amp, 180):
        u = int(ou + sx * scale)
        v = int(ov - sy * scale * aspect)
        if 0 <= u < cols and 0 <= v < rows and dep < depth[v][u]:
            depth[v][u] = dep
            out[v][u] = RAMP[1 + int(lum * (len(RAMP) - 2))]
            hgt[v][u] = z
    return out, hgt


def ascii_wave(x, y, cols, rows, fs, begin):
    """Animated rippling ASCII surface with flowing magenta/violet/rose gradient."""
    cw, lh = fs * CH, fs * 1.02
    width = cols * cw
    fitted = _fit(cols, rows, CH / 1.02)
    chars, hgt = _render(0.9, 1.0, cols, rows, fitted)
    mid = y + rows * lh / 2
    filled = [r for r in range(rows) if "".join(chars[r]).strip()]
    first, last = filled[0], filled[-1]

    def row_text(line, ry):
        body = line.strip()
        if not body:
            return ""
        lead = len(line) - len(line.lstrip())
        return (
            f'<text x="{x + lead*cw:.1f}" y="{ry:.1f}" textLength="{len(body)*cw:.1f}" '
            f'xml:space="preserve">{html.escape(body)}</text>'
        )

    steps = 16
    wave_dur = 4.8
    out = []
    for r in filled:
        ry = y + (r + 1) * lh
        lo = "".join(" " if hgt[r][k] > PEAK else c for k, c in enumerate(chars[r]))
        hi = "".join(c if hgt[r][k] > PEAK else " " for k, c in enumerate(chars[r]))
        depth = (r - first) / max(last - first, 1)
        opacity = 1 - depth * 0.45
        phase = r * 0.42
        amp = 2.2 + 1.6 * math.sin(r * 0.21)
        vals = ";".join(f"0 {amp * math.sin(2*math.pi*k/steps + phase):.2f}" for k in range(steps + 1))
        start = begin + abs(ry - mid) / (rows * lh) * 0.9
        out.append(
            f'<g opacity="0" transform="translate(0 {mid - ry:.1f})">'
            f'<animate attributeName="opacity" to="{opacity:.2f}" begin="{start:.2f}s" dur="0.5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" to="0 0" begin="{start:.2f}s" '
            f'dur="1.1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.16 1 0.3 1"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" '
            f'dur="{wave_dur}s" begin="{begin + 1.4:.2f}s" repeatCount="indefinite"/>'
            f'<g fill="url(#flow)">{row_text(lo, ry)}</g><g fill="{ACC_GLOW}">{row_text(hi, ry)}</g></g></g>'
        )
    defs = (
        f'<linearGradient id="flow" x1="{x:.0f}" y1="0" x2="{x + width:.0f}" y2="0" gradientUnits="userSpaceOnUse" spreadMethod="repeat">'
        f'<stop offset="0" stop-color="{ACC4}"/><stop offset="0.3" stop-color="{ACC2}"/>'
        f'<stop offset="0.5" stop-color="{ACC}"/><stop offset="0.7" stop-color="{ACC3}"/>'
        f'<stop offset="1" stop-color="{ACC4}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="{width:.0f} 0" '
        f'dur="7s" begin="{begin:.2f}s" repeatCount="indefinite"/></linearGradient>'
    )
    return defs, f'<g font-size="{fs}">{"".join(out)}</g>'


# ---------------------------------------------------------------- Timeline area chart

def _smooth_path(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def timeline_chart(x, y, w, h, weekly, total, t0):
    sm = [(weekly[max(i - 1, 0)] + 2 * weekly[i] + weekly[min(i + 1, len(weekly) - 1)]) / 4 for i in range(len(weekly))]
    top = max(sm) or 1
    pad = 12
    pts = [
        (x + pad + i * (w - 2 * pad) / (len(weekly) - 1), y + h - pad - math.sqrt(v / top) * (h - 2 * pad))
        for i, v in enumerate(sm)
    ]
    line = _smooth_path(pts)
    area = line + f" L{pts[-1][0]:.1f},{y+h-pad} L{pts[0][0]:.1f},{y+h-pad} Z"
    peak = max(range(len(weekly)), key=weekly.__getitem__)
    px, py = pts[peak]
    g = [
        f'<linearGradient id="ar" x1="0" y1="{y}" x2="0" y2="{y+h}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{ACC}" stop-opacity="0.40"/>'
        f'<stop offset="0.6" stop-color="{ACC2}" stop-opacity="0.14"/>'
        f'<stop offset="1" stop-color="{ACC2}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="lineGrad" x1="{x}" y1="0" x2="{x+w}" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{ACC2}"/><stop offset="0.55" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC3}"/></linearGradient>',
        f'<clipPath id="rv"><rect x="{x}" y="{y}" width="0" height="{h}">'
        f'<animate attributeName="width" to="{w}" begin="{t0:.2f}s" dur="2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.2 1"/></rect></clipPath>',
        f'<rect x="{x+0.5}" y="{y+0.5}" width="{w-1}" height="{h-1}" rx="7" fill="{BG}" stroke="{LINE}"/>',
    ]
    for k in range(1, 4):
        gy = y + pad + k * (h - 2 * pad) / 4
        g.append(f'<line x1="{x+pad}" y1="{gy:.1f}" x2="{x+w-pad}" y2="{gy:.1f}" stroke="{LINE}" stroke-dasharray="2 4"/>')
    g.append(
        f'<g clip-path="url(#rv)"><path d="{area}" fill="url(#ar)"/>'
        f'<path d="{line}" fill="none" stroke="url(#lineGrad)" stroke-width="2" stroke-linejoin="round" filter="url(#magentaGlow)"/></g>'
    )
    g.append(
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{ACC_GLOW}" opacity="0">'
        f'<animate attributeName="opacity" to="1" begin="{t0 + 2:.2f}s" dur="0.3s" fill="freeze"/></circle>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="none" stroke="{ACC}" opacity="0">'
        f'<animate attributeName="r" values="4;13" dur="2s" begin="{t0 + 2.1:.2f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
        f'<animate attributeName="opacity" values="0.85;0" dur="2s" begin="{t0 + 2.1:.2f}s" repeatCount="indefinite"/></circle>'
    )
    anchor = "end" if px > x + w * 0.7 else "start"
    lx = px - 10 if anchor == "end" else px + 10
    g.append(rise(svg_text(lx, py + 4, f"peak · {weekly[peak]}/wk", ACC_GLOW, 11, anchor=anchor), t0 + 2.1, dy=4))
    return "".join(g), total


def generate_hero(contrib, narrow=False):
    if narrow:
        w = 720
        L = dict(
            panel=(24, 64, 672, 752), name=(360, 104), art=(60, 116, 90, 26, 9.5), stack=(360, 404),
            div=("h", 428), about=(48, 462), chart=(48, 606, 624, 150), chart_head=590, foot=780, prompt=864,
        )
    else:
        w = 1128
        L = dict(
            panel=(24, 64, 1080, 376), name=(272, 108), art=(50, 122, 80, 27, 9.2), stack=(272, 414),
            div=("v", 528), about=(568, 108), chart=(568, 262, 512, 132), chart_head=244, foot=416, prompt=478,
        )
    px_, py_, pw, ph = L["panel"]
    h = L["prompt"] + 52
    art_defs, art = ascii_wave(*L["art"], 0.3)

    defs = (
        art_defs
        + f'<radialGradient id="heroGlow" cx="12%" cy="14%" r="65%">'
        f'<stop offset="0%" stop-color="{ACC2}" stop-opacity="0.22"/>'
        f'<stop offset="45%" stop-color="{ACC}" stop-opacity="0.07"/>'
        f'<stop offset="100%" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
        f'<filter id="magentaGlow" x="-10%" y="-25%" width="120%" height="150%">'
        f'<feGaussianBlur stdDeviation="2.2" result="blur"/>'
        f'<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{MONO}" role="img" aria-label="{DISPLAY_NAME}: GitHub profile terminal overview">',
        f"<defs>{defs}</defs>",
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>',
        f'<path d="M1,44 H{w-1}" stroke="{LINE}"/>',
    ]
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        out.append(f'<circle cx="{24 + i*20}" cy="22" r="6" fill="{c}" opacity="0.88"/>')
    out.append(svg_text(w / 2, 27, f"~/{USERNAME}", DIM, 13, anchor="middle"))

    out.append(f'<rect x="{px_+0.5}" y="{py_+0.5}" width="{pw-1}" height="{ph-1}" rx="10" fill="{BG}" stroke="{LINE}"/>')
    out.append(f'<rect x="{px_+0.5}" y="{py_+0.5}" width="{pw-1}" height="{ph-1}" rx="10" fill="url(#heroGlow)"/>')

    nx, ny = L["name"]
    out.append(rise(svg_text(nx, ny, DISPLAY_NAME, WHITE, 20, 700, "middle"), 0.2))
    out.append(art)
    sx, sy = L["stack"]
    out.append(rise(svg_text(sx, sy, html.escape(TAGLINE), DIM, 12, anchor="middle"), 1.3))

    kind, pos = L["div"]
    if kind == "v":
        out.append(f'<line x1="{pos}" y1="{py_+28}" x2="{pos}" y2="{py_+ph-28}" stroke="{LINE}"/>')
    else:
        out.append(f'<line x1="{px_+24}" y1="{pos}" x2="{px_+pw-24}" y2="{pos}" stroke="{LINE}"/>')

    ax, ay = L["about"]
    cx, cy, cw, chh = L["chart"]
    out.append(rise(svg_text(ax, ay, "About", WHITE, 15, 700), 0.5))
    for i, line in enumerate(ABOUT_LINES):
        out.append(rise(svg_text(ax, ay + 32 + i * 26, line, TEXT, 14), 0.65 + i * 0.12))
    if kind == "v":
        out.append(f'<line x1="{ax}" y1="{ay + 108}" x2="{cx+cw}" y2="{ay + 108}" stroke="{LINE}"/>')

    chart, total = timeline_chart(cx, cy, cw, chh, contrib["weekly"], contrib["total"], 1.1)
    out.append(
        rise(
            svg_text(cx, L["chart_head"], "Contributions", WHITE, 15, 700)
            + svg_text(cx + cw, L["chart_head"], f"{total:,} this year", DIM, 13, anchor="end"),
            0.9,
        )
    )
    out.append(chart)
    out.append(
        rise(
            svg_text(cx, L["foot"], "52 weeks · square-root scale", MID, 11)
            + svg_text(cx + cw, L["foot"], "updated every 6h", MID, 11, anchor="end"),
            1.6,
        )
    )

    pr = L["prompt"]
    prompt_str = f"{NOW_PROMPT}  # {html.unescape(NOW_COMMENT)}"
    out.append(f'<rect x="{px_+0.5}" y="{pr-30.5}" width="{pw-1}" height="44" rx="8" fill="{BG}" stroke="{LINE}"/>')
    out.append(svg_text(px_ + 22, pr, "&gt;", ACC, 15, 700))
    out.append(typed_line(px_ + 46, pr, prompt_str, 14, 2.2))
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- Stat cards

def _card(x, y, w, h, title, idx, t0, glow=False):
    glow_rect = f'<rect x="{x+0.5}" y="{y+0.5}" width="{w-1}" height="{h-1}" rx="10" fill="url(#cardGlow)"/>' if glow else ""
    return (
        f'<rect x="{x+0.5}" y="{y+0.5}" width="{w-1}" height="{h-1}" rx="10" fill="{CARD_BG}" stroke="{LINE}"/>'
        + glow_rect
        + rise(
            svg_text(x + 20, y + 30, title, DIM, 11, extra=' letter-spacing="2"')
            + svg_text(x + w - 20, y + 30, f"0{idx}", MID, 11, anchor="end"),
            t0,
            dy=4,
        )
    )


def _odometer(x, y, number, size, t0, uid, color=WHITE):
    s = f"{number:,}"
    cw, lh = size * 0.62, size * 1.1
    g = [
        f'<clipPath id="{uid}"><rect x="{x-2}" y="{y-size*0.95:.1f}" width="{len(s)*cw+6:.1f}" height="{size*1.08:.1f}"/></clipPath>',
        f'<g clip-path="url(#{uid})" font-size="{size}" font-weight="700" fill="{color}">',
    ]
    for i, ch in enumerate(s):
        cx = x + i * cw
        if not ch.isdigit():
            g.append(svg_text(cx, y, ch, color, size, 700))
            continue
        d = int(ch)
        stack = list(range(10)) * 2 + list(range(d + 1))
        col = "".join(svg_text(cx, y + k * lh, str(n), color, size, 700) for k, n in enumerate(stack))
        end = -(len(stack) - 1) * lh
        g.append(
            f'<g transform="translate(0 0)">{col}'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="0 {end:.1f}" '
            f'begin="{t0 + i*0.08:.2f}s" dur="{1.6 + i*0.12:.2f}s" fill="freeze" calcMode="spline" '
            f'keyTimes="0;1" keySplines="0.15 0.6 0.1 1"/></g>'
        )
    g.append("</g>")
    return "".join(g)


def _bars(x, y, w, h, values, t0):
    top = max(values) or 1
    bw = w / len(values)
    g = []
    for i, v in enumerate(values):
        bh = max(v / top * h, 2.5)
        is_peak = v == top and v > 0
        fill = ACC if is_peak else ("#3d2954" if v else "#1e182b")
        filt = ' filter="url(#barGlow)"' if is_peak else ""
        b = t0 + i * 0.022
        g.append(
            f'<rect x="{x + i*bw + 1:.1f}" y="{y+h}" width="{max(2.0, bw-2):.1f}" height="0" rx="1.5" fill="{fill}"{filt}>'
            f'<animate attributeName="height" to="{bh:.1f}" begin="{b:.2f}s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>'
            f'<animate attributeName="y" to="{y+h-bh:.1f}" begin="{b:.2f}s" dur="0.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/></rect>'
        )
    return "".join(g)


def compute_top_languages(lang_totals):
    total = sum(lang_totals.values()) or 1
    items = sorted(lang_totals.items(), key=lambda x: -x[1])
    raw_entries = []
    for i, (name, b) in enumerate(items[:4]):
        raw_entries.append((name, b / total * 100.0, LANG_COLORS[i]))
    other_bytes = sum(v for _, v in items[4:])
    if other_bytes > 0:
        raw_entries.append(("other", other_bytes / total * 100.0, LANG_COLORS[4]))

    floors = [int(p) for _, p, _ in raw_entries]
    remainder = 100 - sum(floors)
    order = sorted(range(len(raw_entries)), key=lambda idx: -(raw_entries[idx][1] - floors[idx]))
    for idx in order[:remainder]:
        floors[idx] += 1

    result = [(raw_entries[i][0], raw_entries[i][1], floors[i], raw_entries[i][2]) for i in range(len(raw_entries))]
    non_zero = [entry for entry in result if entry[2] > 0]
    return non_zero or result


def card_contrib(x, y, w, h, contrib, t0):
    weeks = contrib["weekly"]
    g = [_card(x, y, w, h, "CONTRIBUTIONS", 1, t0, glow=True)]
    g.append(_odometer(x + 20, y + 98, contrib["total"], 52, t0 + 0.2, "od1"))
    g.append(rise(svg_text(x + 22, y + 124, f"last 365 days · {contrib['active_days']} active", DIM, 12), t0 + 0.6))
    g.append(_bars(x + 20, y + 150, w - 40, h - 184, weeks, t0 + 0.4))
    g.append(
        rise(
            svg_text(x + 20, y + h - 16, "52 weeks", MID, 10)
            + svg_text(x + w - 20, y + h - 16, f"peak {contrib['peak_week']}/wk", ACC_GLOW, 10, anchor="end"),
            t0 + 1.5,
        )
    )
    return "".join(g)


def card_langs(x, y, w, h, repos, lang_totals, t0):
    langs = compute_top_languages(lang_totals)
    g = [_card(x, y, w, h, "LANGUAGES", 2, t0)]
    cx, cy, r = x + 92, y + 20 + h / 2, 58
    circ = 2 * math.pi * r
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="14"/>')
    start = 0.0
    ly_start = y + (108 if len(langs) <= 3 else 92)
    for i, (name, pct, pct_int, col) in enumerate(langs):
        seg = circ * pct / 100.0
        b = t0 + 0.3 + i * 0.25
        g.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="14" '
            f'stroke-dasharray="0 {circ:.1f}" stroke-dashoffset="{-start:.1f}" transform="rotate(-90 {cx} {cy})">'
            f'<animate attributeName="stroke-dasharray" to="{max(seg-3,1):.1f} {circ:.1f}" begin="{b:.2f}s" dur="0.5s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0.7 0.3 1"/></circle>'
        )
        start += seg
        ly = ly_start + i * 28
        short = name if len(name) <= 11 else name[:10] + "…"
        g.append(
            rise(
                f'<rect x="{x+182}" y="{ly-9}" width="9" height="9" rx="2" fill="{col}"/>'
                + svg_text(x + 198, ly, html.escape(short), TEXT if i == 0 else DIM, 13, 700 if i == 0 else None)
                + svg_text(x + w - 20, ly, f"{pct_int}%", TEXT if i == 0 else DIM, 13, anchor="end"),
                b,
            )
        )
    lead_name, _, lead_pct, _ = langs[0] if langs else ("Code", 0, 0, ACC)
    g.append(
        rise(
            svg_text(cx, cy + 2, f"{lead_pct}%", WHITE, 22, 700, "middle")
            + svg_text(cx, cy + 20, html.escape(lead_name.lower()), DIM, 11, anchor="middle"),
            t0 + 1.2,
        )
    )
    g.append(rise(svg_text(x + 20, y + h - 16, f"{len(repos)} public repos", MID, 10), t0 + 1.5))
    return "".join(g)


def card_streak(x, y, w, h, contrib, t0):
    now, best = contrib["current_streak"], contrib["longest_streak"]
    day_word = "day" if now == 1 else "days"
    g = [_card(x, y, w, h, "STREAK", 3, t0)]
    g.append(_odometer(x + 20, y + 98, now, 52, t0 + 0.3, "od3"))
    nx = x + 24 + len(str(now)) * 52 * 0.62
    g.append(rise(svg_text(nx, y + 98, day_word, DIM, 16), t0 + 1.0))
    g.append(
        rise(
            svg_text(x + 22, y + 124, f"current · longest {best}d · best day {contrib['best_day']}", DIM, 12),
            t0 + 0.7,
        )
    )

    days = contrib["days"]
    day_map = {dt: cnt for dt, cnt in days}
    last_dt = datetime.strptime(days[-1][0], "%Y-%m-%d").date() if days else datetime.now(timezone.utc).date()
    weeks = 26 if w > 500 else 16
    last_sun = last_dt - timedelta(days=(last_dt.weekday() + 1) % 7)
    start_sun = last_sun - timedelta(weeks=weeks - 1)

    grid_counts = []
    for col in range(weeks):
        for row in range(7):
            d = start_sun + timedelta(days=col * 7 + row)
            grid_counts.append(None if d > last_dt else day_map.get(d.isoformat(), 0))

    max_c = max((c for c in grid_counts if c is not None), default=1) or 1
    gap = (w - 40) / weeks
    cell = min(gap - 3, (h - 184) / 7 - 3)
    for col in range(weeks):
        for row in range(7):
            c = grid_counts[col * 7 + row]
            if c is None:
                fill = "#130f1e"
            elif c == 0:
                fill = "#1e182b"
            else:
                t = math.sqrt(c / max_c)
                if t > 0.72:
                    fill = ACC_GLOW
                elif t > 0.45:
                    fill = ACC
                elif t > 0.22:
                    fill = ACC2
                else:
                    fill = "#5b2a86"
            b = t0 + 0.5 + col * 0.05 + row * 0.015
            g.append(
                f'<rect x="{x + 20 + col*gap:.1f}" y="{y + 148 + row*(cell+3):.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.2" fill="{fill}" opacity="0">'
                f'<animate attributeName="opacity" to="1" begin="{b:.2f}s" dur="0.3s" fill="freeze"/></rect>'
            )
    g.append(
        rise(
            svg_text(x + 20, y + h - 16, f"{weeks} weeks", MID, 10)
            + svg_text(x + w - 20, y + h - 16, f'less <tspan fill="{ACC}">■</tspan> more', MID, 10, anchor="end"),
            t0 + 1.5,
        )
    )
    return "".join(g)


def generate_stats(contrib, repos, lang_totals, narrow=False):
    defs = (
        f'<radialGradient id="cardGlow" cx="12%" cy="15%" r="75%">'
        f'<stop offset="0%" stop-color="{ACC}" stop-opacity="0.22"/>'
        f'<stop offset="50%" stop-color="{ACC2}" stop-opacity="0.08"/>'
        f'<stop offset="100%" stop-color="{CARD_BG}" stop-opacity="0"/></radialGradient>'
        f'<filter id="barGlow" x="-40%" y="-20%" width="180%" height="140%">'
        f'<feGaussianBlur stdDeviation="2.5" result="blur"/>'
        f'<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    if narrow:
        w, gap = 720, 16
        hs = (300, 250, 300)
        h = sum(hs) + gap * 4
        cw = w - 2 * gap
        body = (
            card_contrib(gap, gap, cw, hs[0], contrib, 0.2)
            + card_langs(gap, gap * 2 + hs[0], cw, hs[1], repos, lang_totals, 0.5)
            + card_streak(gap, gap * 3 + hs[0] + hs[1], cw, hs[2], contrib, 0.8)
        )
    else:
        w, h, gap = 1128, 330, 16
        cw = (w - gap * 4) / 3
        body = (
            card_contrib(gap, gap, cw, h - 2 * gap, contrib, 0.2)
            + card_langs(gap * 2 + cw, gap, cw, h - 2 * gap, repos, lang_totals, 0.5)
            + card_streak(gap * 3 + cw * 2, gap, cw, h - 2 * gap, contrib, 0.8)
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{MONO}" role="img" aria-label="GitHub statistics cards: contributions, languages, and streak">'
        f'<defs>{defs}</defs>'
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{LINE}"/>'
        f'{body}</svg>'
    )


def generate_icons(icons_dir):
    os.makedirs(icons_dir, exist_ok=True)
    glyphs = {
        "linkedin": '<text x="10" y="15" fill="{c}" font-size="15" font-weight="700" text-anchor="middle" font-family="-apple-system,Helvetica,Arial,sans-serif">in</text>',
        "mail": '<rect x="1" y="3.5" width="18" height="13" rx="2" fill="none" stroke="{c}" stroke-width="1.6"/><path d="M2 4.8l8 6 8-6" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "github": '<path fill="{c}" d="M10 1.5a8.5 8.5 0 0 0-2.69 16.56c.42.08.58-.18.58-.4v-1.42c-2.36.51-2.86-1.14-2.86-1.14-.39-.98-.94-1.24-.94-1.24-.77-.52.06-.51.06-.51.85.06 1.3.87 1.3.87.75 1.3 1.98.92 2.46.7.08-.55.3-.92.54-1.14-1.88-.21-3.86-.94-3.86-4.18 0-.92.33-1.68.87-2.27-.09-.21-.38-1.07.08-2.24 0 0 .71-.23 2.34.87a8.1 8.1 0 0 1 4.26 0c1.62-1.1 2.33-.87 2.33-.87.46 1.17.17 2.03.09 2.24.54.59.87 1.35.87 2.27 0 3.25-1.99 3.96-3.88 4.17.31.26.58.78.58 1.57v2.33c0 .22.15.49.58.4A8.5 8.5 0 0 0 10 1.5z"/>',
    }
    s = 52
    for i, (kind, body) in enumerate(glyphs.items()):
        delay = 0.3 + i * 0.12
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 {s} {s}" role="img" aria-label="{kind}">'
            f'<rect x="0.5" y="0.5" width="{s-1}" height="{s-1}" rx="10" fill="{CARD_BG}" stroke="{LINE}"/>'
            f'<g opacity="0" transform="translate(16 20)">{body.format(c=TEXT)}'
            f'<animate attributeName="opacity" to="1" begin="{delay:.2f}s" dur="0.5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" to="16 16" begin="{delay:.2f}s" dur="0.6s" '
            f'fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/></g></svg>'
        )
        with open(os.path.join(icons_dir, f"{kind}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)


def generate_projects_md(repos, updated_label, version_tag):
    by_name = {r["name"]: r for r in repos}
    ordered = [by_name[n] for n in PRIORITY_REPOS if n in by_name]
    for r in repos:
        if r["name"] not in PRIORITY_REPOS:
            ordered.append(r)

    rows = []
    for r in ordered[:8]:
        name = r["name"]
        meta = REPO_META.get(name, {})
        title = meta.get("title", name)
        desc = meta.get("desc") or (r.get("description") or "Project repository")
        stack = meta.get("stack") or (r.get("language") or "—")
        live = meta.get("live") or r.get("homepage")
        links = f"[Code]({r['html_url']})"
        if live:
            links += f" · [Live]({live})"
        rows.append(f"| **{title}** | {desc} | `{stack}` | {links} |")

    table = "\n".join(rows)
    return f"""<picture>
  <source media="(max-width: 700px)" srcset="hero.svg?v={version_tag}" />
  <img src="hero-wide.svg?v={version_tag}" width="100%" alt="{DISPLAY_NAME}: Aspiring Data Scientist from Kandy, Sri Lanka, Data Science undergraduate at SLIIT. Rippling ASCII surface plot beside weekly GitHub contributions." />
</picture>

<a href="https://github.com/{USERNAME}?tab=repositories">
<picture>
  <source media="(max-width: 700px)" srcset="stats.svg?v={version_tag}" />
  <img src="stats-wide.svg?v={version_tag}" width="100%" alt="Contributions in the last year, top languages across public repositories, and current streak" />
</picture>
</a>

<div align="center">

{TIMELINE_WAVE_MD}

</div>

<p align="center">
  <a href="{LINKEDIN_URL}"><img src="icons/linkedin.svg" width="44" alt="LinkedIn" /></a>
  <a href="{EMAIL_URL}"><img src="icons/mail.svg" width="44" alt="Email" /></a>
  <a href="{GITHUB_URL}"><img src="icons/github.svg" width="44" alt="GitHub" /></a>
</p>

<br />

<details>
<summary><b>&#x25B8; Selected Projects ({len(ordered)} public repos)</b></summary>

<br />

| Project | Description | Stack | Links |
| :--- | :--- | :--- | :--- |
{table}

</details>

<p align="right"><sub>Last refreshed: {updated_label}</sub></p>
"""


def ascii_safe(svg: str) -> str:
    return "".join(c if ord(c) < 128 else f"&#{ord(c)};" for c in svg)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    now_utc = datetime.now(timezone.utc)
    updated_label = now_utc.strftime("%b %d, %Y · %H:%M UTC")
    version_tag = int(now_utc.timestamp())

    print(f"Fetching GitHub data for {USERNAME}...")
    repos, lang_totals = fetch_repos_and_languages()
    contrib = fetch_contributions()

    print(
        f"Repos: {len(repos)} | Contributions: {contrib['total']} "
        f"| Active: {contrib['active_days']} | Peak wk: {contrib['peak_week']} "
        f"| Streak: {contrib['current_streak']}d (longest {contrib['longest_streak']}d, best day {contrib['best_day']})"
    )

    with open(os.path.join(root, "hero-wide.svg"), "w", encoding="utf-8") as f:
        f.write(ascii_safe(generate_hero(contrib, narrow=False)))
    with open(os.path.join(root, "hero.svg"), "w", encoding="utf-8") as f:
        f.write(ascii_safe(generate_hero(contrib, narrow=True)))
    with open(os.path.join(root, "stats-wide.svg"), "w", encoding="utf-8") as f:
        f.write(ascii_safe(generate_stats(contrib, repos, lang_totals, narrow=False)))
    with open(os.path.join(root, "stats.svg"), "w", encoding="utf-8") as f:
        f.write(ascii_safe(generate_stats(contrib, repos, lang_totals, narrow=True)))
    generate_icons(os.path.join(root, "icons"))
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
        f.write(generate_projects_md(repos, updated_label, version_tag))

    print(f"All animated SVGs, icons, and README.md generated successfully ({updated_label})!")


if __name__ == "__main__":
    main()
