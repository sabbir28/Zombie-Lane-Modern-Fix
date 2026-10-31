
# ---- Mod: unlimited energy + 10 Cash every day ----

.field private static sNextDailyCheckMs:J

# Called every game tick from PlayerProfile.logicUpdate().
.method public static onProfileTick()V
    .locals 5

    invoke-static {}, Lcom/dchoc/idead/player/PlayerProfile;->isInitialized()Z

    move-result v0

    if-eqz v0, :cond_done

    invoke-static {}, Lcom/dchoc/idead/player/PlayerProfile;->hasFullEnergy()Z

    move-result v0

    if-nez v0, :cond_daily

    invoke-static {}, Lcom/dchoc/idead/player/PlayerProfile;->setFullEnergy()V

    :cond_daily
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    move-result-wide v0

    sget-wide v2, Lcom/dchoc/compat/Compat;->sNextDailyCheckMs:J

    cmp-long v4, v0, v2

    if-ltz v4, :cond_done

    const-wide/32 v2, 0xea60

    add-long/2addr v2, v0

    sput-wide v2, Lcom/dchoc/compat/Compat;->sNextDailyCheckMs:J

    invoke-static {}, Lcom/dchoc/compat/Compat;->grantDailyCashIfDue()V

    :cond_done
    return-void
.end method

# Gives 10 Cash once per calendar day (phone's local date). The cash is added
# and the game save requested first; the day is recorded afterwards, so a
# crash in between can only re-give the gift, never lose it.
.method private static grantDailyCashIfDue()V
    .locals 6

    :try_start_0
    invoke-static {}, Ljavax/microedition/midlet/MIDlet;->getMIDletInstance()Ljavax/microedition/midlet/MIDlet;

    move-result-object v0

    if-eqz v0, :cond_done

    invoke-static {}, Ljava/util/Calendar;->getInstance()Ljava/util/Calendar;

    move-result-object v1

    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Ljava/util/Calendar;->get(I)I

    move-result v2

    mul-int/lit16 v2, v2, 0x3e8

    const/4 v3, 0x6

    invoke-virtual {v1, v3}, Ljava/util/Calendar;->get(I)I

    move-result v3

    add-int/2addr v2, v3

    const-string v1, "zombielane_mod"

    const/4 v3, 0x0

    invoke-virtual {v0, v1, v3}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v1

    const-string v4, "lastDailyCashDay"

    invoke-interface {v1, v4, v3}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result v5

    if-eq v5, v2, :cond_done

    const/16 v5, 0xa

    invoke-static {v5}, Lcom/dchoc/idead/player/PlayerProfile;->addCash(I)V

    invoke-static {}, Lcom/dchoc/idead/GameEngine;->getInstance()Lcom/dchoc/idead/GameEngine;

    move-result-object v5

    const/4 v3, 0x1

    invoke-virtual {v5, v3, v3}, Lcom/dchoc/idead/GameEngine;->setSaveGameState(ZZ)V

    invoke-interface {v1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v1

    invoke-interface {v1, v4, v2}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;

    move-result-object v1

    invoke-interface {v1}, Landroid/content/SharedPreferences$Editor;->commit()Z

    new-instance v1, Lcom/dchoc/compat/Compat$DailyGiftToast;

    invoke-direct {v1, v0}, Lcom/dchoc/compat/Compat$DailyGiftToast;-><init>(Landroid/content/Context;)V

    invoke-virtual {v0, v1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :cond_done
    return-void

    :catch_0
    move-exception v0

    return-void
.end method

# Mod: Cash (premium currency, id 7) prices are halved, rounded up, never below 1.
.method public static adjustPrice(II)I
    .locals 1

    const/4 v0, 0x7

    if-ne p1, v0, :cond_keep

    if-lez p0, :cond_keep

    add-int/lit8 p0, p0, 0x1

    div-int/lit8 p0, p0, 0x2

    :cond_keep
    return p0
.end method

# Mod: the Cash "skip" price of a mission goal. Goals that need other real
# players (visit/hire neighbors, work on neighbors' yards, Wi-Fi play) can no
# longer be done at all, so they can be skipped for 1 Cash. Everything else
# gets the normal half-price rule.
.method public static adjustObjectiveUnlockPrice(IIII)I
    .locals 1

    const/4 v0, 0x7

    if-ne p1, v0, :cond_keep

    if-lez p0, :cond_keep

    const/16 v0, 0x7b

    if-eq p2, v0, :cond_social

    const/16 v0, 0x76

    if-eq p2, v0, :cond_social

    const/16 v0, 0xa62

    if-eq p2, v0, :cond_social

    const/16 v0, 0xb45

    if-eq p2, v0, :cond_social

    const/16 v0, 0xb47

    if-eq p2, v0, :cond_social

    const/16 v0, 0x786

    if-eq p3, v0, :cond_social

    const/16 v0, 0x76

    if-eq p3, v0, :cond_social

    invoke-static {p0, p1}, Lcom/dchoc/compat/Compat;->adjustPrice(II)I

    move-result p0

    return p0

    :cond_social
    const/4 p0, 0x1

    :cond_keep
    return p0
.end method
