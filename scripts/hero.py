"""Draws assets/hero-light.svg (morning) and assets/hero-dark.svg (aurora night). Standard library only."""
import math, random, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / 'assets'
W, H, HZ = 1280, 440, 306   # HZ = waterline

T = {
 'light': dict(sky=['#4f9fe0', '#9fd0f2', '#fbe6cf', '#ffd3a6'], glow='#fff1c9', orb='#fffaf0', orbxy=(700, 196, 26),
    far='#b4cce4', far2='#9dbbd9', rock='#7f9dc2', rockd='#5f7fa9', snow='#ffffff', snowd='#cfe0f2',
    hill='#5b93a0', hill2='#3f7a82', wood='#2b6067', shore='#24525a', water=['#ffd9b3', '#a5d3ee', '#3f8fc4', '#2a6fa6'],
    glint='#ffffff', bank='#1d4a4a', bank2='#2f6d57', pine='#17403f', cabin='#6b4a3a', roof='#3d2b28', win='#ffe2a0'),
 'dark': dict(sky=['#050a1f', '#0b1a3a', '#15325a', '#1f4a6b'], glow='#7fd6d0', orb='#f4f6ff', orbxy=(1010, 74, 20),
    far='#1d3a5e', far2='#19325a', rock='#1a2f55', rockd='#112244', snow='#8fb0d6', snowd='#4a6a98',
    hill='#10294a', hill2='#0c2140', wood='#091a33', shore='#07152a', water=['#1f5a72', '#143a5c', '#0a2142', '#060f24'],
    glint='#a9f0e0', bank='#040c1a', bank2='#071426', pine='#030914', cabin='#1c1a26', roof='#0c0d18', win='#ffc861'),
}
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
P = lambda pts: ' '.join(f'{f(x)},{f(y)}' for x, y in pts)

def jag(r, a, b, n, amp):
    """Irregular line from a to b."""
    pts = [a]
    for i in range(1, n):
        t = i / n
        pts.append((a[0] + (b[0]-a[0])*t + r.uniform(-amp, amp)*.7, a[1] + (b[1]-a[1])*t + r.uniform(-amp, amp)))
    return pts + [b]

def ridge(r, y, amp, n=7, rough=.52):
    h = [r.uniform(-1, 1), r.uniform(-1, 1)]
    s = 1
    for _ in range(n):
        o = []
        for a, b in zip(h, h[1:]):
            o += [a, (a+b)/2 + r.uniform(-s, s)*.6]
        h = o + [h[-1]]; s *= rough
    return [(i*W/(len(h)-1), y - v*amp) for i, v in enumerate(h)]

def layer(pts, fill, base=HZ+2):
    return f'<polygon fill="{fill}" points="0,{base} {P(pts)} {W},{base}"/>'

def mountain(r, cx, top, wl, wr, c, lit):
    """Faceted snow peak; lit = which flank faces the light."""
    base = HZ + 2; h = base - top; pk = (cx, top)
    L = jag(r, pk, (cx-wl, base), 13, h*.035); R = jag(r, pk, (cx+wr, base), 13, h*.035)
    spine = jag(r, pk, (cx + (.16 if lit == 'l' else -.16)*(wl+wr)/2, base), 9, h*.05)
    dark = R if lit == 'l' else L
    o = f'<polygon fill="{c["rock"]}" points="{P(L[::-1]+R[1:])}"/><polygon fill="{c["rockd"]}" points="{P(spine[::-1]+dark[1:])}"/>'
    def snow(flank, fill, k):
        n = max(3, int(k*len(flank))); top_ = flank[:n]; sp = spine[:max(2, int(k*len(spine)))]
        a, b = top_[-1], sp[-1]; m = 6; edge = []
        for i in range(1, m):
            t = i/m; edge.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t + (h*.13 if i % 2 else -h*.07)*r.uniform(.6, 1.2)))
        return f'<polygon fill="{fill}" points="{P(top_+edge+sp[::-1])}"/>'
    lf = L if lit == 'l' else R
    o += snow(lf, c['snow'], .5) + snow(dark, c['snowd'], .42)
    # gullies
    for _ in range(5):
        i = r.randrange(5, 9); a = lf[i]; b = spine[min(i-1, len(spine)-1)]; t = r.uniform(.25, .8)
        x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; d = 1 if lit == 'r' else -1
        o += f'<polygon fill="{c["rockd"]}" opacity=".55" points="{P([(x,y),(x+d*h*.05,y+h*.16),(x+d*h*.13,y+h*.3),(x+d*h*.02,y+h*.2)])}"/>'
    return o

