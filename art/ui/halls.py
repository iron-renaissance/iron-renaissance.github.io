"""Panel pictures of the houses, halls and soldiers that a kingdom has in its own style, cut from the finished game pictures.
python3 art/ui/halls.py   (needs Pillow; run again after a kingdom's sheet was packed). Writes game/public/art/halls.webp and halls.json."""
import json, os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/public/art'); SHEETS = {'zahran': 'z', 'court': 'z', 'solmere': 's', 'astravale': 'a', 'norhald': 'n', 'jinhai': 'j', 'valmora': 'v'}; SIZE = 160
SHOW = {'tc1': 'tc1', 'tc2': 'tc2', 'tc3': 'tc3', 'tc4': 'tc4', 'tc5': 'tc5', 'h1': 'house1', 'h3': 'house3', 'market': 'market'}; put = []
for name, first in SHEETS.items():
    if not os.path.exists(f'{OUT}/{name}.json'): continue
    d = json.load(open(f'{OUT}/{name}.json')); page = [Image.open(f'{OUT}/{f}').convert('RGBA') for f in d['files']]
    for k, as_ in SHOW.items():
        if f'{first}{k}.azure' not in d['frames']: continue
        p, x, y, w, h, *_ = d['frames'][f'{first}{k}.azure']; c = page[p].crop((x, y, x + w, y + h)); c = c.crop(c.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox())  # without the soft shadow around it
        s = SIZE / max(c.size); put.append((f'{first}b.{as_}', c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.LANCZOS)))
FACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'own-faces')  # portraits of a kingdom's own soldiers, painted by own_faces.py
for f in sorted(os.listdir(FACES)):
    if f.endswith('.png'): put.append(('p.' + f[:-4], Image.open(f'{FACES}/{f}').convert('RGBA').resize((SIZE, SIZE), Image.LANCZOS)))
cols = 8; rows = -(-len(put) // cols); at = Image.new('RGBA', (cols * (SIZE + 2), rows * (SIZE + 2))); fr = {}
for i, (n, c) in enumerate(put): x, y = i % cols * (SIZE + 2), i // cols * (SIZE + 2); at.paste(c, (x, y)); fr[n] = [x, y, *c.size]
at.save(f'{OUT}/halls.webp', quality=88, method=6); json.dump({'frames': fr}, open(f'{OUT}/halls.json', 'w'), separators=(',', ':')); print(len(put), at.size, os.path.getsize(f'{OUT}/halls.webp') // 1024, 'KB')
