"""Reads public GitHub data and writes the live cards in assets/.
Standard library only. Exits with an error, writing nothing, if the data can't be read."""
import datetime as dt, json, os, re, sys, urllib.request
from collections import Counter
from html import escape
USER = "AliJamalll"
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
BG, INK, DIM, TRACK, ACC = "#0a1a35", "#ffffff", "#b9c8e4", "#17305a", "#4cc3ff"
PAL = [TRACK, "#1c5c8f", "#2489c9", "#4cc3ff", "#b5e9ff"]
LANG = {"Dart": "#4cc3ff", "JavaScript": "#ffd54a", "TypeScript": "#5b8dff", "C++": "#ff6f91", "Java": "#ff9f43", "HTML": "#ff7043",
        "Python": "#7ed67e", "Swift": "#ff8a5c", "Kotlin": "#b18cff", "CSS": "#9c7bff", "Other": "#7d8db0"}

def get(url, api=False):
    h = {"Accept": "application/vnd.github+json"} if api else {}
    if api and os.environ.get("GITHUB_TOKEN"): h["Authorization"] = "Bearer "+os.environ["GITHUB_TOKEN"]
    body = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read().decode()
    return json.loads(body) if api else body

def parse(html):
    tips = {}
    for i, t in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)<', html):
        m = re.match(r"\s*([\d,]+) contribution", t); tips[i] = int(m[1].replace(",", "")) if m else 0
    out = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag)); out[a["data-date"]] = (tips.get(a.get("id"), 0), int(a.get("data-level", 0)))
    return out

def svg(w, h, label, body, inset=0, side=""):
    vh = h+(12 if inset else 0)  # transparent gap, so cards stacked on a phone don't touch
    x = inset if side == "r" else 0
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {vh}" width="{w}" height="{vh}" role="img" aria-label="{escape(label)}"><style>text{{font-family:{F};fill:{INK}}}.d{{fill:{DIM}}}.c{{animation:f .5s ease-out both}}@keyframes f{{from{{opacity:0;transform:translateY(-10px)}}}}.b{{transform-box:fill-box;transform-origin:bottom;animation:b .7s ease-out both}}@keyframes b{{from{{transform:scaleY(0)}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><rect x="{x}" width="{w-inset}" height="{h}" rx="14" fill="{BG}"/><g transform="translate({x} 0)">{body}</g></svg>'''

