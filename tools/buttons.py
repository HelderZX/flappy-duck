"""Botões grandes, para dedos: a mesma moldura dos originais, esticada sem ampliar os pixels.

Cada botão tem dois desenhos: solto, com uma aba de madeira por baixo, e carregado, afundado nela.
"""
from PIL import Image

from end_screen import FAT
from new_art import INK, PAL

SHADE = PAL['m'] + (255,)
SUNK = (120, 134, 163, 255)
LIP = 3

FAT = {
    **FAT,
    'J': ['..xxxxxx', '..xxxxxx', '..xxxxxx'] + ['.....xxx'] * 6 + ['xxx..xxx', 'xxx..xxx', 'xxxxxxxx', 'xxxxxxxx', '.xxxxxx.'],
    'C': ['..xxxxx.', '.xxxxxxx', 'xxxxxxxx', 'xxxx..xx', 'xxx.....', 'xxx.....', 'xxx.....', 'xxx.....', 'xxx.....', 'xxx.....',
          'xxxx..xx', 'xxxxxxxx', '.xxxxxxx', '..xxxxx.'],
    'S': ['.xxxxxx.', 'xxxxxxxx', 'xxx..xxx', 'xxx...xx', 'xxxx....', 'xxxxxx..', '.xxxxxx.', '..xxxxxx', '....xxxx', '.....xxx',
          'xx...xxx', 'xxx..xxx', 'xxxxxxxx', '.xxxxxx.'],
    'o': [''] * 4 + ['.xxxxxx.', 'xxxxxxxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxxxxxxx', '.xxxxxx.'],
    'g': [''] * 4 + ['.xxxxxxx', 'xxxxxxxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxxxxxxx', '.xxxxxxx', '.....xxx',
                     '.....xxx', 'xxxxxxxx', 'xxxxxxx.'],
    'r': [''] * 4 + ['xxx.xxx', 'xxxxxxx', 'xxxxxxx', 'xxxx...'] + ['xxx....'] * 6,
    'm': [''] * 4 + ['xxxxxxxxxxx.', 'xxxxxxxxxxxx', 'xxx.xxxx.xxx'] + ['xxx..xx..xxx'] * 7,
    'p': [''] * 4 + ['xxxxxxx.', 'xxxxxxxx'] + ['xxx..xxx'] * 6 + ['xxxxxxxx', 'xxxxxxx.', 'xxx.....', 'xxx.....', 'xxx.....'],
    'e': [''] * 4 + ['.xxxxxx.', 'xxxxxxxx', 'xxx..xxx', 'xxx..xxx', 'xxxxxxxx', 'xxxxxxxx', 'xxx.....', 'xxx..xxx', 'xxxxxxxx', '.xxxxxx.'],
    'n': [''] * 4 + ['xxxxxxx.', 'xxxxxxxx'] + ['xxx..xxx'] * 8,
    'd': ['.....xxx'] * 4 + ['.xxxxxxx', 'xxxxxxxx'] + ['xxx..xxx'] * 6 + ['xxxxxxxx', '.xxxxxxx'],
    'E': ['xxxxxxxx'] * 3 + ['xxx.....'] * 3 + ['xxxxxxx.'] * 2 + ['xxx.....'] * 3 + ['xxxxxxxx'] * 3,
    'D': ['xxxxxxx.', 'xxxxxxxx', 'xxxxxxxx'] + ['xxx..xxx'] * 8 + ['xxxxxxxx', 'xxxxxxxx', 'xxxxxxx.'],
    'M': ['xxx....xxx', 'xxxx..xxxx', 'xxxxxxxxxx', 'xxxxxxxxxx', 'xxx.xx.xxx', 'xxx.xx.xxx'] + ['xxx....xxx'] * 8,
    'Í': ['...xxx', '..xxx.', '......'] + ['.xxx..'] * 11,
    'v': [''] * 4 + ['xxx..xxx'] * 6 + ['xxxxxxxx', '.xxxxxx.', '..xxxx..', '...xx...'],
    'x': [''] * 6 + ['xxx.xxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '.xxxxx.', 'xxxxxxx', 'xxx.xxx'],
    ' ': ['...'],
    'l': ['xxx'] * 14,
    'i': ['xxx', 'xxx', '', ''] + ['xxx'] * 10,
}

ICONS = {
    'pause': ['xxxxx....xxxxx'] * 16,
    'resume': ['xx..............', 'xxxx............', 'xxxxxx..........', 'xxxxxxxx........', 'xxxxxxxxxx......', 'xxxxxxxxxxxx....',
               'xxxxxxxxxxxxxx..', 'xxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxx..', 'xxxxxxxxxxxx....', 'xxxxxxxxxx......',
               'xxxxxxxx........', 'xxxxxx..........', 'xxxx............', 'xx..............'],
    'next': ['.........xx........', '.........xxx.......', '.........xxxx......', '.........xxxxx.....', 'xxxxxxxxxxxxxxx....',
             'xxxxxxxxxxxxxxxx...', 'xxxxxxxxxxxxxxxxx..', 'xxxxxxxxxxxxxxxxx..', 'xxxxxxxxxxxxxxxx...', 'xxxxxxxxxxxxxxx....',
             '.........xxxxx.....', '.........xxxx......', '.........xxx.......', '.........xx........'],
    'store': ['.....xxx.....', '.....xxx.....', '..xxxxxxxxx..', '.xxxxxxxxxxx.', 'xxxxxxxxxxxxx', 'xxxx.xxx.xxxx', 'xxxx.xxx..xx.',
              'xxxxxxxx.....', '.xxxxxxxxxx..', '..xxxxxxxxxx.', '.....xxxxxxxx', '.xx..xxx.xxxx', 'xxxx.xxx.xxxx', 'xxxxxxxxxxxxx',
              '.xxxxxxxxxxx.', '..xxxxxxxxx..', '.....xxx.....', '.....xxx.....'],
    'home': ['.........xx.........', '........xxxx........', '.......xxxxxx.......', '......xxxxxxxx......', '.....xxxxxxxxxx.....',
             '....xxxxxxxxxxxx....', '...xxxxxxxxxxxxxx...', '..xxxxxxxxxxxxxxxx..', '.xxxxxxxxxxxxxxxxxx.', 'xxxxxxxxxxxxxxxxxxxx',
             '...xxxxxxxxxxxxxx...', '...xxxxx....xxxxx...', '...xxxxx....xxxxx...', '...xxxxx....xxxxx...', '...xxxxx....xxxxx...',
             '...xxxxx....xxxxx...'],
    'sound': ['.......xx...........', '......xxx.......xx..', '.....xxxx....xx..xx.', '....xxxxx.....xx.xx.', 'xxxxxxxxx.xx...x..xx',
              'xxxxxxxxx..xx..xx.xx', 'xxxxxxxxx...x..xx.xx', 'xxxxxxxxx...x..xx.xx', 'xxxxxxxxx..xx..xx.xx', 'xxxxxxxxx.xx...x..xx',
              '....xxxxx.....xx.xx.', '.....xxxx....xx..xx.', '......xxx.......xx..', '.......xx...........'],
    'mute': ['.......xx...........', '......xxx...........', '.....xxxx...........', '....xxxxx..xx....xx.', 'xxxxxxxxx..xxx..xxx.',
             'xxxxxxxxx...xxxxxx..', 'xxxxxxxxx....xxxx...', 'xxxxxxxxx....xxxx...', 'xxxxxxxxx...xxxxxx..', 'xxxxxxxxx..xxx..xxx.',
             '....xxxxx..xx....xx.', '.....xxxx...........', '......xxx...........', '.......xx...........'],
    'exit': ['xxx........xxx', 'xxxx......xxxx', 'xxxxx....xxxxx', '.xxxxx..xxxxx.', '..xxxxxxxxxx..', '...xxxxxxxx...', '....xxxxxx....',
             '....xxxxxx....', '...xxxxxxxx...', '..xxxxxxxxxx..', '.xxxxx..xxxxx.', 'xxxxx....xxxxx', 'xxxx......xxxx', 'xxx........xxx'],
}
ICONS['next'] = [r[:17] for r in ICONS['next']]
ICONS['previous'] = [r[::-1] for r in ICONS['next']]


def word(text):
    """Junta as letras gordas numa só silhueta."""
    rows = [''] * 17
    for ch in text:
        glyph = FAT[ch]
        w = max(map(len, glyph))
        for y in range(17):
            rows[y] += (glyph[y] if y < len(glyph) else '').ljust(w, '.') + '..'
    return [r[:-2] for r in rows]


def engrave(img, rows, x0, y0):
    """Gravado como nas letras dos botões: escuro, com luz por cima e sombra por baixo."""
    solid = {(x0 + x, y0 + y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == 'x'}
    for x, y in solid:
        if (x, y - 1) not in solid:
            img.putpixel((x, y - 1), PAL['l'] + (255,))
    for x, y in solid:
        if (x, y + 1) not in solid:
            img.putpixel((x, y + 1), PAL['n'] + (255,))
    for x, y in solid:
        img.putpixel((x, y), PAL['1' if (x, y - 1) not in solid else '2'] + (255,))


def stretch(src, w, h, c):
    """Cantos intactos; no meio repete-se uma só linha e uma só coluna."""
    out = Image.new('RGBA', (w, h))
    xs = [x if x < c else src.width - (w - x) if x >= w - c else src.width // 2 for x in range(w)]
    ys = [y if y < c else src.height - (h - y) if y >= h - c else src.height // 2 for y in range(h)]
    for y in range(h):
        for x in range(w):
            out.putpixel((x, y), src.getpixel((xs[x], ys[y])))
    return out


def pair(frame, rows, lift=0):
    w, h = frame.size
    box = (max(map(len, rows)), 14 + lift if lift else len(rows))
    x, y = (w - box[0]) // 2, (h - box[1]) // 2 + (1 if lift else 0)
    up, down = Image.new('RGBA', (w, h + LIP)), Image.new('RGBA', (w, h + LIP))
    # A aba é a silhueta do botão, mais abaixo e em madeira escura
    for j in range(h):
        for i in range(w):
            if frame.getpixel((i, j))[3]:
                for k in range(1, LIP + 1):
                    up.putpixel((i, j + k), INK if k == LIP else PAL['d'] + (255,))
    face = frame.copy()
    engrave(face, rows, x, y)
    up.alpha_composite(face)
    sunk = frame.copy()
    for j in range(h):
        for i in range(w):
            if sunk.getpixel((i, j)) == SHADE:
                sunk.putpixel((i, j), SUNK)
    engrave(sunk, rows, x, y)
    down.alpha_composite(sunk, (0, LIP))
    return [up, down]


def buttons(blank, exit_src):
    square = stretch(blank, 44, 40, 10)
    wide = stretch(blank, 84, 40, 10)
    broad = stretch(blank, 128, 40, 10)
    # O "X" da loja encosta à moldura, por isso tem o seu próprio feitio
    x_blank = exit_src.copy()
    for y in range(4, 17):
        for x in range(4, 18):
            x_blank.putpixel((x, y), SHADE)
    corner = stretch(x_blank, 36, 34, 8)
    out = {
        'button_store': pair(square, ICONS['store']),
        'button_home': pair(square, ICONS['home']),
        'button_pause': pair(square, ICONS['pause']),
        'button_resume': pair(wide, ICONS['resume']),
        'button_next': pair(square, ICONS['next']),
        'button_previous': pair(square, ICONS['previous']),
        'button_sound': pair(square, ICONS['sound']) + pair(square, ICONS['mute']),
        'button_again': pair(wide, word('Jogar'), 1),
        'button_choose': pair(broad, word('Comprar'), 1) + pair(broad, word('Selecionar'), 1) + pair(broad, word('Selecionado'), 1),
    }
    up, down = pair(corner, ICONS['exit'])
    # Encostado à moldura: ao afundar, o vão fica à sombra
    for y in range(LIP + 2):
        for x in range(1, 33):
            if not down.getpixel((x, y))[3]:
                down.putpixel((x, y), INK)
    out['button_exit'] = [up, down]
    return out
