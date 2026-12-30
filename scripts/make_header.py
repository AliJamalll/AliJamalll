"""Writes assets/header.svg: name, rotating role line and three animated app screens."""
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
W, H = 830, 340
PW, PH = 136, 278

def phone(cx, cy, rot, body, delay):
    return f'''<g transform="translate({cx} {cy}) rotate({rot})"><g class="up" style="animation-delay:{delay}s"><g transform="translate({-PW/2} {-PH/2})">
<rect x="-7" y="-7" width="{PW+14}" height="{PH+14}" rx="27" fill="#05080f" stroke="#3b4a66" stroke-width="1.5"/>
<g clip-path="url(#scr)">{body}<rect x="{PW/2-19}" y="8" width="38" height="11" rx="5.5" fill="#05080f"/><rect x="{PW/2-22}" y="{PH-8}" width="44" height="3" rx="1.5" fill="#fff" opacity=".7"/></g></g></g></g>'''

# --- football scouting
pitch = f'''<rect width="{PW}" height="{PH}" fill="#0c7a43"/>''' + "".join(f'<rect y="{i*48}" width="{PW}" height="24" fill="#0a6d3b"/>' for i in range(6)) + f'''
<g fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.6"><path d="M0 116H{PW}"/><circle cx="68" cy="116" r="25"/><path d="M34 0V36H102V0"/></g>
<path d="M20 172C50 150 40 105 74 98S104 60 74 30" fill="none" stroke="#ffe14d" stroke-width="2.4" stroke-dasharray="5 5"/>
<g fill="#fff"><circle cx="20" cy="172" r="7"/><circle cx="76" cy="98" r="7"/></g><g fill="#ff5a5f"><circle cx="104" cy="70" r="7"/><circle cx="42" cy="66" r="7"/></g>
<circle r="4.6" fill="#fff" stroke="#111" stroke-width="1.4"><animateMotion dur="3.6s" repeatCount="indefinite" path="M20 172C50 150 40 105 74 98S104 60 74 30" keyPoints="0;1;1" keyTimes="0;.7;1" calcMode="linear"/></circle>
<path d="M0 196H{PW}V{PH}H0Z" fill="#07130d"/><circle cx="24" cy="218" r="12" fill="#ffe14d"/><path d="M24 211a4 4 0 1 1 0 8a4 4 0 1 1 0-8M16 227a8 7 0 0 1 16 0" fill="#07130d"/>
<text x="43" y="215" font-size="11" font-weight="700" fill="#fff">Striker</text><text x="43" y="228" font-size="9" fill="#9fc7b1">Pace</text>
<rect x="43" y="235" width="80" height="6" rx="3" fill="#1d3a2a"/><rect class="grow" x="43" y="235" width="66" height="6" rx="3" fill="#ffe14d"/>
<rect x="43" y="248" width="80" height="6" rx="3" fill="#1d3a2a"/><rect class="grow" style="animation-delay:.3s" x="43" y="248" width="48" height="6" rx="3" fill="#4be08a"/>'''
# --- cafe ordering
def item(y, c, n, p):
    return f'<rect x="10" y="{y}" width="116" height="34" rx="9" fill="#fff"/><circle cx="28" cy="{y+17}" r="10" fill="{c}"/><text x="45" y="{y+15}" font-size="9.5" font-weight="700" fill="#3a2418">{n}</text><text x="45" y="{y+27}" font-size="9" fill="#a07a62">{p}</text><circle cx="112" cy="{y+17}" r="8" fill="#e8713a"/><path d="M108 {y+17}h8M112 {y+13}v8" stroke="#fff" stroke-width="1.6"/>'
cafe = f'''<rect width="{PW}" height="{PH}" fill="#fbf1e6"/><path d="M0 0H{PW}V112Q68 134 0 112Z" fill="#e8713a"/>
<text x="68" y="38" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">Order ahead</text>
<g transform="translate(68 84)"><ellipse cy="27" rx="36" ry="6" fill="#c4561f"/><path d="M-25-10H25L20 18Q18 26 9 26H-9Q-18 26-20 18Z" fill="#fff"/><path d="M24-4q15 0 12 11q-3 9-15 7" fill="none" stroke="#fff" stroke-width="5"/><ellipse cy="-10" rx="25" ry="6" fill="#6b3d22"/>
<g fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"><path class="st" d="M-9-19q-5-5 0-9"/><path class="st" style="animation-delay:.5s" d="M1-19q-5-5 0-9"/><path class="st" style="animation-delay:1s" d="M11-19q-5-5 0-9"/></g></g>
{item(138,"#6b3d22","Latte","Large")}{item(177,"#d9a05b","Croissant","Butter")}
<g class="pulse"><rect x="10" y="222" width="116" height="34" rx="12" fill="#3a2418"/><text x="68" y="243" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">Place order</text></g>'''
# --- wallet stamp card
stamps = "".join(f'<circle cx="{25+c*21.5:.1f}" cy="{98+r*25}" r="8.5" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.4"/>' +
    (f'<g transform="translate({25+c*21.5:.1f} {98+r*25})"><g class="stamp" style="animation-delay:{(r*5+c)*.38:.2f}s"><circle r="8.5" fill="#fff"/><path d="M-3.8 0l2.8 3l5-6" fill="none" stroke="#4a3df0" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g></g>' if r*5+c < 8 else "") for r in range(2) for c in range(5))
