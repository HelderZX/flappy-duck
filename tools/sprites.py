"""Junta os desenhos do projeto GameMaker num só ficheiro para a versão web e Android.

    python3 tools/sprites.py

Escreve web/sprites.png, web/sprites.js, web/icon-*.png e os ícones da app Android.
"""
import glob
import json
import os
import random
import re

from PIL import Image

from end_screen import end_screen
from new_art import all_art

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'web')
RES = os.path.join(ROOT, 'android/app/src/main/res')

NAMES = ['wallpaper01', 'wallpaper02', 'wallpaper03', 'transition', 'trunk_up', 'trunk_down',
         'duck01', 'duck02', 'duck03', 'duck04', 'duck05', 'duck06', 'coin', 'new_record',
         'board_points', 'board_coins', 'board_record', 'board_store_coins', 'numbers', 'numbers2',
         'button_buy', 'button_buy_text', 'button_exit', 'button_next', 'button_previous',
         'button_store', 'dots', 'logo']

LIGHT = (199, 207, 221, 255)
SHADE = (146, 161, 185, 255)
INK = (27, 27, 27, 255)


def frames(name):
    """As imagens de um sprite, pela ordem da animação no GameMaker."""
    folder = f'{ROOT}/sprites/spr_{name}'
    text = re.sub(r',(\s*[}\]])', r'\1', open(f'{folder}/spr_{name}.yy').read())
    keys = json.loads(text)['sequence']['tracks'][0]['keyframes']['Keyframes']
    ids = [k['Channels']['0']['Id']['name'] for k in sorted(keys, key=lambda k: k['Key'])]
    return [Image.open(f'{folder}/{i}.png').convert('RGBA') for i in ids]


