"""Draws the game's own fonts. Every letter is a pen path; each font is a different pen held at a different angle.
Run with Blender's Python (it has numpy):  /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.* art/fonts/make.py [out dir]"""
import numpy as np, struct, sys, os, re, math
UP = {  # advance, pen paths, serif feet (x, y, side) ; cap height 700
'A': (640, ['.62 M70 0 L318 715', 'M318 715 L570 0', '.8 M160 245 L480 245'], [(70, 0), (570, 0)]),
'B': (570, ['M130 0 L130 700', 'M130 688 L290 688 C400 688 450 630 450 545 C450 440 380 380 270 370 L130 370', 'M270 370 C410 370 490 300 490 190 C490 70 410 12 280 12 L130 12'], [(130, 0, -1), (130, 700, -1)]),
'C': (640, ['M560 590 C510 670 440 708 350 708 C180 708 80 560 80 350 C80 130 190 -8 360 -8 C450 -8 520 25 575 105'], []),
'D': (680, ['M130 0 L130 700', 'M130 688 L280 688 C480 688 600 560 600 355 C600 140 470 12 270 12 L130 12'], [(130, 0, -1), (130, 700, -1)]),
'E': (540, ['M130 0 L130 700', 'M130 686 L450 686 L462 610', 'M130 365 L370 365', 'M370 420 L370 310', 'M130 14 L470 14 L490 100'], [(130, 0, -1), (130, 700, -1)]),
'F': (510, ['M130 0 L130 700', 'M130 686 L450 686 L462 610', 'M130 355 L370 355', 'M370 410 L370 300'], [(130, 0), (130, 700, -1)]),
'G': (690, ['M570 590 C520 670 450 708 355 708 C180 708 80 560 80 350 C80 130 190 -8 370 -8 C460 -8 530 20 585 70 L585 300'], [(585, 306)]),
'H': (700, ['M130 0 L130 700', 'M570 0 L570 700', 'M130 360 L570 360'], [(130, 0), (130, 700), (570, 0), (570, 700)]),
'I': (270, ['M135 0 L135 700'], [(135, 0), (135, 700)]),
'J': (350, ['M215 700 L215 90 C215 -40 160 -110 60 -120'], [(215, 700)]),
'K': (620, ['M130 0 L130 700', '.75 M150 330 L500 700', 'M240 420 L560 0'], [(130, 0), (130, 700), (505, 700), (565, 0)]),
'L': (520, ['M130 0 L130 700', 'M130 14 L450 14 L475 120'], [(130, 0, -1), (130, 700)]),
'M': (820, ['.65 M120 0 L160 700', 'M160 700 L410 90', '.65 M410 90 L660 700', 'M660 700 L705 0'], [(120, 0), (160, 700, -1), (660, 700, 1), (705, 0)]),
'N': (720, ['.7 M130 0 L130 700', 'M130 700 L590 0', '.7 M590 0 L590 700'], [(130, 0), (130, 700, -1), (590, 700)]),
'O': (730, ['M365 708 C190 708 80 560 80 350 C80 140 190 -8 365 -8 C540 -8 650 140 650 350 C650 560 540 708 365 708'], []),
'P': (540, ['M130 0 L130 700', 'M130 688 L280 688 C410 688 475 610 475 510 C475 400 400 325 275 325 L130 325'], [(130, 0), (130, 700, -1)]),
'Q': (730, ['M365 708 C190 708 80 560 80 350 C80 140 190 -8 365 -8 C540 -8 650 140 650 350 C650 560 540 708 365 708', 'M370 90 C450 10 540 -110 720 -130'], []),
'R': (610, ['M130 0 L130 700', 'M130 688 L280 688 C400 688 465 620 465 530 C465 430 390 365 275 365 L130 365', 'M285 365 C370 240 440 60 590 -5'], [(130, 0), (130, 700, -1)]),
'S': (500, ['M405 600 C370 680 320 708 250 708 C150 708 90 640 90 550 C90 330 420 400 420 180 C420 60 340 -8 230 -8 C150 -8 95 30 65 120'], []),
'T': (590, ['M295 0 L295 700', 'M45 610 L60 686 L530 686 L545 610'], [(295, 0)]),
'U': (690, ['M125 700 L125 250 C125 80 210 -8 345 -8 C480 -8 565 80 565 250 L565 700'], [(125, 700), (565, 700)]),
'V': (640, ['M70 700 L322 -10', '.62 M322 -10 L575 700'], [(70, 700), (575, 700)]),
'W': (910, ['M65 700 L275 -10', '.62 M275 -10 L460 640', 'M460 640 L645 -10', '.62 M645 -10 L850 700'], [(65, 700), (850, 700)]),
'X': (620, ['M80 700 L545 0', '.65 M535 700 L75 0'], [(80, 700), (535, 700), (75, 0), (545, 0)]),
'Y': (600, ['M65 700 L300 330 L300 0', '.65 M300 330 L540 700'], [(65, 700), (540, 700), (300, 0)]),
'Z': (570, ['M85 600 L95 686 L480 686 L75 14 L485 14 L505 110'], []),
}
LO = {  # x height 470, ascender 735
'a': (470, ['M95 390 C140 450 180 478 235 478 C320 478 355 425 355 345 L355 70 C355 20 390 5 440 25', 'M355 285 C200 275 85 225 85 120 C85 40 135 -8 205 -8 C270 -8 325 40 355 95'], []),
'b': (530, ['M115 735 L115 30', 'M115 350 C160 440 215 478 280 478 C390 478 460 380 460 240 C460 90 375 -8 255 -8 C195 -8 145 10 115 35'], [(115, 735, -1)]),
'c': (440, ['M385 385 C350 450 305 478 245 478 C135 478 65 380 65 230 C65 80 140 -8 250 -8 C315 -8 365 25 400 85'], []),
'd': (540, ['M420 735 L420 0', 'M420 430 C380 465 335 478 280 478 C150 478 65 370 65 220 C65 80 135 -8 235 -8 C310 -8 375 45 420 115'], [(420, 735, -1), (420, 0, 1)]),
'e': (460, ['M75 255 L395 270 C400 400 335 478 240 478 C135 478 65 375 65 230 C65 80 145 -8 260 -8 C330 -8 380 25 412 80'], []),
'f': (330, ['M135 0 L135 560 C135 690 190 748 270 748 C310 748 335 735 350 710', 'M45 455 L290 455'], [(135, 0)]),
'g': (490, ['M400 455 L400 -40 C400 -170 330 -228 220 -228 C150 -228 105 -205 75 -165', 'M400 430 C360 465 320 478 270 478 C145 478 65 375 65 235 C65 95 135 10 230 10 C300 10 360 60 400 125'], []),
'h': (550, ['M115 735 L115 0', 'M115 335 C160 435 230 478 300 478 C390 478 430 420 430 330 L430 0'], [(115, 735, -1), (115, 0), (430, 0)]),
'i': (260, ['M130 470 L130 0', '1.15 M130 650 L131 651'], [(130, 470, -1), (130, 0)]),
'j': (250, ['M140 470 L140 -60 C140 -165 95 -220 20 -232', '1.15 M140 650 L141 651'], [(140, 470, -1)]),
'k': (510, ['M115 735 L115 0', '.75 M125 210 L385 470', 'M210 285 L450 0'], [(115, 735, -1), (115, 0), (390, 470), (455, 0)]),
'l': (260, ['M130 735 L130 0'], [(130, 735, -1), (130, 0)]),
'm': (820, ['M115 470 L115 0', 'M115 335 C155 435 220 478 285 478 C370 478 405 420 405 330 L405 0', 'M405 335 C445 435 510 478 575 478 C660 478 700 420 700 330 L700 0'], [(115, 470, -1), (115, 0), (405, 0), (700, 0)]),
'n': (550, ['M115 470 L115 0', 'M115 335 C160 435 230 478 300 478 C390 478 430 420 430 330 L430 0'], [(115, 470, -1), (115, 0), (430, 0)]),
'o': (510, ['M255 478 C140 478 65 380 65 235 C65 90 140 -8 255 -8 C370 -8 445 90 445 235 C445 380 370 478 255 478'], []),
'p': (540, ['M115 470 L115 -225', 'M115 345 C160 440 215 478 285 478 C395 478 470 380 470 240 C470 90 385 -8 265 -8 C205 -8 150 15 115 50'], [(115, 470, -1), (115, -225)]),
'q': (530, ['M415 465 L415 -225', 'M415 430 C375 465 330 478 280 478 C150 478 65 370 65 220 C65 80 135 -8 235 -8 C310 -8 370 45 415 115'], [(415, -225)]),
'r': (390, ['M115 470 L115 0', 'M115 325 C150 430 210 478 275 478 C310 478 340 468 365 445'], [(115, 470, -1), (115, 0)]),
's': (400, ['M320 400 C290 455 255 478 200 478 C130 478 85 435 85 370 C85 220 335 270 335 125 C335 40 275 -8 185 -8 C125 -8 80 20 55 80'], []),
't': (340, ['M140 600 L140 130 C140 30 175 -8 235 -8 C275 -8 305 10 330 45', 'M45 455 L300 455'], []),
'u': (550, ['M110 470 L110 140 C110 40 155 -8 235 -8 C310 -8 380 40 425 130', 'M425 470 L425 0'], [(110, 470, -1), (425, 470, -1), (425, 0, 1)]),
'v': (490, ['M65 470 L248 -8', '.62 M248 -8 L430 470'], [(65, 470), (430, 470)]),
'w': (740, ['M60 470 L225 -8', '.62 M225 -8 L370 440', 'M370 440 L520 -8', '.62 M520 -8 L680 470'], [(60, 470), (680, 470)]),
'x': (490, ['M75 470 L420 0', '.65 M410 470 L70 0'], [(75, 470), (410, 470), (70, 0), (420, 0)]),
'y': (490, ['M65 470 L255 0', '.7 M430 470 L255 0 C205 -130 160 -215 60 -225'], [(65, 470), (430, 470)]),
'z': (440, ['M70 395 L78 458 L360 458 L60 12 L370 12 L385 80'], []),
}
NU = {
'0': (520, ['M260 678 C140 678 75 540 75 335 C75 130 140 -8 260 -8 C380 -8 445 130 445 335 C445 540 380 678 260 678'], []),
'1': (520, ['M130 560 L275 678 L275 0'], [(275, 0)]),
'2': (520, ['M85 530 C115 630 175 678 260 678 C360 678 415 610 415 510 C415 350 250 210 80 14 L425 14 L450 100'], []),
'3': (520, ['M95 580 C130 645 180 678 250 678 C350 678 400 610 400 525 C400 420 320 365 200 362', 'M200 362 C350 362 435 300 435 180 C435 60 345 -8 230 -8 C155 -8 100 20 65 80'], []),
'4': (520, ['M350 0 L350 670 L55 195 L470 195'], [(350, 0)]),
'5': (520, ['M425 664 L150 664 L120 375 C160 410 210 425 260 425 C370 425 440 340 440 215 C440 75 350 -8 225 -8 C155 -8 105 15 70 65'], []),
'6': (520, ['M400 660 C210 610 80 450 80 230 C80 80 150 -8 265 -8 C380 -8 445 80 445 205 C445 325 375 405 275 405 C200 405 130 365 95 290'], []),
'7': (520, ['M65 580 L75 664 L450 664 C330 460 240 240 215 -5'], []),
'8': (520, ['M260 678 C160 678 105 615 105 530 C105 350 435 390 435 175 C435 60 365 -8 260 -8 C155 -8 85 60 85 170 C85 370 410 350 410 530 C410 615 360 678 260 678'], []),
'9': (520, ['M120 10 C310 60 440 220 440 440 C440 590 370 678 255 678 C140 678 75 590 75 465 C75 345 145 265 245 265 C320 265 390 305 425 380'], []),
}
dot = '1.2 M{0} {1} L{2} {3}'
def D(x, y): return dot.format(x, y, x + 1, y + 1)
PU = {
' ': (250, [], []), '.': (230, [D(115, 45)], []), ',': (230, ['1.1 M120 50 L121 51', '.8 M130 45 C135 -30 105 -90 60 -120'], []), ':': (240, [D(120, 45), D(120, 400)], []), ';': (240, [D(120, 400), '1.1 M120 50 L121 51', '.8 M130 45 C135 -30 105 -90 60 -120'], []),
'!': (260, ['M130 700 L130 215', D(130, 45)], []), '?': (430, ['M75 590 C105 670 160 708 220 708 C310 708 360 650 360 570 C360 430 210 420 210 215', D(210, 45)], []), "'": (190, ['M95 700 L95 520'], []), '"': (320, ['M95 700 L95 520', 'M225 700 L225 520'], []),
'’': (210, ['1.1 M105 670 L106 671', '.8 M118 665 C122 600 95 550 55 525'], []), '‘': (210, ['1.1 M105 550 L106 551', '.8 M92 555 C88 620 115 670 155 695'], []), '“': (370, ['1.1 M105 550 L106 551', '.8 M92 555 C88 620 115 670 155 695', '1.1 M265 550 L266 551', '.8 M252 555 C248 620 275 670 315 695'], []), '”': (370, ['1.1 M105 670 L106 671', '.8 M118 665 C122 600 95 550 55 525', '1.1 M265 670 L266 671', '.8 M278 665 C282 600 255 550 215 525'], []),
'-': (340, ['M65 245 L275 245'], []), '–': (560, ['M50 245 L510 245'], []), '—': (900, ['M50 245 L850 245'], []), '−': (520, ['M80 330 L440 330'], []), '+': (520, ['M80 330 L440 330', 'M260 150 L260 510'], []), '×': (520, ['M130 460 L390 200', 'M390 460 L130 200'], []), '=': (520, ['M80 410 L440 410', 'M80 250 L440 250'], []),
'/': (400, ['M50 -60 L350 740'], []), '(': (320, ['M260 760 C70 600 70 80 260 -100'], []), ')': (320, ['M60 760 C250 600 250 80 60 -100'], []), '[': (310, ['M250 740 L110 740 L110 -90 L250 -90'], []), ']': (310, ['M60 740 L200 740 L200 -90 L60 -90'], []), '%': (760, ['.8 M600 700 L160 -20', '.8 M190 700 C110 700 80 620 80 530 C80 440 110 360 190 360 C270 360 300 440 300 530 C300 620 270 700 190 700', '.8 M570 330 C490 330 460 250 460 160 C460 70 490 -10 570 -10 C650 -10 680 70 680 160 C680 250 650 330 570 330'], []),
'&': (700, ['M640 0 C480 110 210 440 190 560 C180 650 230 708 310 708 C385 708 430 655 425 580 C415 430 80 380 80 170 C80 60 160 -8 280 -8 C450 -8 560 140 600 350'], []), '·': (250, [D(125, 260)], []), '•': (320, ['1.9 M160 270 L161 271'], []), '…': (720, [D(120, 45), D(360, 45), D(600, 45)], []), '#': (560, ['.75 M220 660 L140 20', '.75 M420 660 L340 20', '.75 M80 440 L500 440', '.75 M60 230 L480 230'], []), '*': (400, ['.8 M200 700 L200 420', '.8 M80 630 L320 490', '.8 M320 630 L80 490'], []), '_': (500, ['M0 -90 L500 -90'], []),
'<': (480, ['M400 540 L90 330 L400 120'], []), '>': (480, ['M80 540 L390 330 L80 120'], []), '→': (760, ['M70 330 L670 330', 'M480 500 L680 330 L480 160'], []), '←': (760, ['M90 330 L690 330', 'M280 500 L80 330 L280 160'], []), '`': (260, ['M70 720 L180 590'], []), '°': (320, ['.7 M160 700 C100 700 75 650 75 600 C75 550 100 500 160 500 C220 500 245 550 245 600 C245 650 220 700 160 700'], []), '@': (820, ['.7 M560 420 C480 510 270 470 270 280 C270 130 460 110 560 280 L560 420 L560 230 C560 130 720 150 720 360 C720 560 590 690 410 690 C210 690 80 530 80 320 C80 90 230 -60 430 -60 C520 -60 590 -40 650 0'], []),
}
# pen: half widths along and across the nib, nib angle, corner power; k: width of letters; slant; serif size; steps: how many straight cuts a curve gets (0 smooth)
# feet: diamond pen feet as in a scribe's book hand; deco: capitals get a hairline beside the stem and a spur; old: round-backed d
OLD = {'d': (520, ['M250 440 C140 410 65 330 65 215 C65 80 140 -8 250 -8 C370 -8 445 90 445 225 C445 430 330 600 130 735'], []), 't': (340, ['M150 580 L150 130 C150 30 185 -8 245 -8 C280 -8 305 10 330 45', 'M45 452 L300 452'], []),
       'g': (490, ['M400 440 L400 -40 C400 -170 330 -228 220 -228 C150 -228 105 -205 75 -165', 'M430 456 L270 470 C145 470 65 375 65 235 C65 95 135 10 230 10 C300 10 360 60 400 125'], [])}
