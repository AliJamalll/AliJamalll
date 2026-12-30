"""Turns a photo into assets/portrait.svg, drawn line by line. Run locally:
    python3 scripts/make_portrait.py photo.jpg     (needs numpy, pillow, opencv-python)
CROP and the outlines below are measured on the current photo at 1242 px wide."""
import sys, numpy as np, cv2
from html import escape
from PIL import Image, ImageOps
CROP = (352, 425, 1242, 1418)
OUT = [(60,2208),(60,1560),(180,1390),(420,1305),(540,1300),(690,1225),(655,1120),(610,1085),(590,940),(545,810),(590,770),(605,640),(690,490),(800,455),(930,480),(1040,620),(1075,710),(1100,840),(1145,880),(1140,1010),(1090,1030),(1090,1200),(1130,1235),(1242,1330),(1242,2208)]
CORE = [(200,2208),(200,1480),(560,1400),(720,1290),(690,1150),(640,1040),(625,900),(620,780),(640,640),(720,520),(820,490),(920,520),(1010,640),(1050,760),(1080,900),(1060,1030),(1060,1200),(1120,1300),(1210,1400),(1210,2208)]
C, R, W, H = 176, 108, 460, 512
CW, RH, X0, Y0 = 2.5, 4.55, 10, 11
RAMP = " .:-=+*ocs#%@"
COL = ["#2a5a92", "#3b86c8", "#4cc3ff", "#93dcff", "#eaf8ff"]

im = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); im = im.resize((1242, round(im.height*1242/im.width)))
a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
m = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
grow = np.zeros_like(m); cv2.fillPoly(grow, [np.array(OUT)], 1); grow = cv2.dilate(grow, np.ones((25, 25)))
m[grow > 0] = cv2.GC_PR_FGD; core = np.zeros_like(m); cv2.fillPoly(core, [np.array(CORE)], 1); m[core > 0] = cv2.GC_FGD
cv2.grabCut(a, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
fg = ((m == 1) | (m == 3)).astype(np.uint8)
fg = cv2.morphologyEx(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((9, 9))), cv2.MORPH_CLOSE, np.ones((15, 15)))
g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
x0, y0, x1, y1 = CROP; g, fg = g[y0:y1, x0:x1], fg[y0:y1, x0:x1]
v = g[fg > 0]; lo, hi = np.percentile(v, (2, 98)); n = np.clip((g-lo)/(hi-lo), 0, 1)
n = n**.78
eq = cv2.createCLAHE(1.6, (4, 4)).apply((n*255).astype(np.uint8))/255.
n = .65*n+.35*eq
n = np.clip(n+1.5*(n-cv2.GaussianBlur(n, (0, 0), 7))+.5*(n-cv2.GaussianBlur(n, (0, 0), 28)), 0, 1)
n = np.clip((n-.10)/.84, 0, 1); n = n*n*(3-2*n)*.6+n*.4                # deepen glasses and beard, lift lit skin
small = lambda z: cv2.resize(z.astype(np.float32), (C, R), interpolation=cv2.INTER_AREA)
B, M = small(n), small(fg)
B = np.where(M > .45, np.clip(.17+.83*np.clip(B, 0, 1)**.9, 0, 1), 0)

rows = []
for r in range(R):
    s, run, cur = "", "", None
    for c in range(C):
        b = B[r, c]; ch = RAMP[int(np.ceil(b*(len(RAMP)-1)))] if b else " "
        k = min(int(b*5), 4) if ch != " " else cur
        if k != cur:
            s += (f'<tspan class="k{cur}">{run}</tspan>' if cur is not None else run); run, cur = "", k
        run += "\u00a0" if ch == " " else escape(ch)
    s += f'<tspan class="k{cur}">{run}</tspan>' if cur is not None else run
    y = Y0+r*RH
    if B[r].any():
        rows.append(f'<text x="{X0}" y="{y+3.8:.2f}" textLength="{C*CW:.1f}">{s}</text><g class="w" style="animation-delay:{r*.038:.2f}s"><rect y="{y-.6:.2f}" width="{W}" height="{RH+.7:.2f}" fill="#0a1a35"/><rect y="{y:.2f}" width="4" height="{RH-.6:.2f}" fill="#eaf8ff"/></g>')
css = "".join(f".k{i}{{fill:{c}}}" for i, c in enumerate(COL))
open("assets/portrait.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Portrait of Ali Jamal drawn in text characters"><style>text{{font:700 4.2px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;white-space:pre}}{css}.w{{transform:translateX({W}px);animation:w 20s linear infinite backwards}}@keyframes w{{0%{{transform:translateX(0)}}6%,100%{{transform:translateX({W}px)}}}}@media(prefers-reduced-motion:reduce){{.w{{animation:none}}}}</style><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#0a1a35"/>{"".join(rows)}</g></svg>''')