def pine(r, x, y, h):
    w = h*.2; n = 6; L = [(x, y-h)]; R = []
    for i in range(1, n+1):
        yy = y - h + h*.94*i/n; ww = w*(i/n)**.85*r.uniform(.88, 1.12)
        L += [(x-ww, yy), (x-ww*.45, yy-h*.02)]; R += [(x+ww, yy), (x+ww*.45, yy-h*.02)]
    return f'M{P(L)} L{f(x-h*.018)},{f(y)} {f(x+h*.018)},{f(y)} {P(R[::-1])}Z'

def pines(r, spots, fill):
    return f'<path fill="{fill}" d="{"".join(pine(r, *s) for s in spots)}"/>'

def cloud(r, x, y, s, op):
    o = ''
    for i in range(15):
        t = i/14; rr = s*(.16+.3*math.sin(math.pi*t)**1.3)*r.uniform(.75, 1.2)
        o += f'<ellipse cx="{f(x+(t-.5)*s*2.7)}" cy="{f(y-rr*.62)}" rx="{f(rr*1.25)}" ry="{f(rr)}"/>'
    return (f'<g opacity="{op}" filter="url(#puff)"><g fill="#c4dcf2" transform="translate(0 {f(s*.09)})">{o}</g><g fill="#fff">{o}</g></g>')