FONTS = {
'Arno Text':    dict(a=46, b=13, ang=37, p=9, k=.90, slant=0, serif=0, feet=40, ink=.8, steps=5, caps=False, track=16, old=True, deco=.6),
'Arno Titling': dict(a=62, b=8, ang=41, p=16, k=.86, slant=0, serif=0, feet=66, ink=0, steps=3, caps=False, track=20, old=True, deco=1),
'Arno Hand':    dict(a=42, b=9, ang=44, p=9, k=.80, slant=.15, serif=0, feet=0, ink=1.6, steps=6, caps=False, track=10, old=True, deco=0),
'Arno Forge':   dict(a=56, b=20, ang=39, p=14, k=.86, slant=0, serif=0, feet=46, ink=0, steps=3, caps=False, track=24, old=False, deco=0),
}
def path(s, steps):
    s = s.strip(); w = 1.0
    if s[0] != 'M': q, s = s.split(' ', 1); w = float(q)
    t = re.findall(r'[MLC]|-?[\d.]+', s); out = []; i = 0; P = None
    while i < len(t):
        c = t[i]; n = dict(M=2, L=2, C=6)[c]; v = np.array([float(q) for q in t[i + 1:i + 1 + n]]).reshape(-1, 2); i += 1 + n
        if c == 'M': P = v[0]; out.append([P]); continue
        if c == 'L': kn = [P, v[0]]
        else:
            m = steps or 26; u = np.linspace(0, 1, m + 1)[:, None]; kn = list((1 - u) ** 3 * P + 3 * (1 - u) ** 2 * u * v[0] + 3 * (1 - u) * u * u * v[1] + u ** 3 * v[2])
        for a, b in zip(kn, kn[1:]): m = max(1, int(np.hypot(*(b - a)) / 5)); out[-1] += [a + (b - a) * j / m for j in range(1, m + 1)]
        P = v[-1]
    return w, [np.array(q) for q in out]
