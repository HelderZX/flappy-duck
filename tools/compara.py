"""Compara as imagens de teste do jogo de Windows com as do jogo de browser.

    python tools/compara.py <pasta do Windows> <pasta do browser>

As de Windows são teste_<nome>.png; as de browser são teste_<nome>.rgba (ver tools/browser.js).
Diz, por imagem, quantos pixels diferem e quantos diferem a sério (mais de 3 níveis em 255).
"""
import struct
import sys
from pathlib import Path

from PIL import Image, ImageChops


def load(path):
    if path.suffix == '.png':
        return Image.open(path).convert('RGB')
    data = path.read_bytes()
    w, h = struct.unpack('<II', data[:8])
    return Image.frombytes('RGBA', (w, h), data[8:]).convert('RGB')


def main(a, b):
    bad = 0
    for one in sorted(Path(a).glob('teste_*.png')):
        other = Path(b) / (one.stem + '.rgba')
        name = one.stem[6:]
        if not other.exists():
            print(f'{name:10} FALTA no browser')
            bad += 1
            continue
        x, y = load(one), load(other)
        if x.size != y.size:
            print(f'{name:10} tamanhos diferentes: {x.size} e {y.size}')
            bad += 1
            continue
        dif = ImageChops.difference(x, y).convert('L', matrix=None) if False else ImageChops.difference(x, y)
        worst = [max(p) for p in dif.getdata()]
        real = sum(1 for v in worst if v > 3)
        bad += real > 0
        print(f'{name:10} {x.size[0]}x{x.size[1]}  diferentes: {sum(1 for v in worst if v):6}  a sério: {real:6}  maior desvio: {max(worst):3}')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1], sys.argv[2]) else 0)
