"""Nook & Cranny's art: renders every object of the kit (objects.py) and packs them for the game.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow numpy   # once, about 400 MB
    npm run nook:art                          everything that changed since the last time
    npm run nook:art -- --only duck,cat       only these (the others come from the last render)
    npm run nook:art -- --draft               quarter of the pixels: quick, to judge shapes and the scene

Renders are kept in test-results/nook-art/ (not in git), each with a fingerprint of the code that made it, so a
second run only redoes what changed. Workers render next to each other, one per core. Written:

    games/nook/art/atlas.webp     every object, PX pixels per unit
    games/nook/art/shadows.webp   their shadows, small and soft
    games/nook/art/ground.webp    the ground of the scene
    games/nook/art/atlas.js       where each one is, its anchor, and its shape as bits (for tapping and the tests)
"""
import argparse
import base64
import concurrent.futures as cf
import hashlib
import inspect
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'nook', 'art')
MASK_PX = 20            # the shape bits: pixels per unit
GROUND_PX = 110
SCENE = (22, 26)        # the size of the scene, in screen units

# name: (function, arguments). One function gives several sprites with other colours.
KIT = {
    'house-red': ('house', {}),
    'house-blue': ('house', dict(wall='#4c86b8', door='#e2473f', gable='bell', roof='#c9674a', seed=1)),
    'house-cream': ('house', dict(wall='#f3d79a', trim='#fbf6ea', door='#3f7fd6', gable='spout', roof='#b5553f', seed=2)),
    'house-green': ('house', dict(wall='#6fae8c', door='#8a5530', gable='step', roof='#5c6a86', seed=3)),
    'bakery': ('bakery', {}), 'flowerstall': ('flowerstall', {}), 'fountain': ('fountain', {}),
    'van': ('van', {}), 'boat': ('boat', {}), 'rowboat': ('rowboat', {}), 'swan': ('swan', {}),
    'tree': ('tree', {}), 'tree2': ('tree', dict(seed=5, c='#7dbb34')), 'cypress': ('cypress', {}),
    'bush': ('bush', {}), 'bush2': ('bush', dict(seed=8, c='#4fa83a', r=0.55)), 'hedge': ('hedge', {}),
    'parasol': ('parasol', {}), 'bench': ('bench', {}), 'lamp': ('lamp', {}), 'railing': ('railing', {}),
    'bicycle': ('bicycle', {}), 'bicycle-red': ('bicycle', dict(c='#e2473f')), 'postbox': ('postbox', {}), 'bookcase': ('bookcase', {}),
    'crate': ('crate', {}), 'barrel': ('barrel', {}), 'sack': ('sack', {}), 'bucket': ('bucket', {}), 'carton': ('carton', {}),
    'churn': ('churn', {}), 'signboard': ('signboard', {}), 'bollard': ('bollard', {}),
    'pot-pink': ('pot', {}), 'pot-yellow': ('pot', dict(c='#f9c738', seed=4)), 'planter': ('planter', {}),
    'tulips-red': ('tulips', {}), 'tulips-yellow': ('tulips', dict(c='#f9c738', seed=2)),
    'greengrocer': ('greengrocer', {}), 'apples': ('fruitcrate', {}), 'oranges': ('fruitcrate', dict(c='#f08a34')), 'gull': ('gull', {}),
    'wheelbarrow': ('wheelbarrow', {}), 'ladder': ('ladder', {}), 'cafetable': ('cafetable', {}), 'easel': ('easel', {}), 'suitcase': ('suitcase', {}),
    'football': ('football', {}), 'buoypost': ('buoypost', {}),
    'tuft': ('tuft', {}), 'daisies': ('tuft', dict(c='#fbf6ea', seed=3)), 'poppies': ('tuft', dict(c='#e2473f', seed=5)),
    'baker': ('person', dict(top='#fbf6ea', hat='chef', apron=True, carry='bread')),
    'gardener': ('person', dict(skin='#a86f4c', hair='#2f2233', top='#2f8f57', hat='straw', look='scarf')),
    'girl': ('person', dict(hair='#d9702a', top='#f287a6', style='buns', legs='#f3bf98', carry='balloon', look='dots')),
    'lady': ('person', dict(skin='#f3bf98', hair='#5b3a8c', top='#f9c738', style='long')),
    'boy': ('person', dict(skin='#8a5a3c', hair='#2f2233', top='#f08a34', legs='#3f7fd6', look='stripes')),
    'painter': ('person', dict(hair='#d9b04a', top='#8c67c9', apron=True, look='scarf')),
    'postie': ('person', dict(skin='#c98d62', hair='#3a2622', top='#3f7fd6', hat='cap')),
    'lemons': ('fruitcrate', dict(c='#ffd23a')), 'pumpkins': ('pumpkins', {}), 'vases': ('vases', {}), 'parcels': ('parcels', {}), 'breadcrate': ('breadcrate', {}), 'can': ('can', {}),
    # To find. After the dash: another colour, or another pose (`turn`, degrees round x, y, z).
    'duck': ('duck', {}), 'duck-back': ('duck', dict(turn=(0, 0, 140))),
    'clog': ('clog', {}), 'clog-red': ('clog', dict(c='#d9483c', d='#9c2a26', f='#f9c738')), 'clog-up': ('clog', dict(c='#d9a45c', d='#a8743a', turn=(0, 62, 20))),
    'letter': ('letter', {}), 'letter-kraft': ('letter', dict(c='#dba566', turn=(0, 9, 0))), 'letter-lean': ('letter', dict(turn=(0, -24, 14))),
    'key': ('key', {}), 'key-iron': ('key', dict(c='#56648a', d='#343f5c', turn=(0, 0, -35))), 'key-up': ('key', dict(turn=(68, 0, 52))),
    'teapot': ('teapot', {}), 'teapot-clay': ('teapot', dict(c='#d9703f', b='#a34a26', turn=(0, 0, 24))),
    'cat': ('cat', {}), 'cat-grey': ('cat', dict(c='#7f86a8', d='#565c80', w='#e4e6f2')), 'cat-black': ('cat', dict(c='#3b3550', d='#28233a', w='#5a5275')),
}