G = 5
STEM = dict(B=130, D=130, E=130, F=130, H=130, I=135, K=130, L=130, P=130, R=130, C=82, G=82, O=82, Q=82, U=125, T=295, N=130)  # where a capital carries its ornament
R_ = lambda f: f['feet'] + 30
def field(adv, strokes, serifs, f, sc=1.0, cap=0):
    X0, X1, Y0, Y1 = -190, adv * f['k'] * sc + 230, -330, 860; xs = np.arange(X0, X1 + G, G, np.float32); ys = np.arange(Y0, Y1 + G, G, np.float32); X, Y = np.meshgrid(xs, ys); d = np.full(X.shape, 9.0, np.float32); a = math.radians(f['ang']); c, s = math.cos(a), math.sin(a); hv = 1 if sc == 1 else 1.0
    def stamp(P, ha, hb, p, c, s):
        r = np.full(X.shape, 9.0, np.float32); R = max(ha, hb) + 14
        for x, y in P:
            i0, i1 = max(0, int((x - R - X0) / G)), int((x + R - X0) / G) + 2; j0, j1 = max(0, int((y - R - Y0) / G)), int((y + R - Y0) / G) + 2; dx, dy = X[j0:j1, i0:i1] - x, Y[j0:j1, i0:i1] - y; q = (np.abs((dx * c + dy * s) / ha) ** p + np.abs((dy * c - dx * s) / hb) ** p) ** (1 / p) - 1; r[j0:j1, i0:i1] = np.minimum(r[j0:j1, i0:i1], q)
        return r
    def join(p, q, k): h = np.clip(.5 + .5 * (q - p) / k, 0, 1); return q * (1 - h) + p * h - k * h * (1 - h)
    lo, hi = -999, 999
    for st in strokes:
        w, parts = path(st, f['steps'])
        for P in parts: P = P * [f['k'] * sc, sc]; d = np.minimum(d, stamp(P, f['a'] * w, f['b'] * (.5 + .5 * w) if w < 1 else f['b'] * (w if w < 1.15 else f['a'] / f['b'] * .82), f['p'], c, s))
    if f['serif']:
        for q in serifs:
            x, y, side = (*q, 0)[:3]; x, y = x * f['k'] * sc, y * sc; L = f['serif']; z = 1 if y <= 0 or y == 306 * sc else -1; yy = y + z * 8; x0, x1 = x - L * (1 if side <= 0 else .35), x + L * (1 if side >= 0 else .35); t = np.linspace(0, 1, 34)[:, None]; P = np.hstack([x0 + (x1 - x0) * t, np.full((34, 1), yy)])
            if side == -1 and z < 0 and abs(y) not in (700 * sc,): P[:, 1] -= (1 - t[:, 0]) * 34  # entry stroke slopes like a pen lead-in
            d = join(d, stamp(P, 15, 11, 3, 1, 0), .55)
        ends = [q[1] * sc for q in serifs]
        for y in set(ends): d = np.where(((Y < y - 3) & (Y > y - 60) if y <= 0 else (Y > y + 3) & (Y < y + 60)) & (np.min([np.abs(X - q[0] * f['k'] * sc) for q in serifs if q[1] * sc == y], 0) < f['serif'] + 22), 3.0, d)
    if f.get('feet'):  # a diamond where the pen sets down and lifts
        for q in serifs:
            x, y = q[0] * f['k'] * sc, q[1] * sc; R = f['feet']; z = 1 if y <= 0 or q[1] == 306 else -1; d = np.minimum(d, stamp([(x, y + z * R * .62)], R * 1.06, R * .92, 1.15, 1, 0))
        d = np.where((Y < -14) & (Y > -120) & (np.min([np.abs(X - q[0] * f['k'] * sc) for q in serifs if q[1] == 0] or [np.full(X.shape, 999.)], 0) < R_(f)), 3.0, d) if serifs else d
    if f.get('deco') and cap:
        x = cap * f['k']; e = f['deco']; d = np.minimum(d, stamp([(x, 372)], 74 * e, 58 * e, 1.1, 1, 0))
        if e == 1: d = np.minimum(d, stamp(np.c_[np.full(90, x + 96), np.linspace(95, 610, 90)], 6, 6, 2, 1, 0)); d = np.minimum(d, np.minimum(stamp([(x + 96, 80)], 17, 26, 1.1, 1, 0), stamp([(x + 96, 625)], 17, 26, 1.1, 1, 0)))
    if f['ink']: d = d + .012 * f['ink'] * (np.sin(X * .041 + Y * .023) + np.sin(Y * .057 - X * .019 + 1.7))
    return xs, ys, d
