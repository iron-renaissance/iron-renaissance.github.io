"""Painted portraits of the soldiers only one kingdom has. Each is put together from the project's own paintings:
a soldier's face from art/incoming/faces.png under the wound turban of Zahran's sultan (kingdoms-six-kings-and-banners.webp).
python3 art/ui/own_faces.py   (needs Pillow and numpy). Writes art/ui/own-faces/<who>.<colour>.png; halls.py puts them in the game."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(HERE, '../incoming'); OUT = os.path.join(HERE, 'own-faces'); os.makedirs(OUT, exist_ok=True); K = 4; S = 192
faces = Image.open(f'{IN}/faces.png').convert('RGB'); kings = Image.open(f'{IN}/kingdoms-six-kings-and-banners.webp').convert('RGB'); W = 1536 / 7; Y = [0, 212, 411, 612, 808, 1024]
def cell(x, y): return faces.crop((round(x * W) + 4, Y[y] + 4, round(x * W + W) - 4, Y[y + 1] - 4))
# the turban, outlined by hand on the painting enlarged four times (origin 512, 30)
EDGE = [(66, 470), (64, 400), (84, 340), (120, 290), (180, 225), (250, 182), (322, 156), (352, 128), (400, 92), (450, 72), (500, 65), (560, 76), (600, 100), (622, 132), (655, 155), (662, 178), (715, 190), (765, 232), (805, 285), (826, 345), (838, 400), (846, 460), (838, 520), (815, 580), (778, 630), (735, 662), (718, 655), (722, 600), (714, 540), (714, 480), (704, 440), (680, 405), (640, 380), (600, 366), (540, 366), (490, 372), (450, 386), (410, 415), (378, 448), (340, 500), (300, 545), (262, 580), (250, 630), (250, 730), (200, 712), (150, 670), (115, 620), (80, 560)]
def turban(tint):
    im = kings.crop((512, 30, 768, 300)).resize((1024, 1080), Image.LANCZOS); m = Image.new('L', im.size); ImageDraw.Draw(m).polygon(EDGE, fill=255); m = m.filter(ImageFilter.GaussianBlur(2.5)); a = np.asarray(im).astype(float) / 255
    # a common soldier has no jewel: gold and stone become a plain iron boss
    hole = Image.new('L', im.size); ImageDraw.Draw(hole).polygon([(505, 240), (540, 180), (585, 165), (635, 185), (668, 245), (655, 310), (712, 420), (600, 372), (450, 392), (535, 315)], fill=255); h = np.asarray(hole.filter(ImageFilter.GaussianBlur(3))).astype(float)[..., None] / 255
    sat = np.clip((a.max(2) - a.min(2) - .10) / .10, 0, 1)[..., None]; dark = np.clip((.38 - a.max(2)) / .1, 0, 1)[..., None]; g = a.mean(2, keepdims=True); a = a * (1 - h * np.maximum(sat, dark)) + g * np.array([.80, .80, .84]) * h * np.maximum(sat, dark)
    return Image.fromarray((np.clip(a * np.array(tint), 0, 1) * 255).astype('uint8')), m
def red(c):  # team blue becomes team red, as in faces.py
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; m = (np.clip((b - np.maximum(r, g)) / .06 - .5, 0, 1) * np.clip((1 - np.minimum(r, g) / np.maximum(b, .02) - .30) / .15, 0, 1))[..., None]; return c * (1 - m) + np.stack([b * .92, g * .42, r * .62], 2) * m
#        face    middle of the brow, turban size and tint, how dark the skin is, the old helmet's outline below the brow
WHO = {'camel': ((6, 1), (125, 76), .92, (.90, .80, .64), .86, [(0, 0), (211, 0), (211, 95), (163, 95), (160, 76), (66, 74), (60, 98), (44, 102), (0, 102)]),
       'scimitar': ((5, 1), (123, 74), .95, (.84, .82, .79), .84, [(0, 0), (211, 0), (211, 138), (186, 138), (160, 112), (157, 78), (70, 74), (64, 108), (58, 128), (36, 142), (0, 142)])}
UP = 22  # room above for the turban
for n, (at, brow, z, tint, dark, off) in WHO.items():
    f = cell(*at); f = f.resize((211 * K, 191 * K), Image.LANCZOS); w, h = 211 * K, (191 + UP) * K; a = np.zeros((h, w, 3)); a[UP * K:] = np.asarray(f).astype(float) / 255; y, x = np.mgrid[0:h, 0:w]; eye = (brow[1] + UP) * K
    bg = np.asarray(cell(6, 1).crop((4, 20, 40, 60)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))).astype(float) / 255
    skin = np.clip((a[..., 0] - a[..., 2] - .10) / .08, 0, 1)[..., None] * np.clip((y - eye + 20) / 40, 0, 1)[..., None] * np.clip((x - 56 * K) / 30, 0, 1)[..., None] * np.clip((172 * K - x) / 30, 0, 1)[..., None]; a = a * (1 - skin) + a * np.array([dark, dark * .93, dark * .86]) * skin
    top = Image.new('L', (w, h)); ImageDraw.Draw(top).polygon([(q * K, (r + (UP if r else 0)) * K) for q, r in off], fill=255); t = np.asarray(top.filter(ImageFilter.GaussianBlur(5))).astype(float)[..., None] / 255; a = a * (1 - t) + bg * t
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')); q, m = turban(tint); q, m = [v.resize((round(v.width * z), round(v.height * z)), Image.LANCZOS) for v in (q, m)]; ox, oy = round(brow[0] * K - 572 * z), round(eye - 384 * z)
    # a steel point in the middle of the turban, as on the soldier in the field
    px, py = ox + 500 * z, oy + 92 * z; d = ImageDraw.Draw(im); d.polygon([(px - 62 * z, py + 40 * z), (px - 22 * z, py - 48 * z), (px, py - 110 * z), (px + 22 * z, py - 48 * z), (px + 62 * z, py + 40 * z)], fill=(112, 114, 120), outline=(28, 26, 28)); d.polygon([(px - 44 * z, py + 40 * z), (px - 14 * z, py - 46 * z), (px - 2, py - 98 * z), (px - 6 * z, py + 40 * z)], fill=(168, 170, 174)); d.polygon([(px + 24 * z, py + 40 * z), (px + 12 * z, py - 40 * z), (px + 2, py - 92 * z), (px + 56 * z, py + 40 * z)], fill=(74, 75, 82))
    sh = Image.new('L', im.size); sh.paste(m, (ox, oy + 12), m); im.paste(Image.new('RGB', im.size, (22, 14, 10)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * .62)); im.paste(q, (ox, oy), m)
    c = im.crop((0, h - w, w, h)).resize((S, S), Image.LANCZOS); c.save(f'{OUT}/{n}.azure.png'); v = np.asarray(c).astype(float) / 255; Image.fromarray((np.clip(red(v), 0, 1) * 255).astype('uint8')).save(f'{OUT}/{n}.crimson.png')
