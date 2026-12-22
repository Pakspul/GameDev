"""Nook & Cranny's art: renders every object of the kit (objects.py, more.py, places.py) and packs them for the game.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0 pillow numpy scikit-image   # once, about 400 MB
    npm run nook:art                          everything that changed since the last time
    npm run nook:art -- --only duck,cat       only these (the others come from the last render)
    npm run nook:art -- --draft               quarter of the pixels: quick, to judge shapes and the scene

Renders are kept in test-results/nook-art/ (not in git), each with a fingerprint of the code that made it, so a
second run only redoes what changed. Workers render next to each other, one per core. Written:

    games/nook/art/atlas.webp, atlas2.webp    every object, PX pixels per unit: what most scenes use, and the harbour,
                                              the mill and the ice
    games/nook/art/mask.webp, mask2.webp      the same layout at half the size: red = where snow settles, green = what
                                              is lit after dark. That makes a day, a night and a winter from one kit
    games/nook/art/shadows.webp               their shadows, small and soft
    games/nook/art/ground-*.webp              the ground of each scene
    games/nook/art/atlas.js                   where each one is, its anchor, and its shape as bits (for tapping and the tests)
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

WHITE, STEEL, GREEN = '#fbf6ea', '#a9b8cc', '#2f8f57'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'nook', 'art')
MASK_PX = 20            # the shape bits: pixels per unit
GROUND_PX = 110
MAP_PX = 70             # the map is never seen as close
# the ground of each scene: (function, its size in screen units)
GROUNDS = {'ground-canal': ('ground', (22, 26)), 'ground-winter': ('groundwinter', (22, 26)), 'ground-harbour': ('groundharbour', (22, 26)),
           'ground-mill': ('groundmill', (22, 26)), 'ground-map': ('groundmap', (22, 34))}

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

KIT.update({
    # What opens
    'crate-open': ('crate_open', {}), 'barrel-open': ('barrel_open', {}), 'suitcase-open': ('suitcase_open', {}), 'carton-shut': ('carton_shut', {}),
    'postbox-locked': ('postbox_locked', {}), 'postbox-open': ('postbox_open', {}), 'parasol-shut': ('parasol_shut', {}), 'van-open': ('van_open', {}),
    'door': ('door', {}), 'door-open': ('door_open', {}), 'door-blue': ('door', dict(c='#3f7fd6')), 'door-blue-open': ('door_open', dict(c='#3f7fd6')),
    'shutters': ('shutters', {}), 'shutters-open': ('shutters_open', {}), 'shutters-red': ('shutters', dict(c='#c2453c')), 'shutters-red-open': ('shutters_open', dict(c='#c2453c')),
    'chest': ('chest', {}), 'chest-open': ('chest', dict(open_=True)), 'basket': ('basket', {}), 'basket-open': ('basket', dict(open_=True)),
    # What people have lost
    'teddy': ('teddy', {}), 'bunny': ('bunny', {}), 'rollingpin': ('rollingpin', {}), 'palette': ('palette', {}), 'trowel': ('trowel', {}), 'fish': ('fish', {}),
    'compass': ('compass', {}), 'toyboat': ('toyboat', {}), 'lantern': ('lantern', {}), 'violin': ('violin', {}), 'telescope': ('telescope', {}), 'book': ('book', {}),
    'lamb': ('lamb', {}), 'cheese': ('cheese', {}), 'kite': ('kite', {}), 'skate': ('skate', {}), 'carrot': ('carrot', {}), 'mug': ('mug', {}), 'accordion': ('accordion', {}),
    # To find, outside the first scene
    'starfish': ('starfish', {}), 'starfish-pink': ('starfish', dict(c='#e07a9a')), 'starfish-sand': ('starfish', dict(c='#e8c07a', turn=(0, 30, 0))),
    'bottle': ('bottle', {}), 'bottle-blue': ('bottle', dict(c='#6f9fd0', turn=(0, 0, 150))),
    'crab': ('crab', {}), 'crab-blue': ('crab', dict(c='#5f86b8')), 'anchor': ('anchor', {}), 'anchor-red': ('anchor', dict(c='#c2453c', turn=(0, -40, 0))),
    'star': ('star', {}), 'star-pink': ('star', dict(c='#f7a8c0')), 'star-blue': ('star', dict(c='#a8d8f7', turn=(0, 24, 0))),
    'owl': ('owl', {}), 'owl-white': ('owl', dict(c='#d9dcea', w='#ffffff')), 'candle': ('candle', {}), 'candle-red': ('candle', dict(c='#d9483c', h=STEEL)),
    'egg': ('egg', {}), 'egg-pink': ('egg', dict(c='#f287a6')), 'egg-yellow': ('egg', dict(c='#f9d24a', d='#e2473f', turn=(0, 70, 0))),
    'hen': ('hen', {}), 'hen-white': ('hen', dict(c='#f7f0e6')), 'hen-black': ('hen', dict(c='#4a4560')),
    'mushroom': ('mushroom', {}), 'mushroom-brown': ('mushroom', dict(c='#b8794a')), 'bell': ('bell', {}), 'bell-silver': ('bell', dict(c='#c3d0e0', r=GREEN)),
    'mitten': ('mitten', {}), 'mitten-red': ('mitten', dict(c='#d9483c', turn=(0, 40, 0))), 'ginger': ('ginger', {}), 'ginger-up': ('ginger', dict(turn=(0, 180, 0), lift=1.2)),
    'bauble': ('bauble', {}), 'bauble-blue': ('bauble', dict(c='#4a8fd9')), 'bauble-gold': ('bauble', dict(c='#e8b03a')), 'robin': ('robin', {}), 'robin-back': ('robin', dict(turn=(0, 0, 170))),
    # In every scene, and not in the tray
    'nook': ('nook', {}), 'cranny': ('cranny', {}),
    # More people
    'captain': ('person', dict(hair='#e8e4ee', top='#2b3f6b', hat='captain')), 'sailor': ('person', dict(skin='#c98d62', hair='#3a2622', top='#fbf6ea', legs='#2b3f6b', look='scarf')),
    'fisher': ('person', dict(skin='#8a5a3c', hair='#2f2233', top='#f9c738', legs='#3f7f5f', hat='souwester', hc='#f9c738')), 'fishwife': ('person', dict(hair='#e8b84a', top='#4a9fc9', style='long', apron=True)),
    'swimmer': ('person', dict(hair='#7a4326', top='#e2473f', legs='#f3bf98', style='buns', look='stripes')),
    'violinist': ('person', dict(skin='#a86f4c', hair='#2f2233', top='#7a4fa8', legs='#3a3350', look='scarf')), 'stargazer': ('person', dict(skin='#f3bf98', hair='#d9702a', top='#2f6f8f', hat='wool', hc='#8c67c9')),
    'nightgirl': ('person', dict(skin='#8a5a3c', hair='#3a2622', top='#c9d8f7', style='long')), 'keeper': ('person', dict(hair='#cfc9d8', top='#2f8f57', hat='cap', hc='#2b3f6b')),
    'miller': ('person', dict(hair='#d9b04a', top='#fbf6ea', apron=True, hat='cap', hc='#b9b2c6')), 'farmer': ('person', dict(hair='#7a4326', top='#c2453c', legs='#3f7fd6', hat='straw')),
    'kiteboy': ('person', dict(skin='#c98d62', hair='#2f2233', top='#4fa83a', look='stripes')), 'picnicker': ('person', dict(skin='#8a5a3c', hair='#2f2233', top='#f287a6', style='long')),
    'skater': ('person', dict(hair='#d9b04a', top='#e2473f', hat='wool', look='scarf', hc='#3f7fd6')), 'skater-girl': ('person', dict(skin='#a86f4c', hair='#2f2233', top='#8c67c9', style='buns', look='dots')),
    'cook': ('person', dict(hair='#5a3522', top='#fbf6ea', apron=True, hat='wool', hc='#d9483c')),
    # After dark
    'lightstring': ('lightstring', {}), 'wafflecart': ('wafflecart', {}), 'firepit': ('firepit', {}),
})
# The second atlas: one place each.
KIT2 = {
    'lighthouse': ('lighthouse', {}), 'trawler': ('trawler', {}), 'sailboat': ('sailboat', {}), 'sailboat-blue': ('sailboat', dict(c='#3f7fd6', s='#fbe3b4', q='#f9c738')),
    'warehouse': ('warehouse', {}), 'warehouse-blue': ('warehouse', dict(wall='#6f93ad', c='#c2453c', name='IJS')), 'fishstall': ('fishstall', {}),
    'fishcrate': ('fishcrate', {}), 'fishcrate-red': ('fishcrate', dict(c='#d9583f')), 'lobsterpot': ('lobsterpot', {}), 'ropecoil': ('ropecoil', {}), 'ropecoil-blue': ('ropecoil', dict(c='#5f93b8')),
    'buoybig': ('buoybig', {}), 'buoybig-green': ('buoybig', dict(c='#2f8f57', d='#f9c738')), 'anchorbig': ('anchorbig', {}), 'seal': ('seal', {}),
    'beachchair': ('beachchair', {}), 'beachchair-blue': ('beachchair', dict(c='#3f7fd6')), 'sandcastle': ('sandcastle', {}), 'beachball': ('beachball', {}),
    'beachhut': ('beachhut', {}), 'beachhut-yellow': ('beachhut', dict(c='#f0b83a', r='#3f7f9f')), 'icecart': ('icecart', {}), 'netpile': ('netpile', {}), 'crane': ('crane', {}),
    'millbody': ('millbody', {}), 'sails': ('sails', {}), 'barn': ('barn', {}), 'cow': ('cow', {}), 'cow-brown': ('cow', dict(c='#c98a5a', d='#fbf4ea')), 'sheep': ('sheep', {}), 'goose': ('goose', {}),
    'haybale': ('haybale', {}), 'tulipbed-red': ('tulipbed', {}), 'tulipbed-yellow': ('tulipbed', dict(c='#f9c738', seed=2)), 'tulipbed-pink': ('tulipbed', dict(c='#f287a6', seed=3)),
    'tulipbed-purple': ('tulipbed', dict(c='#8c67c9', seed=4)), 'tulipbed-white': ('tulipbed', dict(c='#fbf6ea', seed=5)), 'fence': ('fence', {}), 'sunflowers': ('sunflowers', {}), 'appletree': ('appletree', {}),
    'beehive': ('beehive', {}), 'scarecrow': ('scarecrow', {}), 'tractor': ('tractor', {}), 'cheesecart': ('cheesecart', {}), 'cheeses': ('cheeses', {}), 'picnic': ('picnic', {}), 'well': ('well', {}),
    'snowman': ('snowman', {}), 'snowman-nose': ('snowman', dict(nose=True)), 'sled': ('sled', {}), 'xmastree': ('xmastree', {}), 'koekstall': ('koekstall', {}), 'goalsign': ('goalsign', {}),
}
ALL = {**KIT, **KIT2}

LOST = {'teddy', 'bunny', 'rollingpin', 'palette', 'trowel', 'fish', 'compass', 'toyboat', 'lantern', 'violin', 'telescope', 'book', 'lamb', 'cheese', 'kite', 'skate', 'carrot', 'mug', 'accordion'}
FIND = {'duck', 'clog', 'letter', 'key', 'teapot', 'cat', 'starfish', 'bottle', 'crab', 'anchor', 'star', 'owl', 'candle', 'egg', 'hen', 'mushroom', 'bell', 'mitten', 'ginger', 'bauble', 'robin', 'nook', 'cranny'} | LOST
FIND_SCALE = 0.7        # what there is to find is made a bit smaller than it was modelled
SCALE = {'egg': 1.14, 'candle': 0.78, 'mug': 0.88, 'robin': 0.85, 'bauble': 1.05, 'bell': 0.92, 'mitten': 0.92, 'lantern': 0.92, 'compass': 0.85, 'mushroom': 0.88, 'owl': 0.85, 'ginger': 1.12, 'crab': 0.75, 'nook': 0.6, 'cranny': 0.76, 'fish': 0.8, 'telescope': 0.85}
NO_SNOW = FIND | {'person', 'swan', 'gull', 'snowman', 'skater', 'cow', 'sheep', 'goose', 'seal', 'door', 'door_open', 'shutters', 'shutters_open', 'firepit', 'sails', 'lightstring'}
NO_SHADOW = {'sails', 'door', 'door_open', 'shutters', 'shutters_open'}


def maker(f):
    """The function that makes a thing, from objects.py, more.py or places.py."""
    import more
    import objects
    import places
    for m in (objects, more, places):
        if getattr(getattr(m, f, None), '__module__', '') == m.__name__:
            return getattr(m, f)


def fingerprint(name, px):
    """The code this sprite depends on: the kit, its function, and the functions that one calls."""
    seen, todo = {}, [ALL[name][0] if name in ALL else GROUNDS[name][0]]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen[f] = inspect.getsource(maker(f))
        todo += [g for g in re.findall(r'\b([a-z]\w*)\(', seen[f]) if maker(g)]
    base, f = name.split('-')[0], ALL.get(name, GROUNDS.get(name))
    with open(os.path.join(HERE, 'kit.py')) as fh:
        return hashlib.sha1((fh.read() + json.dumps(seen, sort_keys=True) + json.dumps(f) + str(px) + str(base in FIND and SCALE.get(base, FIND_SCALE))).encode()).hexdigest()


def render(job):
    name, px, tmp, threads = job
    import kit
    kit.THREADS = threads
    kit.reset()
    if name in GROUNDS:
        from PIL import Image
        f, size = GROUNDS[name]
        maker(f)()
        # in bands with a bit of overlap: a whole ground at once takes 10 GB
        w, h, n, lap = *size, 4, 0.5
        out = Image.new('RGB', (w * px, h * px))
        for i in range(n):
            y0, y1 = h * i / n, h * (i + 1) / n
            a = kit.render_flat((0, y0 - lap, w, y1 + lap), px, 14 if px > GROUND_PX // 2 else 6, outer=0.01)
            band = Image.fromarray((a[..., :3] * 255 + 0.5).astype('uint8'))
            top = round(lap * px)
            out.paste(band.crop((0, top, band.width, band.height - (0 if i == n - 1 else top // 2))), (0, round(y0 * px)))
        out.save(os.path.join(tmp, name + '.png'))
        meta = {}
    else:
        from PIL import Image
        f, args = ALL[name]
        args, base = dict(args), name.split('-')[0]
        with kit.group((0, 0, args.pop('lift', 0) * FIND_SCALE), args.pop('turn', (0, 0, 0)), SCALE.get(base, FIND_SCALE) if base in FIND else 1):
            maker(f)(**args)
        im, ax, ay, mask = kit.render_sprite(px, kit.SAMPLES if px == kit.PX else 8, 0.5 if f == 'tuft' else 1)
        if f in NO_SNOW or base in NO_SNOW:
            mask = Image.merge('RGB', (Image.new('L', mask.size), *mask.split()[1:]))
        im.save(os.path.join(tmp, name + '.png'))
        mask.save(os.path.join(tmp, name + '-mask.png'))
        meta = dict(ax=ax, ay=ay)
        if f not in NO_SHADOW:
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
    for job in todo:                        # a ground takes all cores, and a lot of memory: one at a time
        if job[0] in GROUNDS:
            run(job)
    with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
        list(ex.map(run, [job for job in todo if job[0] not in GROUNDS]))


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


def drawn(px):
    """What isn't modelled: a speech bubble (its tail at the origin), a heart, a padlock. {name: (picture, ax, ay)}"""
    from PIL import Image, ImageDraw
    k = 4 * px / 160
    ink, out = (0x2f, 0x25, 0x40, 255), {}
    def canvas(w, h):
        im = Image.new('RGBA', (int(w * k), int(h * k)))
        return im, ImageDraw.Draw(im), lambda *q: [v * k for v in q]
    def done(name, im, ax, ay):
        out[name] = (im.resize((im.width // 4, im.height // 4), Image.LANCZOS), ax * px / 160, ay * px / 160)
    im, d, q = canvas(180, 196)
    for grow, c in ((7, ink), (0, (255, 253, 246, 255))):
        d.ellipse(q(12 - grow, 10 - grow, 168 + grow, 150 + grow), fill=c)
        d.polygon(q(62 - grow, 132, 112 + grow, 136, 78 - grow * 0.3, 184 + grow * 1.5), fill=c)
    done('bubble', im, 78, 192)
    im, d, q = canvas(96, 90)
    for g, c in ((6, ink), (0, (0xe8, 0x4a, 0x5f, 255))):
        d.ellipse(q(12 - g, 10 - g, 50 + g, 48 + g), fill=c)
        d.ellipse(q(46 - g, 10 - g, 84 + g, 48 + g), fill=c)
        d.polygon(q(14 - g * 0.9, 38 + g * 0.3, 82 + g * 0.9, 38 + g * 0.3, 48, 80 + g * 1.4), fill=c)
    d.ellipse(q(20, 17, 33, 28), fill=(255, 210, 214, 255))
    done('heart', im, 48, 84)
    im, d, q = canvas(76, 96)
    d.arc(q(14, 6, 62, 62), 180, 360, fill=ink, width=int(18 * k))
    d.rectangle(q(14, 32, 32, 50), fill=ink)
    d.rectangle(q(44, 32, 62, 50), fill=ink)
    d.arc(q(19, 11, 57, 57), 180, 360, fill=(0xc3, 0xd0, 0xe0, 255), width=int(8 * k))
    d.rounded_rectangle(q(4, 40, 72, 92), 12 * k, fill=ink)
    d.rounded_rectangle(q(10, 46, 66, 86), 8 * k, fill=(0xf0, 0xb6, 0x2e, 255))
    d.ellipse(q(31, 54, 45, 68), fill=ink)
    d.rectangle(q(35, 62, 41, 78), fill=ink)
    done('padlock', im, 38, 92)
    return out


def pack(px, tmp):
    from PIL import Image
    import numpy as np
    import kit
    os.makedirs(OUT, exist_ok=True)
    frames, shadows = {}, {}
    for t, kit_ in enumerate((KIT, KIT2)):
        names = [n for n in kit_ if os.path.exists(os.path.join(tmp, n + '.json'))]
        pics = {n: Image.open(os.path.join(tmp, n + '.png')).convert('RGBA') for n in names}
        meta = {n: json.load(open(os.path.join(tmp, n + '.json'))) for n in names}
        if not t:
            for n, (im, ax, ay) in drawn(px).items():
                pics[n], meta[n] = im, dict(ax=ax, ay=ay)
        width = 4096 if px == kit.PX else 2048
        at, h = shelf(pics, width)
        assert h <= 4096, f'atlas {t} is {h} high: some phones stop at 4096'
        h += h % 2
        atlas, masks = Image.new('RGBA', (width, h)), Image.new('RGB', (width // 2, h // 2))
        for n, im in pics.items():
            atlas.paste(im, at[n])
            k = MASK_PX / px
            mw, mh = max(1, round(im.width * k)), max(1, round(im.height * k))
            bits = np.asarray(im.getchannel('A').resize((mw, mh), Image.BOX)) > 110
            frames[n] = dict(t=t, x=at[n][0], y=at[n][1], w=im.width, h=im.height, ax=round(meta[n]['ax'], 1), ay=round(meta[n]['ay'], 1),
                             mw=mw, mh=mh, m=base64.b64encode(np.packbits(bits).tobytes()).decode())
            f = os.path.join(tmp, n + '-mask.png')
            if n in kit_:
                q = Image.new('RGB', (im.width + im.width % 2 + 2, im.height + im.height % 2 + 2))
                q.paste(Image.open(f), (at[n][0] % 2, at[n][1] % 2))
                masks.paste(q.resize((q.width // 2, q.height // 2), Image.BOX), (at[n][0] // 2, at[n][1] // 2))
            if 'sx' in meta[n]:
                shadows[n] = (Image.open(os.path.join(tmp, n + '-shadow.png')), meta[n])
        tail = '2' if t else ''
        atlas.save(os.path.join(OUT, f'atlas{tail}.webp'), quality=84, alpha_quality=90, method=6)
        masks.save(os.path.join(OUT, f'mask{tail}.webp'), quality=70, method=6)
        print('  atlas', atlas.size, ' objects', len(pics))
    at, h = shelf({n: q[0] for n, q in shadows.items()}, 1024)
    sheet = Image.new('L', (1024, h))
    for n, (im, m) in shadows.items():
        sheet.paste(im, at[n])
        frames[n]['s'] = [*at[n], im.width, im.height, round(m['sx'], 1), round(m['sy'], 1)]
    ink = Image.new('RGBA', sheet.size, (0x3a, 0x2a, 0x6a, 0))
    ink.putalpha(sheet)
    ink.save(os.path.join(OUT, 'shadows.webp'), quality=70, alpha_quality=70, method=6)
    for n in GROUNDS:
        if os.path.exists(os.path.join(tmp, n + '.png')):
            Image.open(os.path.join(tmp, n + '.png')).save(os.path.join(OUT, n + '.webp'), quality=78, method=6)
    with open(os.path.join(OUT, 'atlas.js'), 'w') as fh:
        fh.write('// Made by blender/nook/art.py (npm run nook:art). Pixels per unit, then per object: in which atlas it is (t) and where,\n'
                 '// its anchor, its shape as bits (mw x mh, MASK_PX per unit) and s = its shadow [x, y, w, h, anchor x, anchor y].\n'
                 f'export const PX = {px}, SHADOW_PX = {kit.SHADOW_PX}, MASK_PX = {MASK_PX};\nexport const FRAMES = {{\n')
        for n, f in frames.items():
            fh.write(f'  {json.dumps(n)}: {json.dumps(f)},\n')
        fh.write('};\n')
    for f in sorted(os.listdir(OUT)):
        print(f'  {f:20} {os.path.getsize(os.path.join(OUT, f)) / 1024:7.0f} KB')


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
    for n in [*GROUNDS, *ALL]:
        q = (MAP_PX if n == 'ground-map' and not a.draft else gpx) if n in GROUNDS else px
        if a.only and n not in a.only.split(','):
            continue
        j = os.path.join(tmp, n + '.json')
        if not a.only and os.path.exists(j) and json.load(open(j)).get('print') == fingerprint(n, q):
            continue
        todo.append((n, q, tmp, os.cpu_count() if n in GROUNDS else 1))
    big = ('ground', 'house', 'bakery', 'flowerstall', 'greengrocer', 'tree', 'hedge', 'boat', 'fountain', 'barn', 'mill', 'warehouse', 'trawler', 'lighthouse', 'koekstall', 'appletree', 'xmastree')
    todo.sort(key=lambda j: not j[0].startswith(big))
    t = time.time()
    render_all(todo)
    print(f'{len(todo)} rendered in {time.time() - t:.0f} s')
    pack(px, tmp)
