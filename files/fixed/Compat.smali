.class public final Lcom/dchoc/compat/Compat;
.super Ljava/lang/Object;
.source "Compat.java"

# Compatibility layer added so this 2012 game runs on current Android.
#  - getDeviceId(): TelephonyManager.getDeviceId() throws SecurityException on
#    Android 10+ (and on any version once the runtime permission is missing).
#    Every caller in the app and its SDKs is redirected here; we return the
#    per-app Settings.Secure.ANDROID_ID instead, which needs no permission.
#  - isAllJoynAvailable(): local Wi-Fi multiplayer needs 32-bit-only native
#    libraries. Only start that service if the library can actually load.
#  - onActivityCreate(): keep the main-thread networking rules the game was
#    written for (targetSdk 9) and register a notification channel (API 26+).

.field public static final CHANNEL_ID:Ljava/lang/String; = "zombielane_reminders"

.field private static sAllJoynAvailable:Z

.field private static sAllJoynChecked:Z

.field private static sDeviceId:Ljava/lang/String;


.method private constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static getDeviceId(Landroid/telephony/TelephonyManager;)Ljava/lang/String;
    .locals 3

    sget-object v0, Lcom/dchoc/compat/Compat;->sDeviceId:Ljava/lang/String;

    if-eqz v0, :cond_lookup

    return-object v0

    :cond_lookup
    const/4 v0, 0x0

    :try_start_0
    invoke-static {}, Ljavax/microedition/midlet/MIDlet;->getMIDletInstance()Ljavax/microedition/midlet/MIDlet;

    move-result-object v1

    if-eqz v1, :cond_default

    invoke-virtual {v1}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v1

    const-string v2, "android_id"

    invoke-static {v1, v2}, Landroid/provider/Settings$Secure;->getString(Landroid/content/ContentResolver;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    if-eqz v0, :cond_default

    invoke-virtual {v0}, Ljava/lang/String;->length()I

    move-result v1

    if-eqz v1, :cond_default

    sput-object v0, Lcom/dchoc/compat/Compat;->sDeviceId:Ljava/lang/String;

    return-object v0

    :catch_0
    move-exception v1

    :cond_default
    const-string v0, "zombielane000000"

    return-object v0
.end method

.method public static isAllJoynAvailable()Z
    .locals 2

    sget-boolean v0, Lcom/dchoc/compat/Compat;->sAllJoynChecked:Z

    if-nez v0, :cond_done

    const/4 v0, 0x1

    sput-boolean v0, Lcom/dchoc/compat/Compat;->sAllJoynChecked:Z

    :try_start_0
    const-string v1, "alljoyn_java"

    invoke-static {v1}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V

    sput-boolean v0, Lcom/dchoc/compat/Compat;->sAllJoynAvailable:Z
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    goto :cond_done

    :catch_0
    move-exception v1

    :cond_done
    sget-boolean v0, Lcom/dchoc/compat/Compat;->sAllJoynAvailable:Z

    return v0
.end method

.method public static onActivityCreate(Landroid/content/Context;)V
    .locals 1

    :try_start_0
    new-instance v0, Landroid/os/StrictMode$ThreadPolicy$Builder;

    invoke-direct {v0}, Landroid/os/StrictMode$ThreadPolicy$Builder;-><init>()V

    invoke-virtual {v0}, Landroid/os/StrictMode$ThreadPolicy$Builder;->permitAll()Landroid/os/StrictMode$ThreadPolicy$Builder;

    move-result-object v0

    invoke-virtual {v0}, Landroid/os/StrictMode$ThreadPolicy$Builder;->build()Landroid/os/StrictMode$ThreadPolicy;

    move-result-object v0

    invoke-static {v0}, Landroid/os/StrictMode;->setThreadPolicy(Landroid/os/StrictMode$ThreadPolicy;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    goto :goto_channel

    :catch_0
    move-exception v0

    :goto_channel
    invoke-static {p0}, Lcom/dchoc/compat/Compat;->ensureNotificationChannel(Landroid/content/Context;)V

    return-void
.end method

.method public static ensureNotificationChannel(Landroid/content/Context;)V
    .locals 5

    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    const/16 v1, 0x1a

    if-lt v0, v1, :cond_done

    :try_start_0
    const-string v0, "notification"

    invoke-virtual {p0, v0}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Landroid/app/NotificationManager;

    if-eqz v0, :cond_done

    new-instance v1, Landroid/app/NotificationChannel;

    const-string v2, "zombielane_reminders"

    const-string v3, "Game reminders"

    const/4 v4, 0x3

    invoke-direct {v1, v2, v3, v4}, Landroid/app/NotificationChannel;-><init>(Ljava/lang/String;Ljava/lang/CharSequence;I)V

    invoke-virtual {v0, v1}, Landroid/app/NotificationManager;->createNotificationChannel(Landroid/app/NotificationChannel;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :cond_done
    return-void

    :catch_0
    move-exception v0

    return-void
.end method

# Identifiers that need READ_PHONE_STATE (only the dead Fortumo SMS-payment SDK
# asks for these). Report "not available", exactly like a phone without a SIM.
.method public static getSubscriberId(Landroid/telephony/TelephonyManager;)Ljava/lang/String;
    .locals 1

    const/4 v0, 0x0

    return-object v0
.end method

.method public static getLine1Number(Landroid/telephony/TelephonyManager;)Ljava/lang/String;
    .locals 1

    const/4 v0, 0x0

    return-object v0
.end method
