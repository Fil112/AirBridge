# AirBridge v3.6.3: Pro mirroring on the Mac again, quicker clipboard on Windows

AirBridge v3.6.3 fixes the Mac, Windows and Android apps. Linux and iPhone are the same as in 3.6.2: if you already have
3.6.2 there, those apps won't ask you to update.

**On 3.5 or 3.6? AirBridge offers this one by itself, one click and it's done.** Coming from something older, install it
over the one you have.

| | Download |
|---|---|
| **Android** (phones and TVs) | [AirBridge-Android.apk](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Android.apk) |
| **Windows** | [AirBridge-Windows-x64.exe](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Windows-x64.exe) · Snapdragon: [ARM64](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Windows-ARM64.exe) |
| **Mac** | [AirBridge-macOS.dmg](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-macOS.dmg) |
| **Linux** | [x86_64](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Linux-x86_64.AppImage) · [ARM64](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-Linux-aarch64.AppImage) |
| **iPhone** (sideload) | [AirBridge-iOS-unsigned.ipa](https://github.com/ShazanZaidii/AirBridge/releases/latest/download/AirBridge-iOS-unsigned.ipa) |

## Fixes

- **Mac:** Pro mirroring works again. It said its tools were missing, because the adb inside the app couldn't run
  (#55, reported by @alexabbakumov).
- **Android:** Unlock with Touch ID wakes a dark screen on Android 15 and later too, Samsung included (#56, reported by
  @alexabbakumov).
- **Windows:** text, pictures and files copied on another device are on the PC's clipboard at once, not after 10 to 30
  seconds while Windows' clipboard history or a clipboard app is running (thanks @kiraa000, #57, #58).
- **Windows:** Disconnect stays disconnected, also after a restart and when you pressed it on the other device (thanks
  @kiraa000, #59).
- **Android:** copies on the phone keep syncing by themselves after AirBridge stopped and started again (thanks
  @kiraa000, #60).
