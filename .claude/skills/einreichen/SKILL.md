---
name: einreichen
description: Reicht frisch gepostete Clips (TikTok, Instagram Reels, YouTube Shorts) bei der TJR-Kampagne auf Content Rewards ein. Nutzen direkt nach jedem Posten oder wenn ein geplanter Post live gegangen ist.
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

## Voraussetzungen (Stand 14.12.2026 erfüllt)
- Kampagne beigetreten: TJR $100,000 Clipping Campaign (Reach)
  https://contentrewards.com/c/campaigns/a2730f07-3202-4e24-8b92-9d7a34e29383
- Verknüpfte Konten (Settings → Accounts): TikTok @rawpeakclipz ("WBK"), Instagram @rawpeakclipz,
  YouTube @rawpeakclipz ("RPC"). Nur Posts dieser Konten werden angenommen.

## Ablauf je Post (TikTok, Reel und Short einzeln einreichen)
1. Kampagnen-URL oben im eingebauten Browser öffnen.
2. Button **"Submit clip"** klicken. Kommt ein Popup "Join Reach's Discord": "Not now" → "Skip for now", dann erneut "Submit clip".
   Tipp: Neue Posts samt Links liefert auch `fetch('/api/submission/submissions/candidate-videos?campaignId=a2730f07-3202-4e24-8b92-9d7a34e29383')` im Seitenkontext (Feld `submitBy` = Frist).
3. Oben unter "New clips" zeigt der Dialog neue Videos der verknüpften Konten (letzte 30 Min).
   Das passende Video anklicken. Wird keins angezeigt: den öffentlichen Post-Link in **"Paste a link"** einfügen.
4. Warten, bis die drei Prüfungen grün sind: "Posted from one of your linked accounts",
   "Not already submitted to a campaign", "Posted within the last 30 minutes".
   Ist eine rot: nicht einreichen, Grund melden.
5. Haken bei "I've read the requirements …" setzen, dann **"Submit clip"**.
6. Kontrolle: https://contentrewards.com/c/submissions muss den Clip als "Pending" zeigen.
7. Ins Protokoll `/mnt/project-files/einreichungen/LOG.md` schreiben: Datum/Uhrzeit, Clip, Plattform, Link, Ergebnis.

## Vorher kurz prüfen (CAMPAIGN_RULES.md)
Caption enthält #TJR, Clip zeigt TJR (prüft Kuwan vorab, nicht nachfragen), keine fremden Logos.

## Wenn etwas nicht geht
- Login weg (Seite zeigt "Sign in"): Kuwan bitten, sich im eingebauten Browser neu einzuloggen. Kein Passwort selbst eingeben.
- Eingebauter Browser nicht erreichbar (PC aus / Claude-App zu): sofort melden, denn nach 30 Minuten ist die Einreichung nicht mehr möglich.