import random; random.seed(4)
qr = "".join(f'<rect x="{41+i*6}" y="{179+j*6}" width="6.2" height="6.2"/>' for i in range(9) for j in range(9) if random.random() < .5 and not ((i < 3 or i > 5) and j < 3) and not (i < 3 and j > 5))
qr += "".join(f'<path fill-rule="evenodd" d="M{x} {y}h18v18h-18zM{x+4} {y+4}v10h10v-10z"/><rect x="{x+6.5}" y="{y+6.5}" width="5" height="5"/>' for x, y in ((41, 179), (77, 179), (41, 215)))
wallet = f'''<rect width="{PW}" height="{PH}" fill="#0b0b1c"/><rect x="8" y="32" width="120" height="228" rx="13" fill="#4a3df0"/><path d="M8 72H128V45Q128 32 115 32H21Q8 32 8 45Z" fill="#6a5fff"/>
<text x="20" y="57" font-size="11.5" font-weight="700" fill="#fff">Loyalty card</text>{stamps}<text x="20" y="154" font-size="9.5" fill="#dcd9ff">10 stamps, 1 free gift</text>
<rect x="33" y="171" width="70" height="70" rx="8" fill="#fff"/><g fill="#14123a">{qr}</g>'''

roles = ["Flutter developer", "Apps on iOS and Android", "Backends with Node.js"]
rl = "".join(f'<text class="role" style="animation-delay:{i*3-9}s" x="44" y="206" font-size="25" fill="#7fd4ff">{r}</text>' for i, r in enumerate(roles))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Ali Jamal, Flutter developer, beside three app screens: football scouting, cafe ordering and a wallet loyalty card">
<style>text{{font-family:{F}}}.up{{animation:up .9s cubic-bezier(.2,.8,.2,1) both}}@keyframes up{{from{{transform:translateY(90px);opacity:0}}}}
.role{{opacity:0;animation:role 9s linear infinite}}@keyframes role{{0%{{opacity:0;transform:translateY(8px)}}4%,30%{{opacity:1;transform:none}}34%,100%{{opacity:0;transform:translateY(-8px)}}}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow 3.6s ease-out infinite}}@keyframes grow{{0%{{transform:scaleX(0)}}35%,100%{{transform:none}}}}
.st{{animation:st 2.4s ease-in-out infinite}}@keyframes st{{0%{{opacity:0;transform:translateY(5px)}}50%{{opacity:.95}}100%{{opacity:0;transform:translateY(-6px)}}}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pu 2.4s ease-in-out infinite}}@keyframes pu{{50%{{transform:scale(.95)}}}}
.stamp{{animation:sp 6s ease-out infinite both}}@keyframes sp{{0%{{transform:scale(2.2);opacity:0}}5%,90%{{transform:none;opacity:1}}100%{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.role:first-of-type{{opacity:1}}}}</style>
<defs><clipPath id="scr"><rect width="{PW}" height="{PH}" rx="20"/></clipPath><clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="#0a1a35"/><circle cx="614" cy="200" r="250" fill="#0f2850"/><circle cx="614" cy="200" r="165" fill="#15366b"/>
<text x="44" y="112" font-size="25" fill="#b9c8e4">Hi, I'm</text><text x="42" y="164" font-size="55" font-weight="800" fill="#fff" letter-spacing="-1">Ali Jamal</text>
<g>{rl}</g><text x="44" y="246" font-size="17" fill="#b9c8e4">Qimma Soft, Egypt</text>
{phone(493, 206, -9, pitch, .15)}{phone(735, 206, 9, wallet, .3)}{phone(614, 186, 0, cafe, .45)}</g></svg>'''
open("assets/header.svg", "w").write(svg)
