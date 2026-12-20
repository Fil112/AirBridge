# AirBridge v3.6.2: 21 languages, Android TV, and the fixes you asked for

AirBridge v3.6.2 is for every system. **On 3.5 or 3.6 your apps offer it by themselves, one click and it's done.**
Coming from something older, install it over the one you have.

| | Download |
|---|---|
| **Android** (phones and TVs) | [AirBridge-Android.apk](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Android.apk) |
| **Windows** | [AirBridge-Windows-x64.exe](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Windows-x64.exe) · Snapdragon: [ARM64](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Windows-ARM64.exe) |
| **Mac** | [AirBridge-macOS.dmg](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-macOS.dmg) |
| **Linux** | [x86_64](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Linux-x86_64.AppImage) · [ARM64](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Linux-aarch64.AppImage) |
| **iPhone** (sideload) | [AirBridge-iOS-unsigned.ipa](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-iOS-unsigned.ipa) |

## 21 languages

Ten new ones, in every app and on AirWeb's page: **Russian** (thanks @DaniilMorozov, #41), **Korean** (thanks @heyroocoke,
#48), **Chinese** Simplified and Traditional (#50), **Arabic** read right to left (#51), and five spoken Arabics: Egyptian,
Levantine, Maghrebi, Gulf and Iraqi, with Modern Standard Arabic behind them for anything they don't say themselves.

The language list now has a search that finds a language by any name it goes by: "Chinese", "中文" or "zhongwen" all work.

## Android TV

AirBridge installs on Android TV (#52): it shows on the TV's home screen, works with the remote, and your computers show
it as a TV, with "Mirror TV" to see its screen.

## Fixes

- **macOS:** turning off Accessibility while controlling another device no longer freezes the Mac (#49, reported by
  @VSZ2020).
- **Windows:** Uninstall works again: it used to close itself before removing anything (#39, reported by u/TraxDinosaur).
  It can also uninstall without a question now, for winget and Scoop.
- **Windows:** the cursor comes back even when AirBridge is ended from Task Manager while it's on another device.
- **Linux on KDE:** the cursor crosses on any part of an edge, not only when the device covers all of it, and the input
  capture question is asked once instead of after every change (#37, reported by @ProbablyM-S).
- **Linux:** screen sharing stops as soon as nobody mirrors the computer any more (#37).
- **Android:** the floating bubble stays where you put it (#37).
- **Android:** Touch ID unlock and its calibration work on Samsung and stock Android lock screens, not only vivo's (#45,
  reported by u/Mindless_Pumpkin1111).
- **Android:** a Stop button on the device's card while your screen shows there, also once the notification is gone (#35).
- **Android:** swiping "Waiting for devices" away stops the phone looking until something connects (#43).
- **Mirroring:** swipe up and hold on the gesture bar opens Recents instead of Google Lens (#30).
- **Mirroring:** "Unlock with Touch ID" in the mirror window can be clicked, and app locks get it too (#31).
- **Mirroring:** the cursor crosses into a mirrored phone through the screen edge as into any other device (#32).
- **Mirroring:** volume, brightness and the media keys work the phone while its mirror window is in front (#53).
- **Mirroring:** a swipe that starts on a shortcut tile beside a full-screen picture no longer presses it.
- **Mac and iPhone:** a paired device that isn't around says "Not found on the network" instead of "Reconnecting…" (#29).
- **Mac:** a sharp menu bar icon (thanks @DaniilMorozov, #42).
- **Android:** UPI next to Buy me a pizza, for India. 🍕