def contours(xs, ys, d):
    h, w = d.shape; ins = d < 0; seg = {}
    def cut(j0, i0, j1, i1): a, b = d[j0, i0], d[j1, i1]; t = a / (a - b); return (xs[i0] + (xs[i1] - xs[i0]) * t, ys[j0] + (ys[j1] - ys[j0]) * t)
    code = ins[:-1, :-1] * 1 + ins[:-1, 1:] * 2 + ins[1:, 1:] * 4 + ins[1:, :-1] * 8
    E = lambda j, i, e: ((j, i, 0), (j, i + 1, 1), (j + 1, i, 0), (j, i, 1))[e]  # bottom, right, top, left edge keys
    T = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    for j, i in zip(*np.nonzero((code > 0) & (code < 15))):
        for a, b in T[int(code[j, i])]: seg[E(j, i, b)] = E(j, i, a)
    pos = lambda k: cut(k[0], k[1], k[0], k[1] + 1) if k[2] == 0 else cut(k[0], k[1], k[0] + 1, k[1])
    out = []
    while seg:
        k0 = next(iter(seg)); L = []; k = k0
        while k in seg: n = seg.pop(k); L.append(pos(k)); k = n
        if len(L) > 6: out.append(np.array(L))
    return out
def thin(P, tol):
    def rdp(a, b):
        st = [(a, b)]; keep = {a, b}
        while st:
            a, b = st.pop()
            if b - a < 2: continue
            p, q = P[a], P[b]; v = q - p; L = np.hypot(*v) or 1; e = np.abs(v[0] * (P[a + 1:b, 1] - p[1]) - v[1] * (P[a + 1:b, 0] - p[0])) / L; m = int(e.argmax())
            if e[m] > tol: keep.add(a + 1 + m); st += [(a, a + 1 + m), (a + 1 + m, b)]
        return keep
    far = int(np.hypot(*(P - P[0]).T).argmax()); return P[sorted(rdp(0, far) | rdp(far, len(P) - 1))]