FIND = {'duck', 'clog', 'letter', 'key', 'teapot', 'cat'}
FIND_SCALE = 0.7        # what there is to find is made a bit smaller than it was modelled


def fingerprint(name, px):
    """The code this sprite depends on: the kit, its function, and the functions that one calls."""
    import objects
    seen, todo = {}, [KIT[name][0] if name != 'ground' else 'ground']
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen[f] = inspect.getsource(getattr(objects, f))
        todo += [g for g in re.findall(r'\b([a-z]\w*)\(', seen[f]) if callable(getattr(objects, g, None)) and getattr(objects, g).__module__ == 'objects']
    with open(os.path.join(HERE, 'kit.py')) as fh:
        return hashlib.sha1((fh.read() + json.dumps(seen, sort_keys=True) + json.dumps(KIT.get(name)) + str(px) + str(name.split('-')[0] in FIND and FIND_SCALE)).encode()).hexdigest()


def render(job):
    name, px, tmp, threads = job
    import kit
    import objects
    kit.THREADS = threads
    kit.reset()
    if name == 'ground':
        from PIL import Image
        objects.ground()
        a = kit.render_flat((0, 0, *SCENE), px, 16 if px == GROUND_PX else 6, outer=0.01)
        Image.fromarray((a[..., :3] * 255 + 0.5).astype('uint8')).save(os.path.join(tmp, 'ground.png'))
        meta = {}
    else:
        f, args = KIT[name]
        args = dict(args)
        with kit.group(rot=args.pop('turn', (0, 0, 0)), scale=FIND_SCALE if name.split('-')[0] in FIND else 1):
            getattr(objects, f)(**args)
        im, ax, ay = kit.render_sprite(px, kit.SAMPLES if px == kit.PX else 8, 0.5 if f == 'tuft' else 1)
        im.save(os.path.join(tmp, name + '.png'))
        meta = dict(ax=ax, ay=ay)
        im, sx, sy = kit.render_shadow()
        im.save(os.path.join(tmp, name + '-shadow.png'))
        meta.update(sx=sx, sy=sy)
    meta['print'] = fingerprint(name, px)
    with open(os.path.join(tmp, name + '.json'), 'w') as fh:
        json.dump(meta, fh)


