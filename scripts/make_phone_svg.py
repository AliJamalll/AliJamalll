"""Renders a rotating 3D phone as ASCII frames -> assets/phone.svg. Needs numpy.
Run locally only when you want to change the art."""
import numpy as np
from html import escape
C, R, N, DUR, SS = 80, 47, 48, 7.2, 3
W, H, CW, RH = 350, 404, 4.2, 8
HX, HY, HZ, RAD = .55, .95, .055, .13            # phone half-size and corner radius
L = np.array([-.45, .65, .75]); L /= np.linalg.norm(L)
RAMP = " .:-=+*cs#%@"
GLYPH = {"A": ["01110","10001","10001","11111","10001","10001","10001"],
         "L": ["10000","10000","10000","10000","10000","10000","11111"],
         "I": ["111","010","010","010","010","010","111"]}

def rr(x, y, cx, cy, hx, hy, r):
    qx, qy = abs(x-cx)-hx+r, abs(y-cy)-hy+r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r

def sdf(p):
    d = rr(p[..., 0], p[..., 1], 0, 0, HX, HY, RAD); z = abs(p[..., 2])-HZ
    e = .02
    return np.minimum(np.maximum(d+e, z+e), 0)+np.hypot(np.maximum(d+e, 0), np.maximum(z+e, 0))-e

def screen(x, y):
    """front face: (brightness, is_green)"""
    b = np.full(x.shape, .07); g = np.zeros(x.shape, bool)
    def put(m, v, c=False): b[m] = v; g[m] = c
    put(rr(x, y, 0, .80, .13, .030, .03) < 0, .6)               # camera island
    cx = -.405; s = .054                                          # ALI
    for ch in "ALI":
        for r, row in enumerate(GLYPH[ch]):
            for c, v in enumerate(row):
                if v == "1": put((x >= cx+c*s) & (x < cx+(c+1)*s) & (y <= .64-r*.052) & (y > .64-(r+1)*.052), 1, True)
        cx += (len(GLYPH[ch][0])+1.6)*s
    for i, (ind, ln, c) in enumerate([(0,.38,0),(.08,.56,1),(.08,.36,0),(.16,.44,0),(.08,.26,1),(0,.14,0)]):
        put((x > -.41+ind) & (x < -.41+ind+ln) & (abs(y-(.13-i*.098)) < .021), .62, bool(c))
    put(rr(x, y, 0, -.63, .41, .085, .08) < 0, .95, True)        # button
    put(rr(x, y, 0, -.63, .12, .02, .02) < 0, .12)
    put(rr(x, y, 0, -.83, .14, .014, .014) < 0, .6)              # home bar
    return b, g

def back(x, y):
    b = np.full(x.shape, .0); g = np.zeros(x.shape, bool)
    m = rr(x, y, .20, .62, .19, .22, .08) < 0; b[m] = .22
    for px, py in ((.12, .72), (.12, .53), (.29, .625)):
        d = np.hypot(x-px, y-py); b[d < .085] = .55; b[d < .05] = -.5
    s = .06; cx = -.14                                            # A mark
    for r, row in enumerate(GLYPH["A"]):
        for c, v in enumerate(row):
            if v == "1":
                m = (x >= cx+c*s) & (x < cx+(c+1)*s) & (y <= -.05-r*.06) & (y > -.05-(r+1)*.06); b[m] = .6; g[m] = True
    return b, g

