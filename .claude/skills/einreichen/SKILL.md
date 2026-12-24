---
name: einreichen
description: Reicht frisch gepostete Clips (TikTok, Instagram Reels, YouTube Shorts) bei der aktiven Kampagne auf Content Rewards ein (seit 19.12.2026: Freecash Road Trip). Nutzen direkt nach jedem Posten oder wenn ein geplanter Post live gegangen ist.
---

# Clips bei Content Rewards einreichen

Content Rewards (contentrewards.com) hat **keine öffentliche API** und die Auto-Einreichung ("auto-track")
ist für unser Konto serverseitig aus. Eingereicht wird deshalb im **eingebauten Browser der Claude-App auf
Kuwans PC** (`mcp__remote-devices__Claude_Browser__*`), wo Kuwan bei Content Rewards eingeloggt ist
(Nutzer `kuwank-ul4k`).

## Harte Regel: 30 Minuten
Ein Clip kann nur in den **ersten 30 Minuten nach dem Posten** eingereicht werden
(Content Rewards zeigt "You have 30 minutes to submit it", Server-Wert `maxAgeMinutes: 30`).
Danach ist er für die Kampagne verloren. Also direkt nach dem Posten einreichen, spätestens nach 25 Minuten.

## Voraussetzungen
- **Aktive Kampagne (seit 19.12.2026): Freecash Road Trip** ($3 pro 1.000 Views, TikTok/Reels/Shorts, bis ca. 24.12.)
  https://contentrewards.com/c/campaigns/cd7530ed-5e39-4d58-b418-75a8206ba4ae
  Regeln: `CAMPAIGN_RULES_FREECASH.md`. Nur Clips aus Freecash-Streams einreichen, nie TJR-Clips.
- Pausiert seit 19.12.2026 (out of budget): TJR $100,000 Clipping Campaign (Reach)
  https://contentrewards.com/c/campaigns/a2730f07-3202-4e24-8b92-9d7a34e29383
  Die API meldet dann "Campaign is not active".
- Verknüpfte Konten (Settings → Accounts): TikTok @rawpeakclipz ("WBK"), Instagram @rawpeakclipz,
  YouTube @rawpeakclipz ("RPC"). Nur Posts dieser Konten werden angenommen.

## Ablauf je Post (TikTok, Reel und Short einzeln einreichen)
1. Kampagnen-URL oben im eingebauten Browser öffnen.
2. Button **"Submit clip"** klicken. Kommt ein Popup "Join Reach's Discord": "Not now" → "Skip for now", dann erneut "Submit clip".
   Tipp: Neue Posts samt Links liefert auch `fetch('/api/submission/submissions/candidate-videos?campaignId=<Kampagnen-ID>')` im Seitenkontext (Feld `submitBy` = Frist).
3. Oben unter "New clips" zeigt der Dialog neue Videos der verknüpften Konten (letzte 30 Min).
   Das passende Video anklicken. Wird keins angezeigt: den öffentlichen Post-Link in **"Paste a link"** einfügen.
4. Warten, bis die drei Prüfungen grün sind: "Posted from one of your linked accounts",
   "Not already submitted to a campaign", "Posted within the last 30 minutes".
   Ist eine rot: nicht einreichen, Grund melden.
5. Haken bei "I've read the requirements …" setzen, dann **"Submit clip"**.
6. Kontrolle: https://contentrewards.com/c/submissions muss den Clip als "Pending" zeigen.
7. Ins Protokoll `/mnt/project-files/einreichungen/LOG.md` schreiben: Datum/Uhrzeit, Clip, Plattform, Link, Ergebnis.

## Freecash-Besonderheiten (19.12.2026)
- Pro Clip nur **eine** Plattform einreichen ("no submitting the same clip on multiple platforms"), Standard: TikTok.
- Ein "Before you submit"-Hinweis mit "Hold to confirm" kann vor dem Dialog kommen, wenn der Brief neu ist. Den darf Claude nicht halten: sofort Kuwan bitten, ihn zu bestätigen (gilt danach fürs Konto).

## Vorher kurz prüfen
- Freecash: Regeln in `CAMPAIGN_RULES_FREECASH.md` ("Freecash" in Caption/Text/Ton, keine Verdienst-Claims, keine Musik mit Rechten, nicht bei anderer Kampagne eingereicht).
- TJR (falls wieder aktiv): `CAMPAIGN_RULES.md`, Caption mit #TJR, keine fremden Logos.

## Wenn etwas nicht geht
- Login weg (Seite zeigt "Sign in"): Kuwan bitten, sich im eingebauten Browser neu einzuloggen. Kein Passwort selbst eingeben.
- Eingebauter Browser nicht erreichbar (PC aus / Claude-App zu): sofort melden, denn nach 30 Minuten ist die Einreichung nicht mehr möglich.