def render_all(todo):
    """One process per picture (Blender keeps to one scene per process), one per core at a time."""
    def run(job):
        t = time.time()
        r = subprocess.run([sys.executable, os.path.abspath(__file__), '--job', json.dumps(job)], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(f'{job[0]}:\n{r.stderr[-1500:]}')
        print(f'  {job[0]:14} {time.time() - t:5.1f} s', flush=True)
    with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
        list(ex.map(run, todo))


def shelf(pics, width):
    """Pack pictures on shelves: {name: (x, y)}, height."""
    at, x, y, row = {}, 0, 0, 0
    for n, im in sorted(pics.items(), key=lambda p: -p[1].height):
        if x + im.width > width:
            x, y, row = 0, y + row + 8, 0
        at[n] = (x, y)
        x += im.width + 8
        row = max(row, im.height)
    return at, y + row


def pack(px, tmp):
    from PIL import Image
    import numpy as np
    import kit
    names = [n for n in KIT if os.path.exists(os.path.join(tmp, n + '.json'))]
    os.makedirs(OUT, exist_ok=True)
    pics = {n: Image.open(os.path.join(tmp, n + '.png')).convert('RGBA') for n in names}
    meta = {n: json.load(open(os.path.join(tmp, n + '.json'))) for n in names}
    at, h = shelf(pics, 3072)      # neither side over 4096: some phones can't go bigger
    atlas = Image.new('RGBA', (3072, h))
    frames = {}
    for n, im in pics.items():
        atlas.paste(im, at[n])
        k = MASK_PX / px
        mw, mh = max(1, round(im.width * k)), max(1, round(im.height * k))
        bits = np.asarray(im.getchannel('A').resize((mw, mh), Image.BOX)) > 110
        frames[n] = dict(x=at[n][0], y=at[n][1], w=im.width, h=im.height, ax=round(meta[n]['ax'], 1), ay=round(meta[n]['ay'], 1),
                         mw=mw, mh=mh, m=base64.b64encode(np.packbits(bits).tobytes()).decode())
    atlas.save(os.path.join(OUT, 'atlas.webp'), quality=86, alpha_quality=90, method=6)
    sh = {n: Image.open(os.path.join(tmp, n + '-shadow.png')) for n in names if 'sx' in meta[n]}
    at, h = shelf(sh, 1024)
    sheet = Image.new('L', (1024, h))
    for n, im in sh.items():
        sheet.paste(im, at[n])
        frames[n]['s'] = [*at[n], im.width, im.height, round(meta[n]['sx'], 1), round(meta[n]['sy'], 1)]
    ink = Image.new('RGBA', sheet.size, (0x3a, 0x2a, 0x6a, 0))
    ink.putalpha(sheet)
    ink.save(os.path.join(OUT, 'shadows.webp'), quality=70, alpha_quality=70, method=6)
    if os.path.exists(os.path.join(tmp, 'ground.png')):
        Image.open(os.path.join(tmp, 'ground.png')).save(os.path.join(OUT, 'ground.webp'), quality=80, method=6)
    with open(os.path.join(OUT, 'atlas.js'), 'w') as fh:
        fh.write('// Made by blender/nook/art.py (npm run nook:art). Pixels per unit, then per object: where it is in the atlas,\n'
                 '// its anchor, its shape as bits (mw x mh, MASK_PX per unit) and s = its shadow [x, y, w, h, anchor x, anchor y].\n'
                 f'export const PX = {px}, SHADOW_PX = {kit.SHADOW_PX}, MASK_PX = {MASK_PX};\nexport const FRAMES = {{\n')
        for n, f in frames.items():
            fh.write(f'  {json.dumps(n)}: {json.dumps(f)},\n')
        fh.write('};\n')
    for f in sorted(os.listdir(OUT)):
        print(f'  {f:14} {os.path.getsize(os.path.join(OUT, f)) / 1024:7.0f} KB')
    print('  atlas', atlas.size, ' objects', len(names))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--only', default='')
    p.add_argument('--draft', action='store_true')
    p.add_argument('--job', help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.job:
        render(json.loads(a.job))
        sys.exit()
    import kit
    px = kit.PX // 2 if a.draft else kit.PX
    gpx = GROUND_PX // 2 if a.draft else GROUND_PX
    tmp = os.path.join(ROOT, 'test-results', 'nook-art', 'draft' if a.draft else 'full')
    os.makedirs(tmp, exist_ok=True)
    todo = []
    for n in ['ground', *KIT]:
        q = gpx if n == 'ground' else px
        if a.only and n not in a.only.split(','):
            continue
        j = os.path.join(tmp, n + '.json')
        if not a.only and os.path.exists(j) and json.load(open(j)).get('print') == fingerprint(n, q):
            continue
        todo.append((n, q, tmp, os.cpu_count() if n == 'ground' else 1))
    big = ('ground', 'house', 'bakery', 'flowerstall', 'greengrocer', 'tree', 'hedge', 'boat', 'fountain')
    todo.sort(key=lambda j: not j[0].startswith(big))
    t = time.time()
    render_all(todo)
    print(f'{len(todo)} rendered in {time.time() - t:.0f} s')
    pack(px, tmp)
