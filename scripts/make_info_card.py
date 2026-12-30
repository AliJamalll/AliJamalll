"""Writes assets/info-card.svg. Edit ROWS, then run: python3 scripts/make_info_card.py"""
from html import escape
ROWS = [
    ("Ali Jamal",),
    ("Now", "Flutter Developer @ Qimma Soft"),
    ("Study", "Computer Science, Arish University"),
    None,
    ("Stack",),
    ("Mobile", "Flutter, Dart, Cubit, Clean Architecture"),
    ("Backend", "NestJS, Express, Redis, BullMQ"),
    None,
    ("Highlights",),
    ("Scout", "Football scouting, on App Store + Play"),
    ("Almatary", "Offline-first sales app for PepsiCo"),
    ("ORA Cafe", "Mobile ordering with POS integration"),
    ("StampPass", "Loyalty cards in Apple/Google Wallet"),
]
W, H, BG, LINE, INK, DIM, ACC = 480, 404, "#0d1117", "#30363d", "#c9d1d9", "#8b949e", "#39d353"
F = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
out, y, n = [], 64, 0
for r in ROWS:
    if r is None:
        y += 13; continue
    st = f'class="l" style="animation-delay:{.3+n*.13:.2f}s"'; n += 1
    if len(r) == 1:
        out.append(f'<g {st}><text x="22" y="{y}" fill="{ACC}" font-weight="700">{escape(r[0])}</text><path d="M{32+len(r[0])*8} {y-4}H{W-22}" stroke="{LINE}"/></g>')
    else:
        out.append(f'<g {st}><text x="22" y="{y}" fill="{DIM}">{escape(r[0])}</text><text x="114" y="{y}" fill="{INK}">{escape(r[1])}</text></g>')
    y += 27
open("assets/info-card.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Ali Jamal, info card"><style>text{{font-family:{F};font-size:13.2px}}.l{{animation:s .5s ease-out both}}@keyframes s{{from{{opacity:0;transform:translateX(-12px)}}}}@media(prefers-reduced-motion:reduce){{.l{{animation:none}}}}</style><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="8" fill="{BG}" stroke="{LINE}"/><path d="M0 34H{W}" stroke="{LINE}"/><circle cx="20" cy="17" r="5" fill="{LINE}"/><circle cx="37" cy="17" r="5" fill="{LINE}"/><circle cx="54" cy="17" r="5" fill="{ACC}"/><text x="{W/2:.0f}" y="22" text-anchor="middle" fill="{DIM}">ali@github: ~</text>{"".join(out)}</svg>''')