def build(name):
    c = T[name]; night = name == 'dark'; r = random.Random(11); a = []
    ox, oy, orad = c['orbxy']
    stops = lambda cs: ''.join(f'<stop offset="{f(i/(len(cs)-1))}" stop-color="{k}"/>' for i, k in enumerate(cs))
    a.append(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{'极光下的雪山、湖泊和亮着灯的小屋' if night else '清晨的雪山、湖泊和小屋'}">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops(c['sky'])}</linearGradient>
<linearGradient id="water" x1="0" y1="0" x2="0" y2="1">{stops(c['water'])}</linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{c['glow']}" stop-opacity="{.45 if night else .95}"/><stop offset=".35" stop-color="{c['glow']}" stop-opacity="{.14 if night else .42}"/><stop offset="1" stop-color="{c['glow']}" stop-opacity="0"/></radialGradient>
<radialGradient id="lamp"><stop offset="0" stop-color="{c['win']}" stop-opacity=".5"/><stop offset=".4" stop-color="{c['win']}" stop-opacity=".16"/><stop offset="1" stop-color="{c['win']}" stop-opacity="0"/></radialGradient>
<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{'#4fb5b0' if night else '#fff4e4'}" stop-opacity="0"/><stop offset="1" stop-color="{'#4fb5b0' if night else '#fff4e4'}" stop-opacity="{.22 if night else .62}"/></linearGradient>
<linearGradient id="au1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5cff" stop-opacity="0"/><stop offset=".45" stop-color="#5f8dff" stop-opacity=".35"/><stop offset=".85" stop-color="#4dffc0" stop-opacity=".85"/><stop offset="1" stop-color="#4dffc0" stop-opacity="0"/></linearGradient>
<filter id="puff" x="-10%" y="-30%" width="120%" height="160%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="16"/><feGaussianBlur stdDeviation="1.6"/></filter>
<filter id="soft"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="rip" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".008 .11" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="22" xChannelSelector="R" yChannelSelector="G"/><feGaussianBlur stdDeviation="1 .5"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath><clipPath id="lake"><rect y="{HZ}" width="{W}" height="{H-HZ}"/></clipPath>
</defs>
<style>
@keyframes tw{{50%{{opacity:.15}}}}@keyframes dr{{from{{transform:translateX(-60px)}}to{{transform:translateX(90px)}}}}@keyframes au{{0%,100%{{opacity:.95;transform:translateX(0)}}50%{{opacity:.55;transform:translateX(26px)}}}}
@keyframes gl{{0%,100%{{opacity:.1}}50%{{opacity:.75}}}}@keyframes sh{{0%,92%{{opacity:0;transform:translate(0,0)}}93%{{opacity:1}}97%,100%{{opacity:0;transform:translate(-230px,92px)}}}}@keyframes fl{{from{{transform:translate(0,0)}}to{{transform:translate(260px,-34px)}}}}@keyframes sm{{0%{{opacity:0;transform:translate(0,0)}}25%{{opacity:.5}}100%{{opacity:0;transform:translate(16px,-40px)}}}}
.t{{animation:tw 4s ease-in-out infinite}}.c1{{animation:dr 70s ease-in-out infinite alternate}}.c2{{animation:dr 110s ease-in-out infinite alternate-reverse}}.a1{{animation:au 11s ease-in-out infinite}}.a2{{animation:au 17s ease-in-out infinite reverse}}.g{{animation:gl 5s ease-in-out infinite}}.s{{opacity:0;animation:sh 13s ease-in infinite}}.b{{animation:fl 60s linear infinite alternate}}.k{{opacity:0;animation:sm 6s ease-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)"><rect width="{W}" height="{HZ+4}" fill="url(#sky)"/>''')
    # sky
    if night:
        for i in range(170):
            x, y = r.uniform(0, W), r.uniform(0, 1)**1.4*235; s = r.choice([.6, .7, .8, 1, 1.3, 1.7])
            a.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{s}" fill="#fff" opacity="{f(r.uniform(.35,.95))}"' + (f' class="t" style="animation-delay:-{f(r.uniform(0,4))}s"' if i % 4 == 0 else '') + '/>')
        for cls, y0, hgt, ph, sc in (('a2', 150, 135, 1.7, .55), ('a1', 205, 185, 0, 1)):
            o = ''
            for i in range(-6, 150):
                x = i*9; w = math.sin(x/170+ph)*34 + math.sin(x/71+ph*2)*13 - x*.045
                k = (.5+.5*math.sin(x/47+ph*3))*.45 + r.uniform(.16, .5); hh = hgt*(.7+.3*math.sin(x/90+ph)+r.uniform(-.08, .08))
                o += f'<rect x="{x}" y="{f(y0+w-hh)}" width="11" height="{f(hh)}" fill="url(#au1)" opacity="{f(k*sc)[:4]}"/>'
            a.append(f'<g class="{cls}"><g id="{cls}" filter="url(#soft)">{o}</g></g>')
        a.append(f'<circle cx="{ox}" cy="{oy}" r="120" fill="url(#glow)"/><circle cx="{ox}" cy="{oy}" r="{orad}" fill="{c["orb"]}"/><g fill="#c9d3ea" opacity=".7"><circle cx="{ox-6}" cy="{oy-4}" r="4.5"/><circle cx="{ox+7}" cy="{oy+5}" r="3.2"/><circle cx="{ox+3}" cy="{oy-10}" r="2"/></g>')
        a.append('<g class="s"><path d="M760 44l74-30" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".85"/></g>')
    else:
        a.append(f'<circle cx="{ox}" cy="{oy}" r="330" fill="url(#glow)"/><circle cx="{ox}" cy="{oy}" r="{orad}" fill="{c["orb"]}"/>')
        a.append('<g class="c2">'+cloud(r, 520, 62, 34, .75)+cloud(r, 1180, 58, 46, .85)+cloud(r, 1010, 40, 26, .6)+'</g>')
        a.append('<g class="c1">'+cloud(r, 110, 74, 58, .95)+cloud(r, 850, 104, 48, .9)+cloud(r, 420, 118, 28, .7)+'</g>')
        a.append('<g class="b" fill="none" stroke="#35597d" stroke-width="2" stroke-linecap="round">' + ''.join(f'<path d="M{x-8} {y-4}q5-4 8 4q3-8 8-4"/>' for x, y in ((520, 140), (546, 128), (570, 146), (602, 134))) + '</g>')
    # land, reused upside down as the reflection
    q = random.Random(23); land = [layer(ridge(q, 232, 62), c['far']), layer(ridge(q, 262, 44), c['far2'])]
    for m in ((70, 150, 190, 180, 'r'), (470, 172, 150, 150, 'r'), (1240, 138, 200, 160, 'l'), (900, 168, 150, 160, 'l'), (275, 84, 215, 225, 'r'), (1062, 100, 200, 220, 'l')):
        land.append(mountain(q, m[0], m[1], m[2], m[3], c, m[4]))
    land.append(f'<rect y="196" width="{W}" height="{HZ-194}" fill="url(#mist)"/>')
    for y, amp, col, hp, step in ((284, 15, 'hill', 13, 7), (294, 10, 'hill2', 19, 9)):
        g = ridge(q, y, amp, 6); land.append(layer(g, c[col]))
        land.append(pines(q, [(x, g[min(len(g)-1, int(x/W*(len(g)-1)))][1]+4, hp*q.uniform(.6, 1.3)) for x in range(0, W, step) if q.random() < .8], c[col]))
    sp = []
    for x in range(-5, W+10, 9):
        d = abs(x-690)/640; hh = 8 + 34*d**1.5
        if q.random() < .5+.5*d: sp.append((x+q.uniform(-4, 4), HZ+1, hh*q.uniform(.7, 1.35)))
    land.append(pines(q, sp, c['wood'])); land.append(f'<path fill="{c["shore"]}" d="M0 {HZ-7}Q240 {HZ-10} 430 {HZ-2}T690 {HZ}T960 {HZ-3}T{W} {HZ-8}V{HZ+3}H0Z"/>')
    a.append(f'<g id="land">{"".join(land)}</g>')
    # lake
    a.append(f'<rect y="{HZ}" width="{W}" height="{H-HZ}" fill="url(#water)"/><g clip-path="url(#lake)"><g filter="url(#rip)" opacity="{.6 if night else .5}"><use href="#land" transform="translate(0 {f(HZ*1.68)}) scale(1 -.68)"/></g>')
    if night:
        a.append(f'<g opacity=".5" filter="url(#rip)"><use href="#a1" transform="translate(0 {f(HZ*1.62)}) scale(1 -.62)"/><use href="#a2" transform="translate(0 {f(HZ*1.62)}) scale(1 -.62)"/></g>')
    gx = ox if night else 700
    for i in range(64):
        t = r.random()**.8; y = HZ+4+t*(H-HZ-10); sp_ = 16+t*(75 if not night else 55); w = 8+t*42*r.random()
        a.append(f'<rect class="g" style="animation-delay:-{f(r.uniform(0,5))}s" x="{f(gx+r.gauss(0,1)*sp_-w/2)}" y="{f(y)}" width="{f(w)}" height="{f(1+t*1.3)}" rx="1" fill="{c["glint"]}"/>')
    for i in range(46):
        y = r.uniform(HZ+8, H-14); w = r.uniform(20, 90)
        a.append(f'<rect x="{f(r.uniform(0,W))}" y="{f(y)}" width="{f(w)}" height="1" fill="{c["glint"]}" opacity="{.1 if night else .28}"/>')
    a.append('</g>')
    # near bank, cabin, tall pines
    a.append(f'<path fill="{c["bank2"]}" d="M{W} 338Q1190 336 1120 350T1010 372Q960 384 905 388Q960 402 1010 412L1080 {H}H{W}Z"/>')
    a.append(pines(r, [(1006, 374, 54), (1036, 368, 74), (1062, 366, 58), (1206, 352, 92), (1238, 350, 120)], c['pine']))
    cx, cy = 1104, 352
    a.append(f'<g>{"".join(f"""<circle class="k" style="animation-delay:-{i*2}s" cx="{cx+59}" cy="{cy-45}" r="{5+i}" fill="#fff"/>""" for i in range(3))}<rect x="{cx+54}" y="{cy-44}" width="9" height="24" fill="{c["roof"]}"/><path fill="{c["cabin"]}" d="M{cx} {cy-12}L{cx+37} {cy-37}L{cx+74} {cy-12}V{cy+18}H{cx}Z"/><path fill="none" stroke="{c["roof"]}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" d="M{cx-7} {cy-8}L{cx+37} {cy-39}L{cx+81} {cy-8}"/>')
    if night: a.append(f'<circle cx="{cx+22}" cy="{cy}" r="70" fill="url(#lamp)"/>')
    a.append(f'<rect x="{cx+13}" y="{cy-9}" width="19" height="16" rx="1" fill="{c["win"]}"/><path stroke="{c["roof"]}" stroke-width="2" d="M{cx+22.5} {cy-9}v16M{cx+13} {cy-1}h19"/><rect x="{cx+44}" y="{cy-9}" width="15" height="27" fill="{c["roof"]}"/></g>')
    a.append(f'<path fill="{c["bank"]}" d="M0 372Q90 366 170 388T330 422L380 {H}H0ZM{W} 392Q1190 384 1100 404T960 {H}H{W}Z"/>')
    a.append(pines(r, [(18, 400, 196), (64, 398, 150), (108, 402, 176), (150, 404, 104), (190, 410, 128), (232, 416, 70), (270, 424, 52), (1262, 420, 170), (1222, 420, 96), (1180, 424, 62)], c['pine']))
    b = ''
    for i in range(240):
        x = r.choice([r.uniform(0, 345), r.uniform(1000, W)]); y0 = (374+max(0, x-90)*.2) if x < 400 else (392+(1190-x)*.12 if x < 1190 else 391)
        b += f'M{f(x)} {f(y0+6)}q{f(r.uniform(-2,2))}-6 {f(r.uniform(-5,5))}-{f(r.uniform(9,17))}'
    a.append(f'<path fill="none" stroke="{c["bank"]}" stroke-width="1.6" stroke-linecap="round" d="{b}"/></g></svg>')
    (OUT / f'hero-{name}.svg').write_text('\n'.join(a))

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for n in T: build(n)
