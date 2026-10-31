# Zombie Lane – modern Android patch kit

**Zombie Lane** (Digital Chocolate, 2012) won't install or run on current phones, and its servers shut down years ago. This kit fixes that. It turns **your own copy** of the original Zombie Lane 1.0.33 APK into two builds:

| Build | What you get |
|---|---|
| `zombielane-fixed.apk` | The original game, working on Android 14+ and on 64-bit-only phones. It plays offline. |
| `zombielane-modded.apk` | The fix, plus unlimited energy, +10 Cash a day, half-price Cash items, Energy Drinks in the Market, and 1-Cash skips for missions that need friends. |

**No game files are in this repository.** You need the original APK yourself, version 1.0.33. The kit was tested with the APKPure file `Zombie Lane_1.0.33_Apkpure.apk`, SHA-256 `39b93f6f…0ad6`. Other copies of 1.0.33 should work too. If a patch doesn't fit, the script stops safely without building anything.

## How to build

### Windows

1. **Install Python.** Download it from [python.org](https://www.python.org/downloads/) and run the installer. On the first screen, tick the box **"Add python.exe to PATH"** before clicking **Install Now**.
2. **Install Java.** Download the installer from [Adoptium](https://adoptium.net/) (the big download button) and run it, keeping the default options.
3. **Download this kit.** At the top of this page, click the green **Code** button, then **Download ZIP**. Open your Downloads folder, right-click the ZIP file and choose **Extract All**. This gives you a normal folder containing a file called `build` (or `build.bat`).
4. **Start the build.** Open a second File Explorer window showing where your Zombie Lane APK file is. Click the APK and hold the mouse button down, move it on top of the `build` file in the kit folder, and let go. A black window opens and shows progress. The first run takes a few minutes.
5. **Get your APKs.** When the black window says **Done**, press any key to close it. Open the `output` folder inside the kit folder. You'll find two files:
   - `zombielane-fixed.apk`: the original game, working on modern phones.
   - `zombielane-modded.apk`: the same, plus the mod described below.

   Copy the one you want to your phone (USB cable, Google Drive, etc.), tap it on the phone, and allow installing from that source if Android asks.

### Mac or Linux

Install Python 3 and Java 11 or newer, download and unzip this kit, open a terminal in the kit folder and run:

```
python3 build.py "path/to/Zombie Lane_1.0.33_Apkpure.apk"
```

The APKs appear in the `output` folder.

### If something goes wrong

The black window stays open and explains what happened. The most common causes are Python or Java not being installed (or the "Add to PATH" box not being ticked: reinstall Python and tick it), or a different version of the APK.

On its first run the script downloads two well-known open-source tools, [Apktool](https://github.com/iBotPeaches/Apktool) 2.10.0 and [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer) 1.3.0, and checks their SHA-256. It also creates `my-signing-key.jks`. **Keep that file.** Later builds signed with it install over the top and keep your save. Both builds share it, so you can switch between fixed and modded without losing progress.

If the original Zombie Lane is already on your phone, uninstall it first, because Android won't let a differently-signed copy install over it.

## What the fix changes, and why

- **Target Android level 9 → 24.** Android 14+ refuses to install apps built for very old versions.
- **Removed the 32-bit-only native libraries** (AllJoyn, used only for local Wi-Fi multiplayer). They blocked installation on 64-bit-only phones. That feature is skipped cleanly.
- **Phone-ID calls** (IMEI and similar) crash on Android 10+. All 13 calls in the game and its SDKs now use a per-app ID that needs no permission. The phone-state permission is gone.
- **Reminder notifications** used an Android method removed in Android 6. They're rebuilt on current APIs.
- **Dead servers** (game, assets, analytics) now point at the phone's own closed port. Requests fail instantly into the game's built-in offline mode, and can never reach whoever registers those old domains later.

All new code is in `files/`. Every edit to the original code is in `build.py`, with comments.

## What still doesn't work

Neighbours, gifts, Facebook, in-app purchases and local Wi-Fi multiplayer all needed servers or services that no longer exist. Rent-A-Cop Rob, the built-in neighbour, still works.

## Licence

The code in this repository is MIT licensed (see `LICENSE`). Zombie Lane itself belongs to its rights holders. This kit includes none of it.
