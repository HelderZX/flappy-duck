"""As peças das telas de fim de partida e de pausa, continuadas a partir das tabuletas e das letras do jogo."""
from PIL import Image

from new_art import INK, PAL, all_art, ascii_art, outline

NAVY = (12, 46, 68, 255)
GREEN = (19, 76, 76, 255)

# Letra fina do "Recorde", para as etiquetas do quadro. Começam 2 linhas acima as maiúsculas, o d e o t.
THIN = {
    'R': ['cccc.', 'd...c', 'd...c', 'cccc.', 'd...d', 'd...d', 'd...d'],
    'P': ['cccc.', 'd...c', 'd...c', 'cccd.', 'd....', 'd....', 'd....'],
    'M': ['c...c', 'cc.cc', 'd.c.d', 'd...d', 'd...d', 'd...d', 'd...d'],
    'e': ['', '', '.ccc.', 'd...c', 'ccccc', 'd....', '.ddd.'],
    'c': ['', '', '.ccc', 'd...', 'd...', 'd...', '.ddd'],
    'o': ['', '', '.ccc.', 'd...c', 'd...d', 'd...d', '.ddd.'],
    'r': ['', '', 'c.cc', 'cc..', 'd...', 'd...', 'd...'],
    'd': ['....c', '....c', '.cccc', 'd...d', 'd...d', 'd...d', '.dddd'],
    'n': ['', '', 'cccc.', 'd...c', 'd...d', 'd...d', 'd...d'],
    't': ['.c.', '.c.', 'ccc', '.d.', '.d.', '.d.', '.dd'],
    's': ['', '', '.ccc', 'd...', '.cc.', '...d', 'ddd.'],
    'a': ['', '', '.ccc.', '....c', '.cccc', 'd...d', '.dddd'],
    'á': ['...c.', '..c..', '.ccc.', '....c', '.cccc', 'd...d', '.dddd'],
    'F': ['ccccc', 'd....', 'd....', 'cccc.', 'd....', 'd....', 'd....'],
    'J': ['....c', '....c', '....c', '....d', 'd...d', 'd...d', '.ddd.'],
    'l': ['c', 'c', 'c', 'd', 'd', 'd', 'd'],
    'm': ['', '', 'cc.c.', 'c.c.c', 'd.d.d', 'd.d.d', 'd.d.d'],
    'p': ['', '', 'cccc.', 'd...c', 'd...d', 'd...d', 'dddd.', 'd....', 'd....'],
    'u': ['', '', 'c...c', 'c...c', 'd...d', 'd...d', '.dddd'],
    ' ': ['..'],
}

# Letras gordas, no feitio dos algarismos do placar
FAT = {
    'Q': ['..xxxxx..', '.xxxxxxx.', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx', 'xxx...xxx',
          'xxx...xxx', 'xxx...xxx', 'xxx.xxxxx', 'xxx..xxxx', '.xxxxxxx.', '..xxxxxxx', '.......xx'],
    'u': [''] * 4 + ['xxx..xxx'] * 7 + ['xxxxxxxx', '.xxxxxxx', '..xxxxxx'],
    'a': [''] * 4 + ['.xxxxxx.', '.xxxxxxx', '.....xxx', '..xxxxxx', '.xxxxxxx', 'xxx..xxx', 'xxx..xxx', 'xxxxxxxx',
                     'xxxxxxxx', '.xxxxxxx'],
    'c': [''] * 4 + ['..xxxxx', '.xxxxxx', 'xxxx...', 'xxx....', 'xxx....', 'xxx....', 'xxxx...', 'xxxxxxx', '.xxxxxx',
                     '..xxxxx'],
    'P': ['xxxxxxx.', 'xxxxxxxx', 'xxxxxxxx', 'xxx..xxx', 'xxx..xxx', 'xxx..xxx', 'xxxxxxxx', 'xxxxxxxx', 'xxxxxxx.'] + ['xxx.....'] * 5,
    's': [''] * 4 + ['.xxxxxxx', 'xxxxxxxx', 'xxx.....', 'xxxxxxx.', 'xxxxxxxx', '.xxxxxxx', '.....xxx', '.....xxx', 'xxxxxxxx', 'xxxxxxx.'],
    '1': ['..xxx', '.xxxx', 'xxxxx', 'xxxxx'] + ['..xxx'] * 10,
    '2': ['.xxxxxx.', 'xxxxxxxx', 'xxx..xxx', '.....xxx', '.....xxx', '....xxxx', '...xxxx.', '..xxxx..', '.xxxx...', 'xxxx....',
          'xxx.....', 'xxxxxxxx', 'xxxxxxxx', 'xxxxxxxx'],
    '3': ['.xxxxxx.', 'xxxxxxxx', 'xxx..xxx', '.....xxx', '.....xxx', '..xxxxx.', '..xxxxx.', '..xxxxxx', '.....xxx', '.....xxx',
          'xxx..xxx', 'xxxxxxxx', 'xxxxxxxx', '.xxxxxx.'],
    '!': ['xxx'] * 9 + ['.x.', '', 'xxx', 'xxx', 'xxx'],
}


