## 🔹 About

A Flappy Bird-style game built with GameMaker Studio. Guide your duck through obstacles, collect coins, and unlock new skins in the store!

▶️ **Play it:** https://flappy-duck.helderzx.com/jogo/

## ✨ Features

- Tap/click or press space to flap and keep the duck airborne
- Avoid trunks and obstacles
- Collect coins during gameplay
- Power-ups: shield, magnet, slow motion and double coins
- Land on a nest to collect the egg, worth 3 coins
- Bronze, silver and gold medals at 10, 25 and 50 points
- Unlock up to 6 different duck skins in the store
- High score tracking with persistent save data
- Screen shake effects on collision
- Smooth room transitions
- Home screen lake where the ducks you own swim, under a sky that follows the time of day

## 📝 How to Play

Tap, click or press **Space** to flap. Get past the trunks, collect coins and spend them on new ducks in the store.

## 🛠️ Running it

| Version | Where | How |
|---|---|---|
| Windows | `FlappyDuck.yyp` | `powershell -File tools\compilar.ps1`; the game ends up in `build\windows\` |
| Browser | `web/` | `powershell -File tools\compilar.ps1 browser`, then `python tools/pagina.py`. `web/` is what the site serves: the landing page from `pagina/site/`, with the game GameMaker exports in `web/jogo/`. `python tools/pagina.py entrada` redoes only the landing page |
| Android | `FlappyDuck.yyp` | From GameMaker, with the Android paths and the signing key set in its preferences |

Everything comes out of the one GameMaker project. `referencia/` holds the earlier JavaScript version: it is where the sprite sheet lives and it is not published. `android/` is the old app that wrapped that version, kept until GameMaker builds the Android package.

The project files are generated: `python tools/gamemaker.py` cuts `referencia/sprites.png` into sprites and writes the `.yy` files. Drawings retouched by hand go in `origem/retoques/` and are laid over the sheet. The home screen art (lake, swimming ducks, signs) is drawn by `tools/menu.py`. The scenery is drawn by `tools/fundo.py`, one sprite per layer with a frame for each time of day. Game code lives in `scripts/`, and `extensions/ext_browser/` has the little that only the browser needs (touches in order, screen density, leaving the tab).

Sound: the effects are simple notes the game makes itself when it starts (`scripts/scr_som`). The menu and shop music is the one sound that comes from a file: `python tools/musica.py` writes it from recordings of real instruments (marimba, harp, plucked strings, hand percussion), and `tools/gamemaker.py` registers it. The recordings are not in the repository: `python tools/instrumentos.py` downloads them to `../flappy-duck-instrumentos`. They are CC0 1.0, from the VS Chamber Orchestra: Community Edition (https://github.com/sgossner/VSCO-2-CE). The music plays quietly behind the effects (`MUSIC_GAIN`) and fades out when a game starts.

Tests: with `FD_TEST` set to `fotos`, `fotos,alto` or `maratona` the game plays by itself and saves a picture of each screen. `node tools/browser.js` does the same with the browser export and `python tools/compara.py` compares the two sets.

## 💻 Tech Stack

- GameMaker (GML) for Windows, browser and Android
- Python for generating the project files and the page
- JSON save file

## 🎮 Game Structure

One room and one object. The home screen, the game and the store are states of the same loop, drawn on a small surface that is enlarged by whole numbers.

## 🎯 Learning Goals

- Practice GameMaker Studio and GML scripting
- Implement classic arcade game mechanics
- Work with persistent data (save/load system)
- Create a simple in-game economy with coins and unlockables
- Handle screen transitions and visual effects
