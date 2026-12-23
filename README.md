# Zombie Lane – modern Android patch kit

**Zombie Lane** (Digital Chocolate, 2012) won't install or run on current phones, and its servers shut down years ago. This kit fixes that. It turns **your own copy** of the original Zombie Lane 1.0.33 APK into two builds:

| Build | What you get |
|---|---|
| `zombielane-fixed.apk` | The original game, patched for Android 12+ and 64-bit-only phones. It plays offline. |
| `zombielane-modded.apk` | The fix, plus unlimited energy, +10 Cash a day, half-price Cash items, Energy Drinks in the Market, and 1-Cash skips for missions that need friends. |

Both builds target Android 15 (API 35). They include compatibility changes for Android 12+, but have not been tested on physical devices or an emulator; behavior can vary by device. On Android 13+, enable reminders in Android Settings → Apps → Zombie Lane → Notifications.

Immersive fullscreen and display-cutout handling are optional. To include them, run `python3 build.py --fullscreen` on Mac/Linux or `build.bat --fullscreen` from a Windows command prompt. Without the flag, the build keeps the original screen behavior.

**No game files are in this repository.** You need your own APK. The kit was tested with the APKPure file `Zombie Lane_1.0.33_Apkpure.apk`, SHA-256 `39b93f6f…0ad6`, and also supports the `Zombie Lane Reboot` 1.0.01 variant. Other copies may work too; if a patch doesn't fit, the script stops safely without building anything.

## How to build

### Windows

1. Install [Python](https://www.python.org/downloads/) (tick **"Add python.exe to PATH"** in the installer) and [Java](https://adoptium.net/).
2. Click the green **Code** button above, then **Download ZIP**. Right-click the ZIP and choose **Extract All**.
3. Put your Zombie Lane APK in the extracted folder, next to `build`.
4. Double-click `build`. When it says **Done**, your APKs are in the `output` folder:
   - `zombielane-fixed.apk`: the original game, working on modern phones.
   - `zombielane-modded.apk`: the same, plus [the mod](#what-the-mod-adds).

Copy one to your phone and tap it to install.

### Mac or Linux

Install Python 3 and Java 11+, download and unzip this kit, put your APK in the folder, then run `python3 build.py` there.

If something is missing, the window tells you what and how to fix it.

On its first run the script downloads two well-known open-source tools, [Apktool](https://github.com/iBotPeaches/Apktool) 2.10.0 and [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer) 1.3.0, and checks their SHA-256. It also creates `my-signing-key.jks`. **Keep that file.** Later builds signed with it install over the top and keep your save. Both builds share it, so you can switch between fixed and modded without losing progress.

If the original Zombie Lane is already on your phone, uninstall it first, because Android won't let a differently-signed copy install over it.

## What the fix changes, and why

- **Target Android level 9 → 35.** Android 14+ refuses to install apps built for very old versions, and Play Protect warns "built for an older version of Android" when the target is more than two versions behind the phone. The game now follows the rules that come with that target: screens and receivers declare whether other apps can open them, notification and alarm intents declare that they can't be changed, reminders are allowed to post notifications (switch them on in Android Settings → Apps → Zombie Lane → Notifications), the old Apache web and JUnit libraries are loaded, and the screen layout stays exactly as before.
- **Optional immersive fullscreen and cutouts (`--fullscreen`).** Hides the status and navigation bars during play, reapplies fullscreen when the game regains focus, and keeps content out of Android display-cutout areas. Curved-edge clipping is device-specific.
- **Removed the 32-bit-only native libraries** (AllJoyn, used only for local Wi-Fi multiplayer). They blocked installation on 64-bit-only phones. That feature is skipped cleanly.
- **Phone-ID calls** (IMEI and similar) crash on Android 10+. All 13 calls in the game and its SDKs now use a per-app ID that needs no permission. The phone-state permission is gone.
- **Reminder notifications** used an Android method removed in Android 6. They're rebuilt on current APIs.
- **Launch credit.** A dismissible dialog shows “Fixed by SABBIR28.GITHUB.IO” each time the game starts.
- **Removed the dead ad offers.** The "FREE" button on the main screen and the "FREE CASH" offer in the Market only ever said "No ads available", because the video-ad network is gone.
- **Dead servers** (game, assets, analytics) now point at the phone's own closed port. Requests fail instantly into the game's built-in offline mode, and can never reach whoever registers those old domains later.
- **Loading-screen freeze.** On fast phones the game could stop for good on the loading bar: it waited for a picture to load, but nothing told the graphics side to load it. The wait now gives that nudge.

All new code is in `files/`. Every edit to the original code is in `build.py`, with comments.

## What the mod adds

The game's shop and friend features are gone, so the mod makes up for them:

- **Unlimited energy.** Energy never runs out.
- **+10 Cash every day.** Given the first time you play each day, with a pop-up message.
- **Half-price Cash items.** Anything that costs Cash costs half (rounded up).
- **1-Cash skips for friend missions.** Mission goals that need neighbours (visiting, hiring, and so on) can be skipped for 1 Cash. Other mission skips cost half.
- **Energy Drinks in the Market.** They used to be gifts from friends only. Now you can buy them with Food.

The modded build installs over the fixed one (and back) without losing your save.

## What still doesn't work

Neighbours, gifts, Facebook, in-app purchases and local Wi-Fi multiplayer all needed servers or services that no longer exist. Rent-A-Cop Rob, the built-in neighbour, still works.

## Licence

The code in this repository is MIT licensed (see `LICENSE`). Zombie Lane itself belongs to its rights holders. This kit includes none of it.