def heatmap(days):
    items = sorted(days.items()); first = dt.date.fromisoformat(items[0][0]); start = first-dt.timedelta(days=(first.weekday()+1) % 7)
    s, seen, lastx, p = [], None, -99, 14.2
    for k, (n, l) in items:
        d = dt.date.fromisoformat(k); w, r = divmod((d-start).days, 7); x = 52+w*p
        if k[:7] != seen:
            if x-lastx > 32 and x < 790: s.append(f'<text x="{x:.1f}" y="70" font-size="12" class="d">{d:%b}</text>'); lastx = x
            seen = k[:7]
        s.append(f'<rect class="c" style="animation-delay:{(w+r*2)*.02:.2f}s" x="{x:.1f}" y="{80+r*p:.1f}" width="11.4" height="11.4" rx="3" fill="{PAL[min(l, 4)]}"/>')
    s += [f'<text x="22" y="{80+r*p+10:.1f}" font-size="11" class="d">{n}</text>' for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri"))]
    tot = sum(n for n, _ in days.values())
    s.append(f'<text x="24" y="38" font-size="19" font-weight="700">Last 12 months</text><text x="806" y="38" font-size="17" text-anchor="end" class="d">{tot:,} contributions</text>')
    return svg(830, 200, f"{tot} contributions in the last 12 months", "".join(s))

def activity(alld, repos):
    keys = sorted(alld); tot = sum(alld.values()); best = run = 0; prev = None
    for k in keys:
        d = dt.date.fromisoformat(k)
        run = (run+1 if prev and (d-prev).days == 1 else 1) if alld[k] else 0
        prev, best = d, max(best, run)
    first = next((k for k in keys if alld[k]), keys[-1]); active = sum(1 for v in alld.values() if v)
    q = Counter(); 
    for k, v in alld.items():
        if k >= first[:4]: q[(int(k[:4]), (int(k[5:7])-1)//3)] += v
    s = [f'<text x="24" y="38" font-size="19" font-weight="700">All my activity</text><text x="386" y="38" font-size="14" text-anchor="end" class="d">since {first[:4]}</text>']
    for i, (n, t) in enumerate(((tot, "contributions"), (active, "active days"), (best, "day best streak"))):
        x = (24, 158, 272)[i]; s.append(f'<text x="{x}" y="86" font-size="34" font-weight="800" style="fill:{ACC if i == 0 else INK}">{n:,}</text><text x="{x}" y="106" font-size="13.5" class="d">{t}</text>')
    qs = sorted(q); m = max(q.values()) or 1; bw = 362/len(qs)
    for i, k in enumerate(qs):
        h = max(2, q[k]/m*70); s.append(f'<rect class="b" style="animation-delay:{i*.04:.2f}s" x="{24+i*bw:.1f}" y="{202-h:.1f}" width="{bw-3:.1f}" height="{h:.1f}" rx="3" fill="{ACC if q[k] else TRACK}"/>')
        if k[1] == 0: s.append(f'<text x="{24+i*bw:.1f}" y="221" font-size="12.5" class="d">{k[0]}</text>')
    return svg(415, 236, f"{tot} contributions since {first[:4]}, {active} active days, longest streak {best} days", "".join(s), 5, "l")

def languages(repos):
    c = Counter(r["language"] for r in repos if r["language"]); top = c.most_common(5); rest = sum(c.values())-sum(n for _, n in top)
    if rest: top.append(("Other", rest))
    tot = sum(c.values()) or 1
    s = [f'<text x="24" y="38" font-size="19" font-weight="700">Languages</text><text x="386" y="38" font-size="14" text-anchor="end" class="d">{len(repos)} public projects</text>']; x = 24
    for i, (l, n) in enumerate(top):
        w = 362*n/tot; col = LANG.get(l, "#7d8db0"); s.append(f'<rect x="{x:.1f}" y="60" width="{max(w-3, 2):.1f}" height="16" rx="4" fill="{col}"/>'); x += w
        yy = 106+i*22; s.append(f'<circle cx="30" cy="{yy-5}" r="5.5" fill="{col}"/><text x="46" y="{yy}" font-size="15.5">{escape(l)}</text><text x="386" y="{yy}" font-size="15" text-anchor="end" class="d">{n} project{"s" if n != 1 else ""}</text>')
    return svg(415, 236, "Main language of public projects: "+", ".join(f"{l} {n}" for l, n in top), "".join(s), 5, "r")

def recent(repos):
    rs = sorted((r for r in repos if r["name"].lower() != USER.lower()), key=lambda r: r["pushed_at"], reverse=True)[:6]
    s = ['<text x="24" y="38" font-size="19" font-weight="700">Latest pushes</text>']
    for i, r in enumerate(rs):
        x, y = 24+(i % 2)*396, 56+(i//2)*62; l = r["language"] or "Other"; d = dt.date.fromisoformat(r["pushed_at"][:10])
        s.append(f'<g class="c" style="animation-delay:{i*.1:.1f}s"><rect x="{x}" y="{y}" width="386" height="52" rx="10" fill="{TRACK}"/><circle cx="{x+22}" cy="{y+26}" r="7" fill="{LANG.get(l, "#7d8db0")}"/><text x="{x+42}" y="{y+23}" font-size="16.5" font-weight="700">{escape(r["name"][:30])}</text><text x="{x+42}" y="{y+41}" font-size="13" class="d">{escape(r["language"] or "Mixed")}</text><text x="{x+370}" y="{y+32}" font-size="13.5" text-anchor="end" class="d">{d.day} {d:%b %Y}</text></g>')
    return svg(830, 56+(len(rs)+1)//2*62+10, "Latest pushed projects: "+", ".join(r["name"] for r in rs), "".join(s))

def write(year, alld, repos):
    os.makedirs("data", exist_ok=True); os.makedirs("assets", exist_ok=True)
    out = {"contributions": heatmap(year), "activity": activity(alld, repos), "languages": languages(repos), "recent": recent(repos)}
    for k, v in out.items(): open(f"assets/{k}.svg", "w").write(v)
    json.dump({"total": sum(alld.values()), "days": {k: v for k, v in sorted(alld.items()) if v}}, open("data/contributions.json", "w"), indent=0)

if __name__ == "__main__":
    base = f"https://github.com/users/{USER}/contributions"; year = parse(get(base))
    if len(year) < 300: sys.exit(f"Only {len(year)} days found; GitHub's markup may have changed.")
    if any(l for _, l in year.values()) and not any(n for n, _ in year.values()): sys.exit("Counts missing from GitHub's page.")
    user = get(f"https://api.github.com/users/{USER}", True); today = max(year); alld = {}
    for y in range(int(user["created_at"][:4]), int(today[:4])+1):
        alld.update({k: n for k, (n, _) in parse(get(f"{base}?from={y}-01-01&to={y}-12-31")).items() if k <= today})
    alld.update({k: n for k, (n, _) in year.items()})
    repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner", True) if not r["fork"] and not r["private"]]
    for r in repos:  # Flutter generates C++/HTML/Swift runner files that can outweigh the Dart code
        if r["language"] and r["language"] != "Dart":
            langs = get(r["languages_url"], True)
            if "Dart" in langs: print(r["name"], langs); r["language"] = "Dart"
    write(year, alld, repos); print(sum(alld.values()), "contributions,", len(repos), "repos")
