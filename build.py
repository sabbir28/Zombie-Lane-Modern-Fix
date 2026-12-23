#!/usr/bin/env python3
"""Zombie Lane 1.0.33 (Digital Chocolate, 2012) - modern Android patch kit.

Turns YOUR OWN copy of the original Zombie Lane 1.0.33 APK into:
  * zombielane-fixed.apk   - runs on current phones (Android 14+, 64-bit-only)
  * zombielane-modded.apk  - the fix plus unlimited energy, +10 Cash a day,
                             half-price Cash items and 1-Cash skips for
                             friend-only mission goals

No game files are included in this kit. Needs Python 3.8+ and Java 11+.

Usage:  put the APK in this folder and run build.bat (Windows) or
        python3 build.py (Mac/Linux). Add --fullscreen to opt into immersive
        fullscreen and display-cutout handling. You can also pass the APK path:
        python3 build.py [--fullscreen] "path/to/Zombie Lane_1.0.33.apk"
"""
import argparse, hashlib, os, re, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "tools")
# Apktool's copy of Android's framework, kept inside the kit so an older copy
# cached by another Apktool install can't be picked up instead.
FRAMEWORK = os.path.join(TOOLS, "framework")
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output")

# Pinned tool versions, checked by SHA-256 after download.
APKTOOL = ("https://github.com/iBotPeaches/Apktool/releases/download/v2.12.1/apktool_2.12.1.jar",
           "apktool_2.12.1.jar", "66cf4524a4a45a7f56567d08b2c9b6ec237bcdd78cee69fd4a59c8a0243aeafa")
SIGNER = ("https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar",
          "uber-apk-signer-1.3.0.jar", "e1299fd6fcf4da527dd53735b56127e8ea922a321128123b9c32d619bba1d835")
# The APK this kit was made and tested against (APKPure "Zombie Lane_1.0.33").
KNOWN_APK_SHA256 = "39b93f6f5409a3e9f84a47efdd23e3067333117bc5edad6c27887091ebda0ad6"

KEYSTORE = os.path.join(HERE, "my-signing-key.jks")
KEY_ALIAS, KEY_PASS = "zombielane", "zombielane"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(tool):
    url, name, digest = tool
    path = os.path.join(TOOLS, name)
    if not os.path.exists(path):
        os.makedirs(TOOLS, exist_ok=True)
        print("Downloading", name, "...")
        urllib.request.urlretrieve(url, path + ".part")
        os.replace(path + ".part", path)
    if sha256(path) != digest:
        os.remove(path)
        sys.exit("ERROR: %s failed its checksum and was deleted. Run again." % name)
    return path


def run(*cmd):
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- edits ----

def edit(root, rel, old, new):
    """Replace one exact block of text, which must occur exactly once."""
    path = os.path.join(root, rel)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if text.count(old) != 1:
        sys.exit("ERROR: patch does not fit %s - is this the 1.0.33 APK?" % rel)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new))


def edit_variants(root, rel, variants):
    """Replace exactly one of several known forms of a text block."""
    path = os.path.join(root, rel)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    matches = [(old, new) for old, new in variants if text.count(old) == 1]
    if len(matches) != 1:
        sys.exit("ERROR: patch does not fit %s - unsupported source variant" % rel)
    old, new = matches[0]
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new))


def edit_all_smali(root, func):
    """Run func(text) -> (text, count) over every smali file; return total count."""
    total = 0
    for d, _, files in os.walk(os.path.join(root, "smali")):
        for name in files:
            if not name.endswith(".smali"):
                continue
            path = os.path.join(d, name)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            new, n = func(text)
            if n:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
                total += n
    return total


def put(root, rel, src_name, append_name=None):
    dst = os.path.join(root, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(os.path.join(HERE, "files", src_name), encoding="utf-8") as f:
        text = f.read()
    if append_name:
        append_names = (append_name,) if isinstance(append_name, str) else append_name
        for name in append_names:
            with open(os.path.join(HERE, "files", name), encoding="utf-8") as f:
                text += f.read()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)