def build(name, f, out):
    gl = [(None, 500, [])]; cm = {}; low = {} if f['caps'] else {**LO, **(OLD if f['old'] else {})}
    items = {**{k: (v, 1) for k, v in {**UP, **NU, **PU, **low}.items()}, **({k.lower(): (v, .79) for k, v in UP.items()} if f['caps'] else {})}
    for ch, ((adv, st, sf), sc) in sorted(items.items()):
        cs = []
        if st:
            xs, ys, d = field(adv, st, sf, f, sc, STEM.get(ch, 0)); cs = [thin(c, .9) for c in contours(xs, ys, d)]; cs = [c * [1, 1] + np.c_[c[:, 1] * f['slant'], 0 * c[:, 1]] for c in cs]
        cm[ord(ch)] = len(gl); gl.append((ch, round(adv * f['k'] * sc + f['track']), [np.round(c + [f['track'] / 2, 0]).astype(int) for c in cs]))
    glyf = b''; loca = [0]; hm = b''; bx = [0, 0, 0, 0]; mp = mc = 0
    for ch, adv, cs in gl:
        cs = [c for c in cs if len(c) > 2]
        if cs:
            A = np.vstack(cs); x0, y0 = A.min(0); x1, y1 = A.max(0); bx = [min(bx[0], x0), min(bx[1], y0), max(bx[2], x1), max(bx[3], y1)]; mp = max(mp, len(A)); mc = max(mc, len(cs)); g = struct.pack('>hhhhh', len(cs), x0, y0, x1, y1) + b''.join(struct.pack('>H', e) for e in np.cumsum([len(c) for c in cs]) - 1) + b'\0\0'; dl = np.diff(np.vstack([[0, 0], A]), axis=0); fl = xb = yb = b''
            for dx, dy in dl:
                q = 1
                if dx == 0: q |= 16
                elif abs(dx) < 256: q |= 2 | (16 if dx > 0 else 0); xb += bytes([abs(int(dx))])
                else: xb += struct.pack('>h', dx)
                if dy == 0: q |= 32
                elif abs(dy) < 256: q |= 4 | (32 if dy > 0 else 0); yb += bytes([abs(int(dy))])
                else: yb += struct.pack('>h', dy)
                fl += bytes([q])
            g += fl + xb + yb; g += b'\0' * (-len(g) % 4); lsb = x0
        else: g = b''; lsb = 0
        glyf += g; loca.append(len(glyf)); hm += struct.pack('>Hh', adv, lsb)
    codes = sorted(cm); segs = [(c, c, (cm[c] - c) & 0xffff) for c in codes] + [(0xffff, 0xffff, 1)]; n = len(segs); sr = 2 ** int(math.log2(n)) * 2
    sub = struct.pack('>HHHHHHH', 4, 16 + 8 * n, 0, n * 2, sr, int(math.log2(sr / 2)), n * 2 - sr) + b''.join(struct.pack('>H', s[1]) for s in segs) + b'\0\0' + b''.join(struct.pack('>H', s[0]) for s in segs) + b''.join(struct.pack('>H', s[2]) for s in segs) + b'\0\0' * n
    ps = name.replace(' ', ''); nm = [(1, name), (2, 'Regular'), (3, ps + '-1'), (4, name), (5, 'Version 1.0'), (6, ps)]; sto = b''; rec = b''
    for i, s in nm: e = s.encode('utf-16-be'); rec += struct.pack('>HHHHHH', 3, 1, 0x409, i, len(e), len(sto)); sto += e
    asc, desc = 880, 280
    tb = {'head': struct.pack('>IIIIHHqqhhhhHHhhh', 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, 1000, 0, 0, *[int(q) for q in bx], 0, 8, 2, 1, 0), 'hhea': struct.pack('>IhhhHhhhhhhhhhhhH', 0x10000, asc, -desc, 0, max(g[1] for g in gl), 0, 0, int(bx[2]), 1, 0, 0, 0, 0, 0, 0, 0, len(gl)),
          'maxp': struct.pack('>IHHHHHHHHHHHHHH', 0x10000, len(gl), mp, mc, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0), 'hmtx': hm, 'cmap': struct.pack('>HHHHI', 0, 1, 3, 1, 12) + sub, 'loca': b''.join(struct.pack('>I', q) for q in loca), 'glyf': glyf, 'name': struct.pack('>HHH', 0, len(nm), 6 + 12 * len(nm)) + rec + sto, 'post': struct.pack('>IIhhIIIII', 0x30000, 0, -100, 50, 0, 0, 0, 0, 0),
          'OS/2': struct.pack('>HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHII', 3, 500, 400, 5, 0, 600, 600, 0, 75, 600, 600, 0, 350, 50, 250, 0, b'\0' * 10, 1, 0, 0, 0, b'IRON', 64, codes[0], codes[-1], asc, -desc, 0, asc, desc, 1, 0) + struct.pack('>hhHHH', 470, 700, 0, 32, 1)}
    nt = len(tb); q = 2 ** int(math.log2(nt)) * 16; off = 12 + 16 * nt; hd = struct.pack('>IHHHH', 0x10000, nt, q, int(math.log2(q / 16)), nt * 16 - q); body = b''; csum = lambda b: sum(struct.unpack(f'>{len(b) // 4}I', b)) & 0xffffffff; ho = 0
    for t in sorted(tb): b = tb[t]; p = b + b'\0' * (-len(b) % 4); ho = off + len(body) if t == 'head' else ho; hd += struct.pack('>4sIII', t.encode(), csum(p), off + len(body), len(b)); body += p
    all_ = bytearray(hd + body); all_[ho + 8:ho + 12] = struct.pack('>I', (0xB1B0AFBA - csum(bytes(all_))) & 0xffffffff); fn = os.path.join(out, name.lower().replace(' ', '-') + '.ttf'); open(fn, 'wb').write(all_); print(name, len(gl), 'glyphs', len(all_) // 1024, 'KB', flush=True)
if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/public/fonts'); only = os.environ.get('ONLY'); os.makedirs(o, exist_ok=True); [build(n, f, o) for n, f in FONTS.items() if not only or only == n]
