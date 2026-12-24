"""O pato original (duck01) numa tela de 42x44, com o corpo em (21, 27), como os outros patos com adereços."""
import json
import re
from pathlib import Path

from PIL import Image

REF = Path(__file__).resolve().parents[2] / 'referencia'
ATLAS = json.loads(re.search(r'ATLAS = (.*)', (REF / 'sprites.js').read_text(encoding='utf-8')).group(1).rstrip(';'))
SHEET = Image.open(REF / 'sprites.png').convert('RGBA')
INK = '#131313'
BODY = ['#424c6e', '#657392', '#7c8aa6', '#92a1b9', '#afbacd', '#c7cfdd']


def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


class D:
    """Um dos dez quadros do bater de asas."""

    def __init__(self, n):
        duck = ATLAS['duck01']
        x, y = duck['f'][n]
        self.n = n
        self.im = Image.new('RGBA', (42, 44))
        self.im.paste(SHEET.crop((x, y, x + duck['w'], y + duck['h'])), (6, 12))
        self.px = self.im.load()

    def put(self, x, y, c):
        if 0 <= x < 42 and 0 <= y < 44:
            self.px[x, y] = h(c) + (255,)

    def stamp(self, rows, x, y, colors):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c != '.':
                    self.put(x + i, y + j, colors[c])
