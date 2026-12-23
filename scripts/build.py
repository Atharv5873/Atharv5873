#!/usr/bin/env python3
"""Draws the profile README's pictures (one long window and a taskbar) as SVG files in assets/.

    python scripts/build.py            # redraw from scripts/profile.json + data/github.json
    python scripts/build.py --fetch    # refresh data/github.json first, then redraw

Standard library only. Content lives in scripts/profile.json: edit that, run
this, commit. The GitHub numbers come from https://devarv.dev/api/github (the
same data the portfolio's GitHub.exe shows), with the GitHub GraphQL API as a
fallback when GITHUB_TOKEN is set. If neither answers, the old data file is
kept, so a failed refresh never breaks the README.

The look is ATHARV.OS in its XP-era theme: colours are the tokens from
theme-xp.css in the portfolio repo. Everything is drawn here; no outside
images, fonts or services.
"""
import datetime, json, os, pathlib, sys, urllib.request
from xml.sax.saxutils import escape as esc

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data" / "github.json"
P = json.loads((ROOT / "scripts" / "profile.json").read_text(encoding="utf-8"))

W = 840
FONT = "'Segoe UI', Tahoma, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "Consolas, 'SF Mono', Menlo, 'DejaVu Sans Mono', monospace"
# ATHARV.OS XP tokens (theme-xp.css) and brand colours
T_HI, T_1, T_2, T_3 = "#5B9BF8", "#1C64E0", "#0B58D2", "#0845B4"
FRAME, FACE, PANE, EDGE, EDGE_SOFT = "#0B4FCF", "#ECE9D8", "#FBFBF7", "#ACA899", "#D8D2BD"
INK, DIM, SELECT = "#1A1A1A", "#55534B", "#1F4FA8"
START_1, START_3 = "#2E862E", "#216821"
SAND, SUNSET, TEAL, GRANITE = "#F5EBD8", "#D69E2E", "#008080", "#2D3748"
GREEN_TXT, AMBER_TXT = "#1E6B1E", "#8A5200"
HEAT = ["#E2DFCF", "#A9D3CF", "#5FB0AA", "#1F8A84", "#0B5F5B"]


def wrap(text, size, width, k=0.54):
    """Split text into lines that fit `width` px at `size` px (estimated; no font metrics here)."""
    limit = max(8, int(width / (size * k)))
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > limit:
            lines.append(cur); cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur: lines.append(cur)
    return lines


def text(x, y, s, size=15, fill=INK, weight=400, font=FONT, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(str(s))}</text>')


def lines(x, y, rows, size=15, lh=None, **kw):
    lh = lh or round(size * 1.45)
    return "".join(text(x, y + i * lh, r, size, **kw) for i, r in enumerate(rows)), len(rows) * lh


def mark(x, y, s, dark=False):
    """The ATHARV.OS mark (three-pane peak), drawn s px wide.
    dark=True is for dark, blue and green surfaces: light teal and sand panes."""
    left, right = ("#3CC8C0", SAND) if dark else (TEAL, GRANITE)
    j = 'stroke-width="5" stroke-linejoin="round"'
    return (f'<g transform="translate({x} {y}) scale({s / 96:.4f})">'
            f'<path d="M48 13 L66 45 L30 45 Z" fill="{SUNSET}" stroke="{SUNSET}" {j}/>'
            f'<path d="M26.5 54 L44 54 L40 83 L11 83 Z" fill="{left}" stroke="{left}" {j}/>'
            f'<path d="M52 54 L69.5 54 L85 83 L56 83 Z" fill="{right}" stroke="{right}" {j}/></g>')


