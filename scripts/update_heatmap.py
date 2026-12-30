"""Fetches the public contribution calendar and writes assets/contributions.svg.
Standard library only. Exits with an error, writing nothing, if GitHub's page can't be read."""
import datetime as dt, json, os, re, sys, urllib.request
URL = "https://github.com/users/AliJamalll/contributions"

def fetch():
    return urllib.request.urlopen(URL, timeout=30).read().decode()

def parse(html):
    tips = {}
    for i, t in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)<', html):
        m = re.match(r"\s*([\d,]+) contribution", t); tips[i] = int(m[1].replace(",", "")) if m else 0
    days = []
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        days.append({"date": a["data-date"], "level": int(a.get("data-level", 0)), "count": tips.get(a.get("id"), 0)})
    return sorted(days, key=lambda d: d["date"])

def render(days):
    pal = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]; ink, dim, line = "#c9d1d9", "#8b949e", "#30363d"
    first = dt.date.fromisoformat(days[0]["date"]); start = first-dt.timedelta(days=(first.weekday()+1) % 7)
    x0, y0, p, s, seen, lastx = 40, 34, 14.6, [], None, -99
    for d in days:
        day = dt.date.fromisoformat(d["date"]); w, r = divmod((day-start).days, 7); x = x0+w*p
        if day.strftime("%Y%m") != seen:
            if x-lastx > 32 and x < 795: s.append(f'<text x="{x:.1f}" y="22" class="d">{day:%b}</text>'); lastx = x
            seen = day.strftime("%Y%m")
        s.append(f'<rect class="c" style="animation-delay:{(w+r*2)*.022:.2f}s" x="{x:.1f}" y="{y0+r*p:.1f}" width="11.6" height="11.6" rx="2.5" fill="{pal[min(d["level"], 4)]}"/>')
    for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")): s.append(f'<text x="10" y="{y0+r*p+10:.1f}" class="d">{n}</text>')
    s += [f'<rect x="{708+i*15}" y="150" width="11.6" height="11.6" rx="2.5" fill="{c}"/>' for i, c in enumerate(pal)]
    tot = sum(d["count"] for d in days)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 830 178" width="830" height="178" role="img" aria-label="{tot} GitHub contributions in the last year"><style>text{{font:11px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;fill:{ink}}}.d{{fill:{dim}}}.c{{animation:f .45s ease-out both}}@keyframes f{{from{{opacity:0;transform:translateY(-14px)}}}}@media(prefers-reduced-motion:reduce){{.c{{animation:none}}}}</style><rect x=".5" y=".5" width="829" height="177" rx="8" fill="#0d1117" stroke="{line}"/>{"".join(s)}<text x="{x0}" y="160">{tot:,} contributions in the last year</text><text x="676" y="160" class="d">Less</text><text x="788" y="160" class="d">More</text></svg>'''

if __name__ == "__main__":
    days = parse(fetch())
    if len(days) < 300: sys.exit(f"Only {len(days)} days found; GitHub's markup may have changed.")
    if not sum(d["count"] for d in days) and any(d["level"] for d in days): sys.exit("Counts missing from GitHub's page.")
    os.makedirs("data", exist_ok=True)
    json.dump(days, open("data/contributions.json", "w"), indent=0)
    open("assets/contributions.svg", "w").write(render(days))
    print(len(days), "days,", sum(d["count"] for d in days), "contributions")
