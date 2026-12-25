"""Draws the frames for panels, buttons and cards as nine-slice SVGs. python3 art/ui/frames.py"""
import math, os
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/public/frames'); os.makedirs(O, exist_ok=True)
DEF = '''<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7dc98"/><stop offset=".3" stop-color="#b98338"/><stop offset=".55" stop-color="#e3b660"/><stop offset="1" stop-color="#6e4617"/></linearGradient><linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#35241a"/><stop offset="1" stop-color="#170e09"/></linearGradient>
<linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a23b25"/><stop offset=".12" stop-color="#7c2617"/><stop offset=".6" stop-color="#561509"/><stop offset="1" stop-color="#38100a"/></linearGradient><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffeebb"/><stop offset=".5" stop-color="#e2b358"/><stop offset="1" stop-color="#a8742a"/></linearGradient>
<radialGradient id="p"><stop offset="0" stop-color="#faedc9"/><stop offset=".7" stop-color="#e3c78f"/><stop offset="1" stop-color="#c39d62"/></radialGradient><radialGradient id="q"><stop offset="0" stop-color="#fffbe6"/><stop offset=".7" stop-color="#f6dc9f"/><stop offset="1" stop-color="#d9ab62"/></radialGradient></defs>'''
def svg(n, w, h, body): open(os.path.join(O, n + '.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEF}{body}</svg>')
def scoop(w, h, i, r):  # rectangle with quarter circles bitten out of the corners
    a, b, c, d = i, i, w - i, h - i; return f'M{a + r} {b}H{c - r}A{r} {r} 0 0 0 {c} {b + r}V{d - r}A{r} {r} 0 0 0 {c - r} {d}H{a + r}A{r} {r} 0 0 0 {a} {d - r}V{b + r}A{r} {r} 0 0 0 {a + r} {b}Z'
def clip(w, h, i, r): a, c, d = i, w - i, h - i; return f'M{a + r} {a}H{c - r}L{c} {a + r}V{d - r}L{c - r} {d}H{a + r}L{a} {d - r}V{a + r}Z'
def gear(x, y, R, teeth, hub=.36):
    P = []
    for k in range(teeth * 4): t = (k - .5) / (teeth * 4) * math.tau; q = R if k % 4 in (0, 1) else R * .76; P.append(f'{x + math.cos(t) * q:.2f} {y + math.sin(t) * q:.2f}')
    return f'<path d="M{"L".join(P)}Z" fill="url(#b)" stroke="#1a0d05" stroke-width=".8"/><circle cx="{x}" cy="{y}" r="{R * hub}" fill="#24150c" stroke="#f0cd84" stroke-width=".9"/>'
def rule(w, h, i, s, n):  # graduated marks along each edge: every fifth is long, like a surveyor's rule
    d = ''; span = w - 2 * s
    for k in range(n): p = s + span * (k + .5) / n; L = 5.5 if k % 5 == 2 else 2.8; d += f'M{p:.2f} {i}v{L}M{p:.2f} {h - i}v-{L}M{i} {p:.2f}h{L}M{w - i} {p:.2f}h-{L}'
    return f'<path d="{d}" stroke="#e8c57c" stroke-width=".9" opacity=".75"/>'
def panel(n, S, r, op, teeth, R, n2):
    c = r * .62 + 2; g = ''.join(gear(x, y, R, teeth) for x in (c, S - c) for y in (c, S - c))
    svg(n, S, S, f'<path d="{scoop(S, S, 3, r)}" fill="url(#w)" fill-opacity="{op}" stroke="#0d0603" stroke-width="5"/><path d="{scoop(S, S, 3, r)}" fill="none" stroke="url(#b)" stroke-width="2.6"/><path d="{scoop(S, S, 8.5, r)}" fill="none" stroke="#c99548" stroke-width=".9" opacity=".8"/>{rule(S, S, 9, r + 12, n2)}{g}')
panel('panel', 120, 15, .95, 8, 7.4, 10); panel('box', 200, 30, .985, 12, 16, 20)
def plaque(n, fill, line):  # enamel plaque with pointed ends, a rivet at each
    W, H = 160, 56; f = lambda i: f'M{16 + i} {3 + i}H{W - 16 - i}L{W - 3 - i} {H / 2}L{W - 16 - i} {H - 3 - i}H{16 + i}L{3 + i} {H / 2}Z'
    svg(n, W, H, f'<path d="{f(0)}" fill="{fill}" stroke="#0d0603" stroke-width="5"/><path d="{f(0)}" fill="none" stroke="url(#b)" stroke-width="2.6"/><path d="{f(5)}" fill="none" stroke="{line}" stroke-width="1" opacity=".75"/>' + ''.join(f'<path d="M{x} {H / 2 - 5}l5 5l-5 5l-5 -5Z" fill="url(#b)" stroke="#1a0d05" stroke-width=".8"/>' for x in (19, W - 19)))
plaque('key', 'url(#r)', '#e58f64'); plaque('key-on', 'url(#g)', '#fff6d6')
def card(n, fill, edge, tip):
    S = 90; k = ''.join(f'<path d="M{x} {y}l{a * 9} 0l{-a * 9} {b * 9}Z" fill="{tip}" opacity=".9"/>' for x, a in ((9, 1), (S - 9, -1)) for y, b in ((9, 1), (S - 9, -1)))
    svg(n, S, S, f'<path d="{clip(S, S, 2.5, 10)}" fill="{fill}" stroke="#1a0d05" stroke-width="4"/><path d="{clip(S, S, 2.5, 10)}" fill="none" stroke="{edge}" stroke-width="2.4"/><path d="{clip(S, S, 6.5, 9)}" fill="none" stroke="#7a5222" stroke-width=".8" opacity=".7"/>{k}')
card('card', 'url(#p)', 'url(#b)', '#8a5a24'); card('card-hot', 'url(#q)', '#ffe9a8', '#b5651d'); card('card-on', 'url(#q)', '#8dff5c', '#3b8a1e')
def shield(n, fill, edge): svg(n, 60, 64, f'<path d="M4 4H56V44Q56 52 30 60Q4 52 4 44Z" fill="{fill}" stroke="#0d0603" stroke-width="4.5"/><path d="M4 4H56V44Q56 52 30 60Q4 52 4 44Z" fill="none" stroke="{edge}" stroke-width="2.2"/><path d="M9 9H51V42Q51 48 30 55Q9 48 9 42Z" fill="none" stroke="{edge}" stroke-width=".8" opacity=".6"/>')
shield('tab', 'url(#w)', '#a87a3c'); shield('tab-on', 'url(#g)', '#fff0bd')
svg('rule', 200, 14, '<path d="M0 7H84M116 7H200" stroke="#b98338"/><path d="M100 1L108 7L100 13L92 7Z" fill="url(#b)"/><circle cx="86" cy="7" r="1.8" fill="#e3b660"/><circle cx="114" cy="7" r="1.8" fill="#e3b660"/>')