def frame(th):
    c, s = np.cos(th), np.sin(th); t = .16
    Ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    Rx = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
    M = Rx @ Ry                                                   # object -> world
    w, h = C*SS, R*SS
    asp = (C*CW)/(R*RH)
    X, Y = np.meshgrid(((np.arange(w)+.5)/w*2-1)*asp*1.16, (1-(np.arange(h)+.5)/h*2)*1.16)
    ro = np.array([0, 0, 5.]); rd = np.stack([X, Y, np.full_like(X, -5.)], -1); rd /= np.linalg.norm(rd, axis=-1, keepdims=True)
    o, d = ro @ M, rd @ M                                         # to object space
    T = np.full(X.shape, 3.6); hit = np.zeros(X.shape, bool)
    for _ in range(60):
        q = sdf(o+d*T[..., None]); hit |= q < .003; T = np.where(hit | (T > 7), T, T+q)
    p = o+d*T[..., None]; hit &= T < 7
    n = np.stack([sdf(p+np.eye(3)[i]*.004)-sdf(p-np.eye(3)[i]*.004) for i in range(3)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-9
    nw = n @ M.T; dif = np.clip(nw @ L, 0, 1)
    hv = L-rd; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); sp = np.clip((nw*hv).sum(-1), 0, 1)**24
    b = .30+.45*dif+.6*sp; g = np.zeros(X.shape, bool)
    face = rr(p[..., 0], p[..., 1], 0, 0, HX-.045, HY-.045, RAD-.03) < 0
    f = face & (n[..., 2] > .9); sb, sg = screen(p[..., 0], p[..., 1])
    glare = .10*(abs(p[..., 0]*.9+p[..., 1]*.5-.9*np.sin(th)) < .12)
    b = np.where(f, sb+glare, b); g |= f & sg
    bk = (n[..., 2] < -.9); bb, bg = back(-p[..., 0], p[..., 1])
    b = np.where(bk, .20+.22*dif+.35*sp+bb, b); g |= bk & bg
    b = np.where(hit, np.clip(b, .08, 1), 0); g &= hit
    # orbiting ring of dots, passes behind and in front
    B = b.reshape(R, SS, C, SS).mean((1, 3)); G = (g*b).reshape(R, SS, C, SS).mean((1, 3)) > .5*B
    G &= B > 0; cov = hit.reshape(R, SS, C, SS).mean((1, 3)); 
    for k in range(110):
        a = k/110*2*np.pi; tail = ((a-th*2)/(2*np.pi)) % 1
        q = np.array([.93*np.cos(a), .20*np.sin(a)-.30*np.cos(a)*.6, .93*np.sin(a)])
        px = q[0]/(asp*1.16); py = (q[1]-q[2]*.10)/1.16
        i, j = int((1-py)/2*R), int((px+1)/2*C)
        if 0 <= i < R and 0 <= j < C and (q[2] > 0 or cov[i, j] < .2):
            v = .16+.84*max(0, 1-tail*3.0)
            if v > B[i, j] or q[2] > 0 and v > .3: B[i, j] = v; G[i, j] = v > .3
    return B, G

def rows(B, G):
    out = []
    for r in range(R):
        idx = np.clip(np.ceil(B[r]**.85*(len(RAMP)-1)), 0, len(RAMP)-1).astype(int)
        if not idx.any(): continue
        # colour buckets: a=accent, d=dim, plain=light
        cl = ["a" if G[r, c] else ("d" if B[r, c] < .34 else "") for c in range(C)]
        run, s, cur = "", "", None
        for c in range(C):
            ch = RAMP[idx[c]]; k = cur if ch == " " and cur is not None else cl[c]
            if k != cur:
                if run: s += f'<tspan class="{cur}">{run}</tspan>' if cur else run
                run, cur = "", k
            run += "\u00a0" if ch == " " else escape(ch)
        s += f'<tspan class="{cur}">{run}</tspan>' if cur else run
        out.append(f'<text x="7" y="{14+r*RH+6}" textLength="{C*CW:.0f}">{s}</text>')
    return "".join(out)

def build():
    fr = []
    for i in range(N):
        u = i/N*2*np.pi; th = u-.62*np.sin(u)+.0                  # lingers on the screen side
        fr.append(f'<g class="f" style="animation-delay:{i*DUR/N-DUR:.2f}s">{rows(*frame(th))}</g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Rotating ASCII phone showing the name ALI"><style>text{{font:700 7px ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace;fill:#c9d1d9;white-space:pre}}.a{{fill:#39d353}}.d{{fill:#6e7681}}.f{{visibility:hidden;animation:k {DUR}s step-end infinite}}@keyframes k{{0%{{visibility:visible}}{100/N:.3f}%,100%{{visibility:hidden}}}}@media(prefers-reduced-motion:reduce){{.f{{animation:none}}.f:first-of-type{{visibility:visible}}}}</style><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="8" fill="#0d1117" stroke="#30363d"/>{"".join(fr)}</svg>'''

if __name__ == "__main__":
    open("assets/phone.svg", "w").write(build())