def drawn(rows):
    img = Image.new('RGBA', (max(map(len, rows)), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                img.putpixel((x, y), {'a': LIGHT, 'b': SHADE, 'i': INK}[c])
    return img


def glyphs():
    """Letras recortadas do "Clique para comecar" original. O T, o t, o n e a cedilha são novos."""
    src = Image.open(glob.glob(f'{ROOT}/sprites/spr_clickToStart/*.png')[0]).convert('RGBA')

    def cut(x, w, line):
        top = 50 + (14 if line else 0)
        return src.crop((50 + x, top, 50 + x + w, top + 13))

    g = {'p': cut(46, 6, 0), 'a': cut(54, 7, 0), 'r': cut(62, 5, 0), 'i': cut(13, 2, 0),
         'u': cut(25, 6, 0), 'c': cut(9, 7, 1), 'o': cut(18, 6, 1), 'm': cut(26, 10, 1),
         'e': cut(38, 6, 1)}
    # A segunda linha do original está dois pixels mais acima do que a primeira
    base = {k: v.getbbox()[3] for k, v in g.items()}
    for k in 'come':
        fixed = Image.new('RGBA', (g[k].width, 13))
        fixed.paste(g[k], (0, 10 - base[k]))
        g[k] = fixed
    g['ç'] = g['c'].copy()
    for x, y, c in [(3, 10, LIGHT), (4, 10, LIGHT), (4, 11, LIGHT), (3, 12, SHADE), (4, 12, SHADE)]:
        g['ç'].putpixel((x, y), c)
    g['T'] = drawn(['aaaaaaaa', 'bbbaabbb'] + ['...aa...'] * 7 + ['...bb...'])
    g['t'] = drawn(['.....', '.aa..', '.aa..', 'aaaaa', '.aa..', '.aa..', '.aa..', '.aa..', '.ba.a', '..bb.'])
    g['n'] = drawn(['......'] * 3 + ['aaaaa.', 'aa..aa', 'aa..aa', 'aa..aa', 'aa..aa', 'aa..aa', 'bb..bb'])
    return g


def text(*lines):
    g = glyphs()
    rows = []
    for line in lines:
        w = sum(4 if c == ' ' else g[c].width + 2 for c in line) - 2
        row = Image.new('RGBA', (w, 13))
        x = 0
        for c in line:
            if c == ' ':
                x += 4
                continue
            row.paste(g[c], (x, 0))
            x += g[c].width + 2
        rows.append(row)
    img = Image.new('RGBA', (max(r.width for r in rows), 16 * len(rows)))
    for i, r in enumerate(rows):
        img.paste(r, ((img.width - r.width) // 2, 16 * i))
    return img


def blank_button():
    """O botão da roda dentada, que o jogo não usava, sem a roda."""
    base = frames('button_config')[0]
    for y in range(6, 20):
        for x in range(8, 20):
            base.putpixel((x, y), SHADE)
    return base


def sound_buttons():
    base = blank_button()
    speaker = ['....i.......', '...ii.......', '..iii..i....', 'iiiii...i...', 'iiiii...i...',
               'iiiii...i...', 'iiiii...i...', '..iii..i....', '...ii.......', '....i.......']
    waves = [(9, 1), (10, 2), (11, 3), (11, 4), (11, 5), (11, 6), (10, 7), (9, 8)]
    on, off = base.copy(), base.copy()
    icon = drawn(speaker)
    on.paste(icon, (8, 8), icon)
    for x, y in waves:
        on.putpixel((8 + x, 8 + y), INK)
    mute = drawn([r[:5] for r in speaker])
    off.paste(mute, (8, 8), mute)
    for d in range(5):
        off.putpixel((15 + d, 10 + d), INK)
        off.putpixel((19 - d, 10 + d), INK)
    return [on, off]


def mix(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b))


# Cores do céu em cima e no horizonte, das nuvens, e quanto cada cor do chão conserva
HOURS = {
    'sky_dusk': ((74, 48, 110), (240, 134, 88), (255, 190, 130), (.95, .62, .72), (26, 6, 22)),
    'sky_night': ((8, 14, 38), (28, 58, 104), (62, 92, 140), (.42, .52, .78), (2, 6, 18)),
    'sky_dawn': ((92, 116, 178), (250, 188, 172), (255, 226, 214), (.95, .84, .92), (22, 12, 24)),
}


def hour(day, name):
    """O fundo do jogo a outra hora do dia, com os mesmos contornos e o céu em faixas direitas, que se repetem sem emenda."""
    high, low, cloud, keep, add = HOURS[name]
    img = day.copy()
    px = img.load()
    sky = set()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if b < 160:
                px[x, y] = tuple(min(255, round(c * k + p)) for c, k, p in zip((r, g, b), keep, add)) + (a,)
            elif r < 20:
                sky.add((x, y))
                px[x, y] = mix(high, low, min(1, y // 12 / 18)) + (a,)
            else:
                px[x, y] = mix(mix(high, low, .8), cloud, min(1, r / 62)) + (a,)
    if name == 'sky_night':
        rnd = random.Random(7)
        for _ in range(90):
            x, y = rnd.randrange(img.width), rnd.randrange(170)
            if (x, y) in sky:
                px[x, y] = rnd.choice([(199, 207, 221, 255), (101, 115, 146, 255), (101, 115, 146, 255), (255, 255, 255, 255)])
        cx, cy = 150, 62
        for y in range(-13, 14):
            for x in range(-13, 14):
                if x * x + y * y <= 160:
                    lit = (x + 4) ** 2 + (y + 4) ** 2 <= 150
                    px[cx + x, cy + y] = (240, 236, 214, 255) if lit else (199, 207, 221, 255)
        for x, y, r in ((-4, -3, 3), (4, 3, 2), (-3, 6, 1), (5, -5, 1)):
            for j in range(-r, r + 1):
                for i in range(-r, r + 1):
                    if i * i + j * j <= r * r + 1:
                        px[cx + x + i, cy + y + j] = (199, 207, 221, 255)
    return img


def main():
    sprites = {n: frames(n) for n in NAMES}
    # Três pixels claros perdidos no céu
    sky = sprites['wallpaper01'][0]
    for y in (64, 65, 66):
        sky.putpixel((2, y), sky.getpixel((3, y)))
    for name in HOURS:
        sprites[name] = [hour(sky, name)]
    sprites['button_sound'] = sound_buttons()
    sprites.update(all_art())
    sprites.update(end_screen(frames, blank_button()))
    sprites['text_start'] = [text('Toca para', 'começar')]
    sprites['text_resume'] = [text('Toca para', 'continuar')]

    size = 1600
    sheet = Image.new('RGBA', (size, 2048))
    atlas, x, y, row = {}, 0, 0, 0
    for name, imgs in sorted(sprites.items(), key=lambda s: -s[1][0].height):
        spots = []
        for img in imgs:
            if x + img.width > size:
                x, y, row = 0, y + row + 2, 0
            sheet.paste(img, (x, y))
            spots.append([x, y])
            x += img.width + 2
            row = max(row, img.height)
        atlas[name] = {'w': imgs[0].width, 'h': imgs[0].height, 'f': spots}
    for name in ('wallpaper01', 'wallpaper02', *HOURS):
        img = sprites[name][0]
        atlas[name]['top'] = '#%02x%02x%02x' % img.getpixel((0, 0))[:3]
        atlas[name]['bottom'] = '#%02x%02x%02x' % img.getpixel((0, img.height - 1))[:3]
    sheet.crop((0, 0, size, y + row)).save(f'{WEB}/sprites.png', optimize=True)
    with open(f'{WEB}/sprites.js', 'w') as out:
        out.write('// Gerado por tools/sprites.py\nconst ATLAS = ' + json.dumps(atlas, separators=(',', ':')) + '\n')

    # Ícones: o pato amarelo sobre o céu e a floresta do jogo
    duck = sprites['duck03'][0]
    duck = duck.crop(duck.getbbox())
    scene = sprites['wallpaper01'][0].crop((40, 130, 238, 328)).convert('RGBA')

    def icon(px, share):
        img = scene.resize((px, px), Image.LANCZOS)
        k = max(1, round(px * share / duck.width))
        big = duck.resize((duck.width * k, duck.height * k), Image.NEAREST)
        img.paste(big, ((px - big.width) // 2, (px - big.height) // 2), big)
        return img

    for px in (192, 512):
        icon(px, .62).save(f'{WEB}/icon-{px}.png', optimize=True)
    for folder, k in (('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)):
        os.makedirs(f'{RES}/mipmap-{folder}', exist_ok=True)
        icon(int(48 * k), .62).save(f'{RES}/mipmap-{folder}/ic_launcher.png', optimize=True)
        px = int(108 * k)
        scene.resize((px, px), Image.LANCZOS).save(f'{RES}/mipmap-{folder}/ic_launcher_background.png', optimize=True)
        front = Image.new('RGBA', (px, px))
        s = max(1, round(px * .42 / duck.width))
        big = duck.resize((duck.width * s, duck.height * s), Image.NEAREST)
        front.paste(big, ((px - big.width) // 2, (px - big.height) // 2), big)
        front.save(f'{RES}/mipmap-{folder}/ic_launcher_foreground.png', optimize=True)


main()
