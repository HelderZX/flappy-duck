"""Seis patos feitos do mundo do jogo: troncos, letras de pedra, ninho, corvo e moedas.

    python3 tools/skins.py

Escreve origem/patos/<pato>.png: uma tira de dez quadros de 42x44 com o bater de asas. Cada pato vive em
tools/patos/<pato>.py. Ainda não estão no jogo.
"""
import importlib
from pathlib import Path

from PIL import Image

from patos.base import D

OUT = Path(__file__).resolve().parents[1] / 'origem/patos'
DUCKS = ['chamariz', 'pedra', 'casca', 'corvo', 'espantalho', 'mealheiro']

OUT.mkdir(parents=True, exist_ok=True)
for name in DUCKS:
    strip = Image.new('RGBA', (42 * 10, 44))
    for n in range(10):
        duck = D(n)
        importlib.import_module(f'patos.{name}').vestir(duck)
        strip.paste(duck.im, (42 * n, 0))
    strip.save(OUT / f'{name}.png', optimize=True)
