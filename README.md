## 🔹 About

A Flappy Bird-style game built with GameMaker Studio. Guide your duck through obstacles, collect coins, and unlock new skins in the store!

▶️ **Play it:** https://helderzx.com/flappy-duck/

## ✨ Features

- Tap/click or press space to flap and keep the duck airborne
- Avoid trunks and obstacles
- Collect coins during gameplay
- Power-ups: shield, magnet, slow motion and double coins
- Land on a nest to collect the egg, worth 3 coins
- Bronze, silver and gold medals at 10, 25 and 50 points
- Unlock up to 14 different duck skins in the store
- High score tracking with persistent save data
- Screen shake effects on collision
- Smooth room transitions

## 📝 How to Play

Tap, click or press **Space** to flap. Get past the trunks, collect coins and spend them on new ducks in the store.

## 🛠️ Running it

| Version | Where | How |
|---|---|---|
| Web | `web/` | Open `web/index.html` in a browser |
| Android | `android/` | `cd android && ./gradlew assembleDebug` (needs the Android SDK); the APK ends up in `app/build/outputs/apk/debug/` |
| GameMaker (original) | `FlappyDuck.yyp` | Open the project in GameMaker Studio |

The web version is a rewrite of the GameMaker game with the same sprites, sizes and prices. It adds power-ups, crows, nests, medals and a difficulty curve in which every jump can be made. The Android app shows the files in `web/`.
After changing a sprite, run `python3 tools/sprites.py` (needs Pillow).

For the Play Store, `./gradlew bundleRelease` signs with the key described in `android/assinatura.properties` (`ficheiro`, `nome`, `senha`). Neither that file nor its key is in the repository.

`android/teste.keystore` only signs test builds. It must not be used for the Play Store.

## 💻 Tech Stack

- GameMaker Studio (GML) for the original
- JavaScript and Canvas for the web version
- Java and WebView for the Android app
- Buffer-based save system for persistent data
- JSON for save file serialization

## 🎮 Game Structure

- **rm_home** - Main menu with play and store buttons
- **rm_game** - Main gameplay room
- **rm_store** - Shop to purchase new duck skins

## 🎯 Learning Goals

- Practice GameMaker Studio and GML scripting
- Implement classic arcade game mechanics
- Work with persistent data (save/load system)
- Create a simple in-game economy with coins and unlockables
- Handle screen transitions and visual effects