def label(word):
    tall = max(len(THIN[ch]) for ch in word) + 1
    img = Image.new('RGBA', (len(word) * 6, tall))
    x = 0
    for ch in word:
        for y, row in enumerate(THIN[ch]):
            for i, c in enumerate(row):
                if c != '.':
                    img.putpixel((x + i, y), PAL['l' if c == 'c' else 'm'] + (255,))
        x += max(map(len, THIN[ch])) + 1
    img = img.crop((0, 0, x, tall))
    # A mesma sombra azul que o "Recorde" tem por dentro das letras
    lit = {(i, j) for i in range(x) for j in range(tall) if img.getpixel((i, j))[3]}
    for i, j in lit:
        if (i + 1, j + 1) not in lit and i + 1 < x and j + 1 < tall:
            img.putpixel((i + 1, j + 1), NAVY)
    return img


def title(word, letters=None):
    parts = []
    for ch in word:
        rows = (letters or FAT)[ch]
        w = max(map(len, rows))
        solid = {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'x'}
        part = Image.new('RGBA', (w, 17))
        for x, y in solid:
            c = 'l' if (x, y - 1) not in solid else 'n' if (x, y + 1) not in solid or (x + 1, y) not in solid else 'm'
            part.putpixel((x, y), PAL[c] + (255,))
        parts.append(outline(part))
    img = Image.new('RGBA', (sum(p.width for p in parts), 19))
    x = 0
    for p in parts:
        img.alpha_composite(p, (x, 0))
        x += p.width
    return img


def plank(board, w=184, inside=90):
    """A tabuleta dos pontos, mais larga e mais alta. Os veios da madeira são espalhados de novo."""
    def wide(top, bottom):
        strip = board.crop((0, top, 64, bottom))
        out = Image.new('RGBA', (w, bottom - top))
        for x in range(28, w - 28):
            out.paste(strip.crop((32, 0, 33, bottom - top)), (x, 0))
        out.paste(strip.crop((0, 0, 28, bottom - top)), (0, 0))
        out.paste(strip.crop((36, 0, 64, bottom - top)), (w - 28, 0))
        return out

    img = Image.new('RGBA', (w, 14 + inside))
    img.paste(wide(5, 12), (0, 0))
    img.paste(wide(36, 43), (0, 7 + inside))
    corner, middle, base = wide(12, 18), wide(24, 25), wide(30, 36)
    for y in range(6, inside - 6):
        img.paste(middle, (0, 7 + y))
    img.paste(corner, (0, 7))
    img.paste(base, (0, 1 + inside))
    for x, y, n, c in ((34, 2, 9, 'd'), (61, 4, 12, 'b'), (92, 2, 14, 'd'), (112, 5, 8, 'c'), (47, 1, 7, 'b'),
                       (38, 3, 11, 'd'), (70, 5, 10, 'b'), (101, 1, 12, 'c'), (84, 3, 8, 'd')):
        for i in range(n):
            img.putpixel((x + i, y), PAL[c] + (255,))
            img.putpixel((w - 1 - x - i, 7 + inside + y), PAL[c] + (255,))
    return img


def panel(board):
    img = plank(board)
    # Encaixe da medalha, cavado no quadro
    for y in range(34, 76):
        for x in range(18, 52):
            edge = x in (18, 51) or y in (34, 75)
            if edge and (x in (18, 51)) and (y in (34, 75)):
                continue
            img.putpixel((x, y), INK if edge else NAVY)
    for y in range(35, 75):
        img.putpixel((52, y), (25, 94, 79, 255))
    for x in range(19, 51):
        img.putpixel((x, 76), (25, 94, 79, 255))
    # Riscos que separam as linhas
    for y in (55, 74):
        for x in range(64, 166, 3):
            img.putpixel((x, y), NAVY)
            img.putpixel((x + 1, y), NAVY)
    return img


def centred(img, w):
    out = Image.new('RGBA', (w, img.height))
    out.paste(img, ((w - img.width) // 2, 0))
    return out


def star():
    return outline(ascii_art(['..y..', '..y..', 'yygyy', '.ygy.', '.g.g.']))


def empty_medal():
    """A silhueta, no encaixe, de quem ainda não ganhou nenhuma."""
    img = all_art()['medal'][0]
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y))[3]:
                img.putpixel((x, y), (17, 62, 74, 255))
    return img


def end_screen(frames):
    return {
        'end_panel': [panel(frames('board_points')[12])],
        'end_title': [title('Quac!')],
        'pause_panel': [plank(frames('board_points')[12], 120, 36)],
        'pause_title': [title('Pausa')],
        'count': [centred(title(n), 10) for n in '123'],
        'label_points': [label('Pontos')],
        'label_record': [label('Recorde')],
        'label_coins': [label('Moedas')],
        'star': [star()],
        'medal_empty': [empty_medal()],
    }