def apply_fix(root, fullscreen=False):
    """Root-cause fixes so the 2012 game installs and runs on current Android."""
    S = "smali/com/dchoc/"

    # 1. Target Android 15 (API 35). Android 14+ refuses very old targets, and
    #    Play Protect warns "built for an older version of Android" when the
    #    target is more than 2 levels below the phone's. Step 6 makes the game
    #    follow the rules that come with this target.
    apktool_yml = os.path.join(root, "apktool.yml")
    with open(apktool_yml, encoding="utf-8") as f:
        metadata = f.read()
    sdk_info = (
        "sdkInfo:\n  minSdkVersion: 9\n",
        "sdkInfo:\n  minSdkVersion: 14\n  targetSdkVersion: 14\n",
    )
    matching_sdk_info = [block for block in sdk_info if metadata.count(block) == 1]
    if len(matching_sdk_info) != 1:
        sys.exit("ERROR: patch does not fit apktool.yml - unsupported SDK metadata")
    with open(apktool_yml, "w", encoding="utf-8") as f:
        f.write(metadata.replace(matching_sdk_info[0],
                                 "sdkInfo:\n  minSdkVersion: 16\n  targetSdkVersion: 35\n"))

    # 2. The only native code is 32-bit AllJoyn (local Wi-Fi multiplayer). It
    #    blocks install on 64-bit-only phones, so remove it and only start that
    #    service when its library can actually load.
    shutil.rmtree(os.path.join(root, "lib"), ignore_errors=True)
    edit(root, S + "AlljoynBridge.smali",
         ".method public startService()V\n    .locals 3\n\n"
         "    iget-object v0, p0, Lcom/dchoc/AlljoynBridge;->mRunningService:Landroid/content/ComponentName;\n",
         ".method public startService()V\n    .locals 3\n\n"
         "    invoke-static {}, Lcom/dchoc/compat/Compat;->isAllJoynAvailable()Z\n\n"
         "    move-result v0\n\n    if-eqz v0, :cond_0\n\n"
         "    iget-object v0, p0, Lcom/dchoc/AlljoynBridge;->mRunningService:Landroid/content/ComponentName;\n")

    # 3. Phone IDs (IMEI etc.) are blocked on Android 10+ and crash the game.
    #    Route every call in the app and its SDKs to the Compat layer.
    pat = re.compile(r"invoke-virtual \{([vp]\d+)\}, Landroid/telephony/TelephonyManager;->"
                     r"(getDeviceId|getSubscriberId|getLine1Number)\(\)Ljava/lang/String;")
    n = edit_all_smali(root, lambda t: pat.subn(
        lambda m: "invoke-static {%s}, Lcom/dchoc/compat/Compat;->%s(Landroid/telephony/TelephonyManager;)"
                  "Ljava/lang/String;" % (m.group(1), m.group(2)), t))
    if n != 13:
        sys.exit("ERROR: expected 13 phone-ID calls, found %d" % n)
    manifest = os.path.join(root, "AndroidManifest.xml")
    with open(manifest, encoding="utf-8") as f:
        manifest_text = f.read()
    phone_state_permission = '    <uses-permission android:name="android.permission.READ_PHONE_STATE"/>\n'
    if manifest_text.count(phone_state_permission) > 1:
        sys.exit("ERROR: unexpected duplicate READ_PHONE_STATE permissions in AndroidManifest.xml")
    if phone_state_permission in manifest_text:
        with open(manifest, "w", encoding="utf-8") as f:
            f.write(manifest_text.replace(phone_state_permission, ""))

    # 4. Keep the main-thread networking rules the game was written for, and
    #    add the Compat layer + a notification receiver rebuilt on current APIs
    #    (the old one used a method removed in Android 6 and crashed).
    edit(root, "smali/javax/microedition/midlet/MIDlet.smali",
         "    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V\n\n",
         "    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V\n\n"
         "    invoke-static {p0}, Lcom/dchoc/compat/Compat;->onActivityCreate(Landroid/content/Context;)V\n\n")
    if fullscreen:
        edit(root, "smali/javax/microedition/midlet/MIDlet.smali",
             ".method protected onResume()V\n",
             ".method public onWindowFocusChanged(Z)V\n    .locals 0\n\n"
             "    invoke-super {p0, p1}, Landroid/app/Activity;->onWindowFocusChanged(Z)V\n\n"
             "    if-eqz p1, :cond_immersive_done\n\n"
             "    invoke-static {p0}, Lcom/dchoc/compat/Compat;->applyImmersiveMode(Landroid/app/Activity;)V\n\n"
             "    :cond_immersive_done\n    return-void\n.end method\n\n"
             ".method protected onResume()V\n")
        edit(root, "smali/javax/microedition/midlet/MIDlet.smali",
             '    const-string v1, "MIDlet.onResume"\n\n'
             "    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I\n\n",
             '    const-string v1, "MIDlet.onResume"\n\n'
             "    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I\n\n"
             "    invoke-static {p0}, Lcom/dchoc/compat/Compat;->applyImmersiveMode(Landroid/app/Activity;)V\n\n")
    put(root, S + "idead/notifications/LocalNotificationReceiver.smali", "fixed/LocalNotificationReceiver.smali")

    # 5. Digital Chocolate's servers are gone. Point them at the phone's own
    #    closed port so requests fail instantly into the game's offline mode
    #    (and can never reach whoever registers those domains later).
    dead = {
        "http://idead.dchoc.com/dead/": "http://127.0.0.1:9/dead/",
        "http://idead-stage.dchoc.com:8080/dead/": "http://127.0.0.1:9/dead/",
        "http://192.168.44.163:8080/dead/": "http://127.0.0.1:9/dead/",
        "http://dcassets2-a.cdngc.net/adead/1_0_6/": "http://127.0.0.1:9/adead/1_0_6/",
        "http://dchoc1-a.akamaihd.net/adead/": "http://127.0.0.1:9/adead/",
        "http://dchoc1-a.akamaihd.net/adead/DEV/TEST_03/": "http://127.0.0.1:9/adead/DEV/TEST_03/",
    }
    for host in ("crm-dev", "crm-stage", "crm", "federal", "federaldev", "federalstage"):
        dead[host + ".digitalchocolate.com"] = "127.0.0.1:9"
    for host in ("federal", "federaldev", "federalstage"):
        for p in ("account/track_start_mobile_session", "payment/track_mobile_purchase"):
            dead["http://%s.digitalchocolate.com/%s" % (host, p)] = "http://127.0.0.1:9/" + p

    def repl(t):
        n = 0
        for old, new in dead.items():
            q = '"%s"' % old
            c = t.count(q)
            if c:
                t, n = t.replace(q, '"%s"' % new), n + c
        return t, n
    edit_all_smali(root, repl)

    # The asset-server check waited 10 s unless the server answered "200 OK".
    edit(root, S + "spriteobject/AssetServerConnectionVerifier.smali",
         "    :cond_0\n    sput-boolean v3, Lcom/dchoc/spriteobject/AssetServerConnectionVerifier;->smGotResponse:Z\n\n"
         "    :cond_1\n    return-void",
         "    :cond_0\n    :cond_1\n    sput-boolean v3, Lcom/dchoc/spriteobject/AssetServerConnectionVerifier;->smGotResponse:Z\n\n"
         "    return-void")

    # 6. Rules that come with targeting Android 15.
    M = "AndroidManifest.xml"
    #  - Components with intent filters must say whether other apps can start
    #    them (Android 12). The game's screen must be reachable from the
    #    launcher; the dead billing receiver needn't be reachable at all.
    #  - The game draws its own full-screen layout, so opt out of the forced
    #    edge-to-edge drawing of Android 15 (theme below), keeping the screen
    #    exactly as before.
    edit_variants(root, M, (
        ('<activity android:configChanges="keyboard|keyboardHidden|orientation" '
         'android:label="@string/app_name" android:name=".DCiDead" ',
         '<activity android:configChanges="keyboard|keyboardHidden|orientation" android:exported="true" '
         'android:theme="@style/ZombieLaneTheme" android:label="@string/app_name" android:name=".DCiDead" '),
        ('<activity android:configChanges="keyboard|keyboardHidden|orientation" '
         'android:label="@string/app_name" android:name="com.dchoc.DCiDead" ',
         '<activity android:configChanges="keyboard|keyboardHidden|orientation" android:exported="true" '
         'android:theme="@style/ZombieLaneTheme" android:label="@string/app_name" '
         'android:name="com.dchoc.DCiDead" '),
    ))
    edit_variants(root, M, (
        ('<receiver android:name=".BillingReceiver">',
         '<receiver android:exported="false" android:name=".BillingReceiver">'),
        ('<receiver android:name="com.dchoc.BillingReceiver">',
         '<receiver android:exported="false" android:name="com.dchoc.BillingReceiver">'),
    ))
    #  - Apache HTTP and JUnit left Android's built-in classes (Android 9);
    #    the game's SDKs still use them (PayPal's start-up code calls JUnit). Plain-http blocking (Android 9) is turned off to
    #    keep the same instant offline fallback for the dead servers.
    edit_variants(root, M, (
        ('<application android:debuggable="false" ',
         '<application android:usesCleartextTraffic="true" android:debuggable="false" '),
        ('<application android:debuggable="true" ',
         '<application android:usesCleartextTraffic="true" android:debuggable="false" '),
    ))
    edit(root, M, '    </application>\n',
         '        <uses-library android:name="org.apache.http.legacy" android:required="false"/>\n'
         '        <uses-library android:name="android.test.base" android:required="false"/>\n'
         '    </application>\n')
    #  - Reminder notifications need a permission on Android 13+. Declare it
    #    so players can switch reminders on in Android's app settings. The
    #    game isn't asked to request it: the request's see-through dialog
    #    pauses the game in a way its screen code can't recover from (black
    #    screen).
    edit(root, M, '    <uses-permission android:name="android.permission.INTERNET"/>\n',
         '    <uses-permission android:name="android.permission.INTERNET"/>\n'
         '    <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>\n')
    theme = '<style name="ZombieLaneTheme" parent="@android:style/Theme.DeviceDefault.Light.DarkActionBar"'
    edit(root, "res/values/styles.xml", "</resources>", "    %s />\n</resources>" % theme)
    os.makedirs(os.path.join(root, "res/values-v35"), exist_ok=True)
    with open(os.path.join(root, "res/values-v35/styles.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    %s>\n'
                '        <item name="android:windowOptOutEdgeToEdgeEnforcement">true</item>\n'
                '    </style>\n</resources>\n' % theme)
    #  - A PendingIntent must say whether it is mutable (Android 12), and a
    #    receiver registered in code whether it is exported (Android 14).
    #    Route every call in the app and its SDKs to the Compat layer.
    pi = re.compile(r"invoke-static \{([^}]*)\}, Landroid/app/PendingIntent;->"
                    r"(getActivity|getBroadcast|getService|getActivities)\(([^)]*)\)Landroid/app/PendingIntent;")
    n = edit_all_smali(root, lambda t: pi.subn(
        r"invoke-static {\1}, Lcom/dchoc/compat/Compat;->\2(\3)Landroid/app/PendingIntent;", t))
    if n != 9:
        sys.exit("ERROR: expected 9 PendingIntent calls, found %d" % n)
    rr = re.compile(r"invoke-virtual \{([vp]\d+, [vp]\d+, [vp]\d+)\}, L[^;]+;->registerReceiver\("
                    r"Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;\)Landroid/content/Intent;")
    n = edit_all_smali(root, lambda t: rr.subn(
        r"invoke-static {\1}, Lcom/dchoc/compat/Compat;->registerReceiver(Landroid/content/Context;"
        r"Landroid/content/BroadcastReceiver;Landroid/content/IntentFilter;)Landroid/content/Intent;", t))
    if n != 6:
        sys.exit("ERROR: expected 6 registerReceiver calls, found %d" % n)
    #  - android.util.FloatMath is a hidden API now; use java.lang.Math.
    n = edit_all_smali(root, lambda t: (t.replace("Landroid/util/FloatMath;->sqrt(F)F",
                                                  "Lcom/dchoc/compat/Compat;->sqrt(F)F"),
                                        t.count("Landroid/util/FloatMath;->sqrt(F)F")))
    if n != 1:
        sys.exit("ERROR: expected 1 FloatMath call, found %d" % n)

    # The analytics thread retries the dead "federal" server in a loop with no
    # pause, burning a whole CPU core forever. Its data has nowhere to go, so
    # the thread now ends as soon as it starts.
    edit(root, S + "amagicbox/AMagicBox$FederalJobsProcessor.smali",
         ".method public run()V\n    .locals 5\n",
         ".method public run()V\n    .locals 5\n\n    return-void\n")

    # Loading freeze (about 1 launch in 3 on fast phones): the loader queues a
    # texture, then waits for the GL thread to load it, but the GL thread only
    # runs when a frame is requested and nothing requests one while the loader
    # waits. The wait loop now asks for a frame each time round.
    edit(root, "smali/javax/microedition/lcdui/DCRenderer.smali",
         "    if-lez v0, :cond_0\n\n    const-wide/16 v0, 0x32\n",
         "    if-lez v0, :cond_0\n\n    invoke-static {}, Lcom/dchoc/compat/Compat;->wakeRenderer()V\n\n    const-wide/16 v0, 0x32\n")

    # 7. The video-ad network is gone, so the "FREE" button on the right of the
    #    main screen and the "FREE CASH" offer in the Market (product 8) only
    #    ever say "No ads available". Leave both out.
    edit(root, S + "hud/HUDGame.smali",
         "    iget-object v0, p0, Lcom/dchoc/hud/HUDGame;->mButtonFreeEnergy:Lcom/dchoc/hud/HUDButton;\n\n"
         "    invoke-virtual {p0, v0}, Lcom/dchoc/hud/HUDGame;->addObject(Lcom/dchoc/hud/HUDObject;)V\n", "")
    edit(root, S + "windows/WindowMarket.smali",
         "    invoke-virtual {v4}, Lcom/dchoc/toolkit/Product;->getDchocId()I\n\n    move-result v4\n\n",
         "    invoke-virtual {v4}, Lcom/dchoc/toolkit/Product;->getDchocId()I\n\n    move-result v4\n\n"
         "    const/16 v5, 0x8\n\n    if-eq v4, v5, :goto_1\n\n")


def apply_mod(root, fullscreen=False):
    """Cheats for an abandoned game whose shop and friends are gone."""
    S = "smali/com/dchoc/idead/"
    compat_addons = ["modded/Compat-mod-addon.smali"]
    if fullscreen:
        compat_addons.append("fixed/FullscreenCompat.smali")
    put(root, "smali/com/dchoc/compat/Compat.smali", "fixed/Compat.smali", compat_addons)
    put(root, "smali/com/dchoc/compat/Compat$DailyGiftToast.smali", "modded/DailyGiftToast.smali")

    # Unlimited energy, and the daily Cash gift runs from the profile tick.
    edit(root, S + "player/PlayerProfile.smali",
         ".method public static removeEnergy(I)V\n    .locals 4\n",
         ".method public static removeEnergy(I)V\n    .locals 4\n\n"
         "    # Mod: unlimited energy. Actions never use up energy.\n    return-void\n")
    edit(root, S + "player/PlayerProfile.smali",
         ".method public static logicUpdate(I)I\n    .locals 6\n",
         ".method public static logicUpdate(I)I\n    .locals 6\n\n"
         "    invoke-static {}, Lcom/dchoc/compat/Compat;->onProfileTick()V\n")

    # Half-price Cash items and Cash crop revives.
    edit(root, S + "items/Item.smali",
         ".method public getPrice()I\n    .locals 1\n\n    iget v0, p0, Lcom/dchoc/idead/items/Item;->mPrice:I\n\n    return v0",
         ".method public getPrice()I\n    .locals 2\n\n    iget v0, p0, Lcom/dchoc/idead/items/Item;->mPrice:I\n\n"
         "    iget v1, p0, Lcom/dchoc/idead/items/Item;->mCurrency:I\n\n"
         "    invoke-static {v0, v1}, Lcom/dchoc/compat/Compat;->adjustPrice(II)I\n\n    move-result v0\n\n    return v0")
    edit(root, S + "items/FarmingItem.smali",
         ".method public getRevivePriceCoins()I\n    .locals 1\n\n"
         "    iget v0, p0, Lcom/dchoc/idead/items/FarmingItem;->mRevivePriceCoins:I\n\n    return v0",
         ".method public getRevivePriceCoins()I\n    .locals 2\n\n"
         "    iget v0, p0, Lcom/dchoc/idead/items/FarmingItem;->mRevivePriceCoins:I\n\n"
         "    iget v1, p0, Lcom/dchoc/idead/items/FarmingItem;->mReviveCurrency:I\n\n"
         "    invoke-static {v0, v1}, Lcom/dchoc/compat/Compat;->adjustPrice(II)I\n\n    move-result v0\n\n    return v0")

    # Mission goal skips: 1 Cash for friend-only goals, half price otherwise.
    edit(root, S + "missions/MissionObjective.smali",
         ".method public getUnlockPrice()I\n    .locals 1\n\n"
         "    iget v0, p0, Lcom/dchoc/idead/missions/MissionObjective;->mUnlockPrice:I\n\n    return v0",
         ".method public getUnlockPrice()I\n    .locals 4\n\n"
         "    iget v0, p0, Lcom/dchoc/idead/missions/MissionObjective;->mUnlockPrice:I\n\n"
         "    iget v1, p0, Lcom/dchoc/idead/missions/MissionObjective;->mUnlockCurrency:I\n\n"
         "    iget v2, p0, Lcom/dchoc/idead/missions/MissionObjective;->mType:I\n\n"
         "    iget v3, p0, Lcom/dchoc/idead/missions/MissionObjective;->mSubType:I\n\n"
         "    invoke-static {v0, v1, v2, v3}, Lcom/dchoc/compat/Compat;->adjustObjectiveUnlockPrice(IIII)I\n\n"
         "    move-result v0\n\n    return v0")

    # Energy Drinks were gift-only; sell them in the Market for their Food price.
    edit(root, S + "items/EdibleItem.smali",
         "    iput v0, p0, Lcom/dchoc/idead/items/EdibleItem;->mIconAnimationID:I\n\n    return-void",
         "    iput v0, p0, Lcom/dchoc/idead/items/EdibleItem;->mIconAnimationID:I\n\n"
         "    # Mod: Energy Drinks (subtype 1931) only came as gifts from friends.\n"
         "    # Sell them in the Market for the Food price already in the game data.\n"
         "    iget v0, p0, Lcom/dchoc/idead/items/EdibleItem;->mSubType:I\n\n"
         "    const/16 p1, 0x78b\n\n    if-ne v0, p1, :cond_mod_done\n\n    const/4 v0, 0x1\n\n"
         "    iput-boolean v0, p0, Lcom/dchoc/idead/items/EdibleItem;->mShopItem:Z\n\n"
         "    :cond_mod_done\n    return-void")


# ----------------------------------------------------------------- main ----

def build(src_dir, name, apktool, signer):
    unsigned = os.path.join(WORK, name + "-unsigned.apk")
    run("java", "-jar", apktool, "b", "-p", FRAMEWORK, src_dir, "-o", unsigned)
    run("java", "-jar", signer, "-a", unsigned, "-o", OUT, "--ks", KEYSTORE, "--ksAlias", KEY_ALIAS,
        "--ksPass", KEY_PASS, "--ksKeyPass", KEY_PASS, "--allowResign")
    signed = os.path.join(OUT, name + "-aligned-signed.apk")
    final = os.path.join(OUT, "zombielane-%s.apk" % name)
    os.replace(signed, final)
    if os.path.exists(signed + ".idsig"):
        os.remove(signed + ".idsig")
    print("Built", final)


def find_apk(apk_path=None):
    """The APK passed on the command line, or the one sitting next to this script."""
    if apk_path:
        if os.path.isfile(apk_path):
            return apk_path
        sys.exit("Can't find the file %s" % apk_path)
    apks = [os.path.join(HERE, f) for f in sorted(os.listdir(HERE)) if f.lower().endswith(".apk")]
    if len(apks) == 1:
        return apks[0]
    if not apks:
        sys.exit("No APK found. Put your Zombie Lane 1.0.33 APK in this folder:\n  %s\n"
                 "then run build again." % HERE)
    known = [a for a in apks if sha256(a) == KNOWN_APK_SHA256]
    if len(known) == 1:
        return known[0]
    sys.exit("Found more than one APK in this folder. Leave only your Zombie Lane 1.0.33 APK "
             "here and run build again:\n  " + "\n  ".join(os.path.basename(a) for a in apks))


def parse_args():
    parser = argparse.ArgumentParser(description="Build fixed and modded Zombie Lane APKs.")
    parser.add_argument("--fullscreen", action="store_true",
                        help="opt into immersive fullscreen and display-cutout handling")
    parser.add_argument("apk", nargs="?", help="path to your Zombie Lane APK")
    return parser.parse_args()


def main():
    args = parse_args()
    if shutil.which("java") is None or shutil.which("keytool") is None:
        sys.exit("Java isn't installed (or isn't on PATH). Install it from https://adoptium.net/ "
                 "and run build again.")
    apk = find_apk(args.apk)
    print("Using", os.path.basename(apk))
    if args.fullscreen:
        print("Optional immersive fullscreen and cutout patch enabled.")
    if sha256(apk) != KNOWN_APK_SHA256:
        print("Note: this APK is not the exact file the kit was tested with. "
              "Continuing; the build stops safely if a patch does not fit.")
    apktool, signer = fetch(APKTOOL), fetch(SIGNER)
    if not os.path.exists(KEYSTORE):
        # Your own key. Keep this file: future builds signed with it install
        # over the top and keep your save.
        run("keytool", "-genkeypair", "-keystore", KEYSTORE, "-alias", KEY_ALIAS, "-keyalg", "RSA",
            "-keysize", "2048", "-validity", "36500", "-storepass", KEY_PASS, "-keypass", KEY_PASS,
            "-dname", "CN=Zombie Lane community build")

    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    fixed, modded = os.path.join(WORK, "fixed"), os.path.join(WORK, "modded")
    run("java", "-jar", apktool, "d", "-f", "-p", FRAMEWORK, apk, "-o", fixed)
    apply_fix(fixed, args.fullscreen)
    fullscreen_addons = ["fixed/FullscreenCompat.smali"] if args.fullscreen else None
    put(fixed, "smali/com/dchoc/compat/Compat.smali", "fixed/Compat.smali", fullscreen_addons)
    shutil.copytree(fixed, modded)
    apply_mod(modded, args.fullscreen)
    build(fixed, "fixed", apktool, signer)
    build(modded, "modded", apktool, signer)
    shutil.rmtree(WORK, ignore_errors=True)
    print("\nDone. Copy an APK from the 'output' folder to your phone and install it.")


if __name__ == "__main__":
    main()
