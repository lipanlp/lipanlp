"""Builds the greeting, project cards, star chart and activity snake. Standard library only.
Live numbers come from the GitHub API; needs GITHUB_TOKEN in the environment."""
import base64, datetime as dt, json, math, os, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets'; HISTORY = ROOT / 'scripts' / 'stars.json'; USER = 'lipanlp'; STAR_REPO = 'Tesla-P4CAN-Ultra'
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
T = {
 'light': dict(bg0='#ffffff', bg1='#eaf5fd', line='#c5dff2', fg='#12293f', mut='#4b6480', dim='#c9dbea', a='#0b74c4', b='#0a8f86', chip='#e1f0fb', bad='#c93a3a',
    heat=['#e8eef4', '#a9d5f2', '#5aaee4', '#1f7fc4', '#0b4f8a'], snake='#ff8a3d', plates=['#2f9be6', '#1fa8c0', '#17a08a', '#2b7a6a']),
 'dark': dict(bg0='#0d1630', bg1='#0b2438', line='#24456a', fg='#eef5ff', mut='#9db4d0', dim='#2b4568', a='#5fa8ff', b='#4de0b4', chip='#15304c', bad='#ff7b72',
    heat=['#16202e', '#14493f', '#1a7a63', '#2bb88f', '#6df5c8'], snake='#b08cff', plates=['#8f7bff', '#5f9bff', '#39c5d8', '#4de0b4']),
}
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
RM = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'