def window(title, w, h, body, uid, defs=""):
    """An XP-era window: glossy blue title bar, three controls, warm face."""
    bx = w - 30
    ctrl = ""
    for i, kind in enumerate(("min", "max", "close")):
        cx = bx - (2 - i) * 25
        fill = "url(#c%s)" % uid if kind == "close" else "url(#b%s)" % uid
        ctrl += f'<rect x="{cx}" y="7" width="21" height="21" rx="4" fill="{fill}" stroke="#FFFFFF" stroke-opacity=".75"/>'
        if kind == "min": ctrl += f'<rect x="{cx + 5}" y="19" width="8" height="3" fill="#FFF"/>'
        if kind == "max": ctrl += f'<rect x="{cx + 5.5}" y="7.5" width="10" height="9" transform="translate(0,5)" fill="none" stroke="#FFF" stroke-width="2"/>'
        if kind == "close": ctrl += (f'<path d="M{cx + 6} 13 l9 9 M{cx + 15} 13 l-9 9" stroke="#FFF" stroke-width="2.4" stroke-linecap="round"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
<linearGradient id="t{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{T_HI}"/><stop offset=".12" stop-color="{T_1}"/><stop offset=".7" stop-color="{T_2}"/><stop offset="1" stop-color="{T_3}"/></linearGradient>
<linearGradient id="b{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4F8FF5"/><stop offset="1" stop-color="#1B52C4"/></linearGradient>
<linearGradient id="c{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8785F"/><stop offset="1" stop-color="#B5321A"/></linearGradient>
<clipPath id="k{uid}"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8"/></clipPath>
{defs}</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8" fill="{FRAME}"/>
<g clip-path="url(#k{uid})">
<rect x="1" y="1" width="{w - 2}" height="34" fill="url(#t{uid})"/>
<rect x="5" y="35" width="{w - 10}" height="{h - 40}" fill="{FACE}"/>
</g>
{mark(10, 7, 22, dark=True)}
{text(38, 24, title, 15, "#FFFFFF", 700, extra='style="text-shadow:1px 1px 1px #0A246A"')}
{ctrl}
{body}
</svg>
'''


def pane(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PANE}" stroke="{EDGE}"/>'


def pill(x, y, label, tone):
    fg = GREEN_TXT if tone == "ok" else AMBER_TXT if tone == "wip" else SELECT
    bg = "#E3F1DF" if tone == "ok" else "#FBEFD2" if tone == "wip" else "#E1EAFA"
    w = int(len(label) * 7.2 + 18)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="20" rx="10" fill="{bg}" stroke="{fg}" stroke-opacity=".45"/>'
            + text(x + w / 2, y + 14.5, label, 11.5, fg, 700, anchor="middle", extra='letter-spacing=".4"'), w)


def tone_of(status):
    return "ok" if status.startswith("LIVE") else "wip" if "PROGRESS" in status else "info"


# ---------------------------------------------------------------- hero
def hero():
    """Each section returns (svg, top, bottom): what it draws and the y range it uses."""
    b = pane(17, 47, W - 34, 150)
    b += mark(32, 64, 108)
    b += text(160, 100, P["name"], 34, GRANITE, 700)
    aw = int(len(P["alias"]) * 9.5 + 22)
    nx = 160 + int(len(P["name"]) * 20.6) + 14
    b += f'<rect x="{nx}" y="78" width="{aw}" height="26" rx="4" fill="{SAND}" stroke="{SUNSET}"/>'
    b += text(nx + aw / 2, 96, P["alias"], 15, GRANITE, 700, MONO, "middle")
    b += text(160, 130, P["role"], 19, TEAL, 600)
    b += text(160, 156, P["location"], 15, DIM)
    b += f'<circle cx="167" cy="176" r="5" fill="#2E9E2E"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>'
    b += text(180, 181, P["status"], 15, INK, 600)
    tw = (W - 34 - 3 * 10) / 4
    for i, (v, k, src) in enumerate(P["stats"]):
        x = 17 + i * (tw + 10)
        b += f'<rect x="{x:.0f}" y="209" width="{tw:.0f}" height="68" rx="3" fill="#FFFFFF" stroke="{EDGE}"/>'
        b += f'<rect x="{x:.0f}" y="209" width="4" height="68" fill="{[SUNSET, TEAL, SELECT, GRANITE][i]}"/>'
        b += text(x + 16, 238, v, 22, GRANITE, 700)
        b += text(x + 16, 256, k, 12.5, DIM)
        b += text(x + 16, 271, src, 11.5, SELECT, 600)
    b += text(17, 301, P["tagline"], 14.5, INK)
    return b, 47, 308


# ---------------------------------------------------------------- now building
def now():
    n = P["now"]; y = 47; b = ""
    b += text(18, y + 13, n["sub"], 14, DIM); y += 26
    rows = ""
    for name, status, detail, stack in n["rows"]:
        d = wrap(detail, 14.5, W - 80)
        rh = 40 + len(d) * 21 + 24
        rows += pane(17, y, W - 34, rh)
        rows += f'<rect x="17" y="{y}" width="4" height="{rh}" fill="{TEAL if status == "LIVE" else SUNSET}"/>'
        rows += text(34, y + 27, name, 17, GRANITE, 700)
        p, _ = pill(34 + int(len(name) * 10.6) + 16, y + 12, status, tone_of(status)); rows += p
        t, th = lines(34, y + 50, d, 14.5, 21); rows += t
        rows += text(34, y + 50 + th + 2, stack, 12.5, SELECT, 400, MONO)
        y += rh + 8
    return b + rows, 47, y - 8


# ---------------------------------------------------------------- project cards
def projects():
    cw, ch, gap = (W - 34 - 10) // 2, 180, 10
    b = ""; y = 47
    for i, p in enumerate(P["projects"]):
        x = 17 + (i % 2) * (cw + gap)
        if i and i % 2 == 0: y += ch + gap
        b += pane(x, y, cw, ch)
        b += text(x + 14, y + 28, p["name"], 17, GRANITE, 700)
        pw = int(len(p["status"]) * 7.2 + 18)
        pl, _ = pill(x + cw - 14 - pw, y + 13, p["status"], tone_of(p["status"])); b += pl
        t, th = lines(x + 14, y + 56, wrap(p["tag"], 14.5, cw - 48), 14.5, 20); b += t
        my = y + 56 + th + 18
        b += text(x + 14, my, p["metric"], 26, GRANITE, 700)
        b += text(x + 14, my + 21, p["metric_sub"], 12.5, DIM)
        b += f'<line x1="{x + 14}" y1="{y + ch - 34}" x2="{x + cw - 14}" y2="{y + ch - 34}" stroke="{EDGE_SOFT}"/>'
        b += text(x + 14, y + ch - 14, p["stack"], 11.5, SELECT, 400, MONO)
    return b, 47, y + ch


# ---------------------------------------------------------------- github
def github():
    if not DATA.exists(): return None
    g = json.loads(DATA.read_text(encoding="utf-8"))
    days = g.get("days") or []
    if len(days) < 300: return None
    first = datetime.date.fromisoformat(days[0]["d"])
    off = (first.weekday() + 1) % 7                      # column starts on Sunday
    cell, gap, x0, y0 = 11, 3, 58, 96
    b = pane(17, 47, W - 34, 186)
    month_seen, cells = None, ""
    for i, d in enumerate(days):
        col, row = (i + off) // 7, (i + off) % 7
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        cells += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{HEAT[min(4, int(d.get("l", 0)))]}"/>'
        dt = datetime.date.fromisoformat(d["d"])
        if dt.day <= 7 and row == 0 and dt.month != month_seen:
            month_seen = dt.month
            cells += text(x, y0 - 8, dt.strftime("%b"), 11.5, DIM)
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        cells += text(28, y0 + r * (cell + gap) + 10, lab, 11.5, DIM)
    b += text(28, 72, f'{g.get("total", sum(d["c"] for d in days)):,} contributions in the last year', 17, GRANITE, 700)
    lx = W - 190
    b += text(lx - 8, 72, "Less", 11.5, DIM, anchor="end")
    for i, c in enumerate(HEAT):
        b += f'<rect x="{lx + i * 15}" y="62" width="11" height="11" rx="2" fill="{c}"/>'
    b += text(lx + 80, 72, "More", 11.5, DIM)
    b += cells
    joined = (g.get("joined") or "2022")[:4]
    best = max(days, key=lambda d: d["c"])
    active = sum(1 for d in days if d["c"])
    facts = [(f'{g.get("repos", "?")}', "public repos"), (f'{g.get("followers", "?")}', "followers"),
             (f"{active}", "active days"), (f'{best["c"]}', "best day"), (joined, "on GitHub since")]
    fw = (W - 34) / len(facts)
    y = 250
    for i, (v, k) in enumerate(facts):
        x = 17 + i * fw
        b += f'<rect x="{x + 3:.0f}" y="{y - 8}" width="{fw - 6:.0f}" height="46" rx="3" fill="#FFFFFF" stroke="{EDGE}"/>'
        b += text(x + fw / 2, y + 13, v, 18, GRANITE, 700, anchor="middle")
        b += text(x + fw / 2, y + 30, k, 12, DIM, anchor="middle")
    upd = (g.get("checkedAt") or "")[:10]
    b += text(W - 20, y + 60, f"Updated {upd} · refreshed nightly", 11.5, DIM, anchor="end")
    return b, 47, y + 66


# ---------------------------------------------------------------- stack and awards
def stack():
    y = 47; b = ""; rows = ""
    for label, items in P["stack"]:
        ls = wrap(items, 14, W - 34 - 190)
        rh = max(34, len(ls) * 20 + 14)
        rows += f'<rect x="17" y="{y}" width="{W - 34}" height="{rh}" fill="{PANE}" stroke="{EDGE_SOFT}"/>'
        rows += f'<rect x="17" y="{y}" width="158" height="{rh}" fill="{FACE}" stroke="{EDGE_SOFT}"/>'
        rows += text(28, y + 22, label, 14, GRANITE, 700)
        t, _ = lines(188, y + 22, ls, 14, 20); rows += t
        y += rh
    return b + rows, 47, y


def awards():
    y = 47; rows = ""
    for year, title, sub in P["awards"]:
        rows += f'<rect x="17" y="{y}" width="{W - 34}" height="50" fill="{PANE}" stroke="{EDGE_SOFT}"/>'
        rows += f'<rect x="28" y="{y + 13}" width="52" height="24" rx="3" fill="{SAND}" stroke="{SUNSET}"/>'
        rows += text(54, y + 30, year, 13, GRANITE, 700, MONO, "middle")
        rows += text(96, y + 22, title, 15, GRANITE, 700)
        rows += text(96, y + 40, sub, 13, DIM)
        y += 50
    return rows, 47, y


def heading(y, title):
    """A section heading inside the window: bold blue, with a rule that fades out."""
    tw = int(len(title) * 8.7)
    return (text(18, y + 20, title, 16, T_3, 700)
            + f'<rect x="{18 + tw + 12}" y="{y + 13}" width="{W - 36 - tw - 12}" height="2" rx="1" fill="url(#rule)"/>'), 34


def profile():
    """The whole profile as ONE long window: a title bar on top, then every section under its heading."""
    parts, y = [], 47
    def put(sec, gap=16):
        nonlocal y
        svg, top, bottom = sec
        parts.append(f'<g transform="translate(0 {y - top})">{svg}</g>')
        y += bottom - top + gap
    put(hero())
    gh = github()
    sections = [(P["now"]["title"], now()), ("Projects", projects())]
    if gh: sections.append(("GitHub.exe · Atharv5873", gh))
    sections += [("Skills · what I work with", stack()), ("Awards · certificates · education", awards())]
    for title, sec in sections:
        h, hh = heading(y, title); parts.append(h); y += hh
        put(sec)
    defs = (f'<linearGradient id="rule" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{T_2}"/>'
            f'<stop offset=".5" stop-color="{T_HI}"/><stop offset="1" stop-color="{FACE}"/></linearGradient>')
    return window(f'ATHARV.OS · {P["name"]} ({P["alias"]})', W, y + 2, "".join(parts), "w", defs)


def taskbar():
    h = 40
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="devarv.dev taskbar">
<title>Open devarv.dev</title>
<defs><linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5C9CF8"/><stop offset=".1" stop-color="#2A63D8"/><stop offset=".8" stop-color="#2459CC"/><stop offset="1" stop-color="#1A45A8"/></linearGradient>
<linearGradient id="st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FA84F"/><stop offset=".2" stop-color="{START_1}"/><stop offset="1" stop-color="{START_3}"/></linearGradient></defs>
<rect width="{W}" height="{h}" rx="6" fill="url(#tb)"/>
<path d="M0 6 a6 6 0 0 1 6 -6 h92 a20 20 0 0 1 0 {h} h-92 a6 6 0 0 1 -6 -6 z" fill="url(#st)"/>
{mark(10, 7, 24, dark=True)}
{text(40, 26, "start", 18, "#FFFFFF", 700, extra='font-style="italic"')}
<rect x="132" y="6" width="212" height="28" rx="3" fill="#2D6DE2" stroke="#1A45A8"/>
{text(144, 25, "devarv.dev · open the desktop", 13.5, "#FFFFFF", 600)}
<rect x="{W - 250}" y="0" width="250" height="{h}" rx="6" fill="#1575D5"/>
{text(W - 14, 25, "Manali, IN · AI DevOps / Backend", 12.5, "#FFFFFF", 400, anchor="end")}
</svg>
'''


# ---------------------------------------------------------------- data refresh
def fetch():
    def get(url, data=None, headers=None):
        req = urllib.request.Request(url, data=data, headers={"User-Agent": "atharv5873-profile", **(headers or {})})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    g = None
    try:
        g = get("https://devarv.dev/api/github")
    except Exception as e:
        print("devarv.dev/api/github failed:", type(e).__name__)
    if not (g and len(g.get("days") or []) >= 300) and os.environ.get("GITHUB_TOKEN"):
        try:
            q = ('{user(login:"Atharv5873"){createdAt followers{totalCount} '
                 'repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount} '
                 'contributionsCollection{contributionCalendar{totalContributions '
                 'weeks{contributionDays{date contributionCount contributionLevel}}}}}}')
            r = get("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                    {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
            u = r["data"]["user"]; cal = u["contributionsCollection"]["contributionCalendar"]
            lv = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
            g = {"login": "Atharv5873", "repos": u["repositories"]["totalCount"], "followers": u["followers"]["totalCount"],
                 "joined": u["createdAt"], "total": cal["totalContributions"],
                 "days": [{"d": d["date"], "c": d["contributionCount"], "l": lv.get(d["contributionLevel"], 0)}
                          for w in cal["weeks"] for d in w["contributionDays"]]}
        except Exception as e:
            print("GitHub GraphQL failed:", type(e).__name__)
            g = None
    if g and len(g.get("days") or []) >= 300:
        g["checkedAt"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        keep = {k: g.get(k) for k in ("login", "repos", "followers", "joined", "total", "days", "checkedAt")}
        if DATA.exists():                      # nothing but the timestamp changed: leave the file alone
            old = json.loads(DATA.read_text(encoding="utf-8"))
            if all(old.get(k) == keep[k] for k in ("repos", "followers", "total", "days")):
                print("stats unchanged"); return
        DATA.parent.mkdir(exist_ok=True)
        DATA.write_text(json.dumps(keep, separators=(",", ":")), encoding="utf-8")
        print("stats refreshed:", keep["total"], "contributions")
    else:
        print("no fresh stats; keeping the existing data file")


def main():
    if "--fetch" in sys.argv: fetch()
    ASSETS.mkdir(exist_ok=True)
    out = {"profile.svg": profile(), "taskbar.svg": taskbar()}
    for old in ("hero", "now", "stack", "awards", "github", *(p["file"] for p in P["projects"])):
        (ASSETS / f"{old}.svg").unlink(missing_ok=True)      # the separate windows this file used to draw
    for name, svg in out.items():
        (ASSETS / name).write_text(svg, encoding="utf-8")
    print("wrote", ", ".join(sorted(out)))


if __name__ == "__main__":
    main()
