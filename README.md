# Splitlane

An endless first-person motorbike ride. Pass close, don't touch, earn coins, and buy faster bikes that open new roads.

**Play:** https://todalgustav-web.github.io/splitlane/

It runs in the browser on iPhone, iPad, Android and computers, installs to the home screen, and works offline after the first visit.

## Install

| Device | How |
|---|---|
| iPhone, iPad | Open the link in Safari, tap Share, then **Add to Home Screen**. Open it from the icon once while online. |
| Android | Tap **Install app** in the menu, or install [`android/Splitlane.apk`](android/Splitlane.apk). |
| Computer | Tap **Install app** in the menu (Chrome, Edge), or just play in the browser. |

Needs WebGL 2: iOS 15 or later, or a current Chrome, Edge, Firefox or Safari.

Coins and bikes are saved on the device. The browser version, the home screen app and the Android app each keep their own save.

## Controls

| | Speed | Steer | Pause |
|---|---|---|---|
| Touch | Slide a finger up or down on the bottom half | Left and right, or tilt | Tap with a second finger |
| Keyboard | Up and down, or W and S | Left and right, or A and D | Esc |
| Gamepad | Right and left trigger | Left stick | Start |

## Files

- `index.html`, `game.js`: the game. No libraries. Bikes, cars, trees, textures and sounds are all generated in code.
- `pwa.js`, `sw.js`, `manifest.webmanifest`: installing and offline play.
- `android/build_apk.py`: builds and signs the APK from the same files.
- `tools/stamp.py`: gives the offline cache a new version.

## Release a change

```sh
python3 tools/stamp.py              # always, or installed apps keep the old version
python3 android/build_apk.py        # only for a new APK; raise VC and VN first
git add -A && git commit -m "What changed" && git push
```

Installed apps download the update in the background and use it the next time they start.

The APK signing key is not in this repo. Without it, a new APK will not install over an existing one.

## Run it locally

```sh
python3 -m http.server 8000
```

Then open http://localhost:8000.