def api(path, body=None, accept='application/vnd.github+json'):
    q = urllib.request.Request('https://api.github.com/' + path, data=json.dumps(body).encode() if body else None,
        headers={'Accept': accept, 'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'User-Agent': 'profile-cards'})
    with urllib.request.urlopen(q, timeout=20) as r: return json.load(r)

def fetch():
    u = api('graphql', {'query': '''query($u:String!,$r:String!){user(login:$u){
        contributionsCollection{contributionCalendar{weeks{contributionDays{date weekday contributionCount}}}}
        repositories(first:60,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name stargazerCount forkCount isArchived createdAt}}}
      repository(owner:$u,name:$r){stargazerCount forkCount}}''', 'variables': {'u': USER, 'r': STAR_REPO}})['data']
    repos = {x['name']: x for x in u['user']['repositories']['nodes']}
    # The Actions token cannot list another repository's stargazers, so daily totals are kept in stars.json.
    total = u['repository']['stargazerCount']; log = json.loads(HISTORY.read_text())
    log[dt.date.today().isoformat()] = total
    HISTORY.write_text(json.dumps(log, indent=0, sort_keys=True) + '\n')
    return dict(stars=log, total=total, forks=u['repository']['forkCount'], repos=repos,
                weeks=u['user']['contributionsCollection']['contributionCalendar']['weeks'])

def card(c, w, h, label, body, css='', defs=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c['bg0']}"/><stop offset="1" stop-color="{c['bg1']}"/></linearGradient>
<linearGradient id="ab" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c['a']}"/><stop offset="1" stop-color="{c['b']}"/></linearGradient>
<clipPath id="cc"><rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="22"/></clipPath>{defs}</defs>
<style>text{{font-family:{SANS};fill:{c['fg']}}}.m{{fill:{c['mut']}}}{css}{RM}</style>
<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="22" fill="url(#bg)" stroke="{c['line']}" stroke-width="2"/>
<g clip-path="url(#cc)">{body}</g></svg>'''

def tw(s, size): return sum(size*(1 if ord(ch) > 0x2e80 else .3 if ch in ' .il' else .6) for ch in s)

def chips(c, x, y, names):
    o = ''
    for n in names:
        w = tw(n, 21) + 28
        o += f'<rect x="{f(x)}" y="{y}" width="{f(w)}" height="38" rx="19" fill="{c["chip"]}"/><text x="{f(x+w/2)}" y="{y+26}" font-size="21" text-anchor="middle">{n}</text>'; x += w + 10
    return o

def hello(c):
    """Typewriter that cycles through three lines."""
    W, H, fs = 1000, 84, 38
    lines = [("Hi there ", "👋", ", I'm Freedom404"), ("全栈开发，前端后端客户端固件都做", "", ""), ("有项目想合作？直接找我聊", "", "")]
    n = len(lines); o = css = ''
    for i, (l, e, r) in enumerate(lines):
        cw = lambda s: sum(fs if ord(ch) > 0x2e80 else fs*.602 for ch in s)
        wl, we, wr = cw(l), (fs*1.35 if e else 0), cw(r); w = wl+we+wr; x = (W-w)/2; k = 100/n; s = i*k
        chars = len(l)+len(r)+bool(e)
        o += f'<g class="l l{i}"><g clip-path="url(#k{i})"><text x="{f(x)}" y="54" font-size="{fs}" textLength="{f(wl)}" xml:space="preserve">{l}</text>'
        if e: o += f'<g transform="translate({f(x+wl+2)} 54)"><text class="w" font-size="{fs}">{e}</text></g><text x="{f(x+wl+we)}" y="54" font-size="{fs}" textLength="{f(wr)}">{r}</text>'
        o += f'</g><rect class="cur m{i}" x="{f(x+4)}" y="20" width="3.5" height="42" rx="1" fill="{c["b"]}"/></g><clipPath id="k{i}"><rect class="r{i}" x="{f(x-2)}" y="0" width="{f(w+6)}" height="{H}"/></clipPath>'
        t = [s, s+k*.38, s+k*.88, s+k*.985]
        css += f'''@keyframes r{i}{{0%,{f(t[0])}%{{transform:scaleX(0);animation-timing-function:steps({chars})}}{f(t[1])}%,{f(t[2])}%{{transform:scaleX(1);animation-timing-function:steps({chars})}}{f(t[3])}%,100%{{transform:scaleX(0)}}}}
.r{i}{{transform-origin:{f(x-2)}px 0;animation:r{i} 15s infinite}}@keyframes m{i}{{0%,{f(t[0])}%{{transform:translateX(0);animation-timing-function:steps({chars})}}{f(t[1])}%,{f(t[2])}%{{transform:translateX({f(w)}px);animation-timing-function:steps({chars})}}{f(t[3])}%,100%{{transform:translateX(0)}}}}.m{i}{{animation:m{i} 15s infinite}}
@keyframes l{i}{{{"0%" if i == 0 else f"0%,{s-.01:.2f}%{{visibility:hidden}}{s:.2f}%"},{s+k-.02:.2f}%{{visibility:visible}}{"" if i == n-1 else f"{s+k:.2f}%,100%{{visibility:hidden}}"}}}.l{i}{{animation:l{i} 15s infinite step-end}}'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Hi there, I'm Freedom404。全栈开发，欢迎合作"><style>text{{font-family:{MONO},{SANS};font-weight:600;fill:{c['fg']}}}
@keyframes w{{0%,60%,100%{{transform:rotate(0)}}10%,30%{{transform:rotate(16deg)}}20%,40%{{transform:rotate(-10deg)}}}}.w{{transform-origin:32px 0;animation:w 2.5s infinite}}{css}{RM.replace('}}', '}.l1,.l2{visibility:hidden}.cur{display:none}}')}</style>{o}</svg>'''

def stack(c):
    rows = [('前端', 'TypeScript · Vue · JavaScript'), ('后端', 'Python · Rust · PHP'), ('客户端', 'Swift · Objective-C'), ('固件', 'C · C++ · ESP32')]
    o = '<text x="36" y="60" font-size="30" font-weight="700">从界面写到芯片</text>'; cx = 160
    for i in range(3, -1, -1):
        y = 128 + i*66; col = c['plates'][i]
        top = f'M{cx} {y-36}L{cx+112} {y}L{cx} {y+36}L{cx-112} {y}Z'
        o += f'<g class="p" style="animation-delay:{f(i*.7)}s"><path d="M{cx-112} {y}L{cx} {y+36}L{cx+112} {y}v13L{cx} {y+49}L{cx-112} {y+13}Z" fill="{col}" opacity=".55"/><path d="{top}" fill="{col}" opacity=".88"/><path d="{top}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"/>'
        if i == 0: o += f'<g stroke="#fff" stroke-width="3.5" stroke-linecap="round" fill="none" opacity=".95"><path d="M{cx-30} {y-4}L{cx+14} {y-18}M{cx-18} {y+5}L{cx+44} {y-10}M{cx-6} {y+14}L{cx+26} {y+4}"/></g>'
        o += '</g>'
    for i, (a, b) in enumerate(rows):
        y = 128 + i*66
        o += f'<path d="M{cx+118} {y}H304" stroke="{c["dim"]}" stroke-width="2"/><circle class="d" style="animation-delay:{f(i*.7)}s" cx="304" cy="{y}" r="5" fill="{c["plates"][i]}"/><text x="322" y="{y-3}" font-size="25" font-weight="700">{a}</text><text class="m" x="322" y="{y+25}" font-size="21">{b}</text>'
    return card(c, 640, 400, '全栈：前端、后端、客户端、固件', o, '@keyframes p{0%,30%,100%{transform:translateY(0)}12%{transform:translateY(-9px)}}.p{animation:p 5.6s ease-in-out infinite}@keyframes d{0%,30%,100%{r:5px}12%{r:9px}}.d{animation:d 5.6s ease-in-out infinite}')

def growth(c, d):
    log = d['stars']; a, z = (dt.date.fromisoformat(k) for k in (min(log), max(log))); n = max(1, (z-a).days); cum = []
    for i in range(n+1): cum.append(log.get((a+dt.timedelta(i)).isoformat(), cum[-1] if cum else 0))
    mx = max(cum) or 1
    X = lambda i: 40 + i*548/n; Y = lambda v: 344 - v/mx*170
    pts = ' '.join(f'{f(X(i))},{f(Y(v))}' for i, v in enumerate(cum)); L = sum(math.dist((X(i), Y(cum[i])), (X(i+1), Y(cum[i+1]))) for i in range(n))
    ex, ey = X(n), Y(cum[-1]); day = lambda q: f'{q.month} 月 {q.day} 日'
    o = f'''<text x="36" y="60" font-size="30" font-weight="700">{STAR_REPO}</text>
<text x="36" y="136" font-size="68" font-weight="800" letter-spacing="-2">{d['total']}</text><text class="m" x="{f(48+tw(str(d['total']),68))}" y="134" font-size="25">stars，{n+1} 天</text><text class="m" x="604" y="134" font-size="25" text-anchor="end">{d['forks']} forks</text>
<path d="M40 344H600" stroke="{c['dim']}" stroke-width="1.5"/><polygon class="ar" points="40,344 {pts} {f(ex)},344" fill="url(#fa)"/><polyline class="ln" points="{pts}" fill="none" stroke="{c['a']}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
<circle class="pu" cx="{f(ex)}" cy="{f(ey)}" r="8" fill="{c['a']}"/><circle cx="{f(ex)}" cy="{f(ey)}" r="8" fill="{c['a']}" stroke="{c['bg1']}" stroke-width="3"/>
<text class="m" x="40" y="376" font-size="21">{day(a)}</text><text class="m" x="600" y="376" font-size="21" text-anchor="end">{day(z)}</text>'''
    return card(c, 640, 400, f'{STAR_REPO} 在 {n+1} 天内获得 {d["total"]} 个 star', o, f'@keyframes ln{{from{{stroke-dashoffset:{f(L)}}}to{{stroke-dashoffset:0}}}}.ln{{stroke-dasharray:{f(L+1)};animation:ln 2.4s ease-out both}}@keyframes ar{{from{{opacity:0}}}}.ar{{animation:ar 1.2s 1.4s both}}@keyframes pu{{0%{{r:8px;opacity:.6}}100%{{r:26px;opacity:0}}}}.pu{{animation:pu 2.4s ease-out infinite}}',
        f'<linearGradient id="fa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["a"]}" stop-opacity=".38"/><stop offset="1" stop-color="{c["a"]}" stop-opacity=".02"/></linearGradient>')

def p4can(c, name):
    img = base64.b64encode((ROOT/'scripts'/'img'/f'p4can-{name}.jpg').read_bytes()).decode()
    bits = ''.join(f'{ord(ch):08b}' for ch in 'Freedom404')*2; o = ''
    for sg, col in ((1, c['dim']), (-1, c['a'])):
        p = f'M0 {300+sg*4}'; pv = '1'; st = 16
        for i, b in enumerate(bits+'1'):
            if b != pv: p += f'H{i*st-2}L{i*st+2} {300+sg*(30 if b == "0" else 4)}'
            pv = b
        o += f'<path d="{p}H{len(bits)*st}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>'
    body = f'''<g class="wv" opacity=".75">{o}</g>
<text x="36" y="64" font-size="32" font-weight="700">Tesla-P4CAN-Ultra</text><text class="m" x="36" y="108" font-size="23">特斯拉三路 CAN 固件，</text><text class="m" x="36" y="141" font-size="23">手机浏览器就是仪表盘。</text>
{chips(c, 36, 168, ['C++', 'ESP32-P4', 'CAN'])}
<g transform="translate(396 46) rotate(6 100 200)"><rect x="-9" y="-9" width="218" height="430" rx="31" fill="#0a0f1a" stroke="{c['line']}" stroke-width="2"/><image width="200" height="377" href="data:image/jpeg;base64,{img}" clip-path="url(#ph)"/></g>'''
    return card(c, 640, 400, 'Tesla-P4CAN-Ultra：特斯拉三路 CAN 固件', body, f'@keyframes wv{{to{{transform:translateX(-{len(bits)*8}px)}}}}.wv{{animation:wv 22s linear infinite}}', '<clipPath id="ph"><rect width="200" height="420" rx="23"/></clipPath>')

def nodeguard(c):
    src, dst = (72, 300), (566, 300); mid = [(320, 232), (320, 300), (320, 368-4)]
    o = ''.join(f'<path d="M{src[0]} {src[1]}C200 300 200 {y} {x} {y}S440 300 {dst[0]} {dst[1]}" fill="none" stroke="{c["dim"]}" stroke-width="3"/>' for x, y in mid)
    for i, cls in ((0, 'ra'), (1, 'rb')):
        x, y = mid[i]; o += f'<path class="{cls} fl" d="M{src[0]} {src[1]}C200 300 200 {y} {x} {y}S440 300 {dst[0]} {dst[1]}" fill="none" stroke="{c["b"]}" stroke-width="5" stroke-linecap="round"/>'
    for i, (x, y) in enumerate(mid):
        o += f'<circle cx="{x}" cy="{y}" r="17" fill="{c["bg0"]}" stroke="{c["dim"]}" stroke-width="3"/>'
        if i < 2: o += f'<g class="{"ra" if i == 0 else "rb"}"><circle cx="{x}" cy="{y}" r="17" fill="{c["bg0"]}" stroke="{c["b"]}" stroke-width="4"/><path d="M{x-7} {y}l5 6 9-11" fill="none" stroke="{c["b"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'
        if i == 0: o += f'<g class="rx"><circle cx="{x}" cy="{y}" r="17" fill="{c["bg0"]}" stroke="{c["bad"]}" stroke-width="4"/><path d="M{x-6} {y-6}l12 12m0-12l-12 12" stroke="{c["bad"]}" stroke-width="4" stroke-linecap="round"/></g>'
    o += f'''<g fill="{c['bg0']}" stroke="{c['a']}" stroke-width="4" stroke-linejoin="round"><rect x="42" y="276" width="60" height="40" rx="5"/><path d="M32 324h80" stroke-linecap="round"/><circle cx="566" cy="300" r="27"/><path fill="none" d="M539 300h54M566 273c-15 15-15 39 0 54c15-15 15-39 0-54"/></g>
<text x="36" y="64" font-size="32" font-weight="700">NodeGuard 节点哨兵</text><text class="m" x="36" y="108" font-size="23">macOS 网络出口监控，断线时自动切换线路。</text>{chips(c, 36, 134, ['Swift', 'SwiftUI', 'macOS'])}'''
    css = '''@keyframes fl{to{stroke-dashoffset:-240}}@keyframes ra{0%,42%{opacity:1}45%,94%{opacity:0}98%,100%{opacity:1}}@keyframes rb{0%,50%{opacity:0}54%,92%{opacity:1}96%,100%{opacity:0}}@keyframes rx{0%,42%{opacity:0}45%,92%{opacity:1}96%,100%{opacity:0}}
.fl{stroke-dasharray:14 16}.ra{animation:ra 9s infinite}.rb{opacity:0;animation:rb 9s infinite}.rx{opacity:0;animation:rx 9s infinite}.ra.fl{animation:ra 9s infinite,fl 5s linear infinite}.rb.fl{animation:rb 9s infinite,fl 5s linear infinite}'''
    return card(c, 640, 400, 'NodeGuard：macOS 网络出口监控与自动切换', o, css)

def recent(iso, days=21):
    try: return (dt.date.today() - dt.date.fromisoformat(iso[:10])).days <= days
    except Exception: return False

GLYPHS = {
 'phone': '<g transform="translate(30 30)" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><rect x="15" y="13" width="23" height="46" rx="5"/><line x1="23" y1="53" x2="30" y2="53"/><path d="M45 25a13 13 0 0 1 0 22" opacity=".95"/><path d="M52 19a21 21 0 0 1 0 34" opacity=".6"/></g>',
 'key': '<g transform="translate(30 30) rotate(45 36 36)" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><circle cx="24" cy="36" r="11"/><circle cx="24" cy="36" r="3.4" fill="#fff" stroke="none"/><path d="M35 36h24M50 36v8M57 36v6"/></g>',
 'pawn': '<g transform="translate(30 30)" fill="#fff"><circle cx="36" cy="20" r="8.5"/><path d="M27.5 28h17c0 7-4.5 9-4.5 15h2.5l3 13H25l3-13h2.5c0-6-4.5-8-4.5-15z"/><rect x="21" y="55" width="30" height="7" rx="3"/></g>',
}

PROJECTS = [
 dict(repo='SkyPhone-CN', slug='skyphone', url='https://github.com/lipanlp/SkyPhone-CN', title='SkyPhone CN', glyph='phone',
      g0='#6366f1', g1='#38bdf8', desc=['用中文语音控制 iPhone，', '保留现有网络分流。'], tags=['Swift', 'WebRTC', 'iOS']),
 dict(repo='Tesla-Root-Ultra', slug='teslaroot', url='https://github.com/lipanlp/Tesla-Root-Ultra', title='Tesla Root Ultra', glyph='key',
      g0='#f59e0b', g1='#ef4444', desc=['特斯拉车机 Root 工具套件，', 'U 盘写入 · SSH · 补丁。'], tags=['Python', 'Tesla']),
 dict(repo='jcc-brain-v1', slug='jccbrain', url='https://github.com/lipanlp/jcc-brain-v1', title='金铲铲大脑', glyph='pawn',
      g0='#8b5cf6', g1='#d946ef', desc=['金铲铲之战 AI 辅助决策，', '读屏识别 · 运营建议。'], tags=['Python', 'Vue', 'macOS']),
]

def compact(c, p, repos):
    r = repos.get(p['repo'], {}); W, H = 430, 340
    if r.get('isArchived'): bt, bc, bfg = '已归档', c['chip'], c['mut']
    elif recent(r.get('createdAt', '')): bt, bc, bfg = '新', p['g1'], '#fff'
    elif r.get('stargazerCount', 0): bt, bc, bfg = f"★ {r['stargazerCount']}", c['chip'], c['fg']
    else: bt = None
    badge = ''
    if bt:
        bw = tw(bt, 20) + 30
        badge = f'<rect x="{f(W-30-bw)}" y="34" width="{f(bw)}" height="36" rx="18" fill="{bc}"/><text x="{f(W-30-bw/2)}" y="59" font-size="20" text-anchor="middle" fill="{bfg}">{bt}</text>'
    desc = ''.join(f'<text class="m" x="30" y="{192+i*30}" font-size="20">{line}</text>' for i, line in enumerate(p['desc']))
    body = (f'<circle class="pz" cx="66" cy="66" r="50" fill="url(#em)"/><rect x="30" y="30" width="72" height="72" rx="20" fill="url(#em)"/>'
            f'<g clip-path="url(#es)"><g transform="skewX(-18)"><rect class="sh" x="-26" y="26" width="16" height="84" fill="#fff" opacity=".4"/></g></g>{GLYPHS[p["glyph"]]}'
            f'{badge}<text x="30" y="150" font-size="28" font-weight="700">{p["title"]}</text>{desc}{chips(c, 30, 272, p["tags"])}')
    defs = (f'<linearGradient id="em" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p["g0"]}"/><stop offset="1" stop-color="{p["g1"]}"/></linearGradient>'
            f'<clipPath id="es"><rect x="30" y="30" width="72" height="72" rx="20"/></clipPath>')
    css = ('@keyframes sh{0%,72%{transform:translateX(-30px)}84%,100%{transform:translateX(118px)}}.sh{animation:sh 5.5s ease-in-out infinite}'
           '@keyframes pz{0%,100%{opacity:.14}50%{opacity:.26}}.pz{animation:pz 4.5s ease-in-out infinite}')
    return card(c, W, H, f"{p['title']}：{p['desc'][0]}{p['desc'][1]}", body, css, defs)

def snake(c, d):
    """The last quarter of contributions; a snake eats the active days, then they grow back."""
    N = 13; weeks = d['weeks'][-N:]; S, G = 37, 44; ox, oy = 37, 76; W, H = 640, 400
    cells = {(x, q['weekday']): q for x, w in enumerate(weeks) for q in w['contributionDays']}
    vals = sorted(q['contributionCount'] for q in cells.values() if q['contributionCount']); lvl = lambda v: 0 if not v else 1+sum(v > t for t in (1, 3, 5))
    food = {k for k, q in cells.items() if q['contributionCount']}; pos = (-2, 3); path = [pos]; eat = {}; left = set(food)
    while left:
        t = min(left, key=lambda k: (abs(k[0]-pos[0])+abs(k[1]-pos[1]), k))
        while pos != t:
            pos = (pos[0]+(t[0] > pos[0])-(t[0] < pos[0]), pos[1]) if pos[0] != t[0] else (pos[0], pos[1]+(t[1] > pos[1])-(t[1] < pos[1]))
            path.append(pos)
            if pos in left: left.discard(pos); eat[pos] = len(path)-1
    while pos[0] < N+7: pos = (pos[0]+1, pos[1]); path.append(pos)
    steps = len(path)-1; dur = steps*.2; tot = dur+3; o = ''; css = ''
    P = lambda k: (ox+k[0]*G, oy+k[1]*G); last = None
    for x, w in enumerate(weeks):
        q = dt.date.fromisoformat(w['contributionDays'][0]['date'])
        if q.month != last and x < N-1 and (x > 0 or (q+dt.timedelta(14)).month == q.month): o += f'<text class="m" x="{ox+x*G}" y="50" font-size="24">{q.month} 月</text>'
        last = q.month
    for i, (k, q) in enumerate(cells.items()):
        x, y = P(k); o += f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="9" fill="{c["heat"][0]}"/>'
        if k in food:
            t = eat[k]*.2/tot
            o += (f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="9" fill="{c["heat"][lvl(q["contributionCount"])]}">'
                  f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{t:.4f};{t+.003:.4f};.97;1" dur="{tot:.2f}s" begin="0s" repeatCount="indefinite"/></rect>')
    line = 'M' + 'L'.join(f'{x+S/2:.0f} {y+S/2:.0f}' for x, y in map(P, path)); body = ''
    kt = f'0;{dur/tot:.4f};1'
    for j in range(5, -1, -1):
        s = S-2-j*4; lag = j*.2
        eye = f'<circle cx="6" cy="-6" r="3.6" fill="#fff"/><circle cx="6" cy="6" r="3.6" fill="#fff"/>' if j == 0 else ''
        body += f'<g opacity="{f(1-j*.09)}"><rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="{f(s*.32)}" fill="{c["snake"]}"/>{eye}<animateMotion path="{line}" dur="{tot:.2f}s" begin="{lag-tot:.2f}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="{kt}" {"rotate=" + chr(34) + "auto" + chr(34) if j == 0 else ""}/></g>'
    return card(c, W, H, '最近一个季度的 GitHub 贡献', o+f'<g>{body}</g>', css)

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); d = fetch()
    for n, c in T.items():
        for k, v in dict(hello=hello(c), stack=stack(c), stars=growth(c, d), p4can=p4can(c, n), nodeguard=nodeguard(c), activity=snake(c, d)).items():
            (OUT/f'{k}-{n}.svg').write_text(v+'\n')
        for pr in PROJECTS:
            (OUT/f"{pr['slug']}-{n}.svg").write_text(compact(c, pr, d['repos'])+'\n')
