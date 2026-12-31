# Thumbnails und Cover (gelernt am 31.12.2026)

Lernlauf mit dem Skill „lernen“: 90 YouTube-Videos zu TikTok-, Reels- und Shorts-Covern, Frame-Wahl, Klickpsychologie und viralen Thumbnails, Bilderbögen aus 6 Videos, offizielle Hilfe- und API-Seiten. Rohstoff: K:/Lernen/thumbnails_cover/. Die daraus abgeleiteten Regeln stehen in data/thumbnail_regeln.md (Regeln 5, 6, 8, 11 geändert, 13–15 neu, Abschnitte G–K).

Wichtig: Fast alle Quellen behandeln YouTube-Langvideos, viele verkaufen Kurse oder Werkzeuge. Was für TikTok gilt, ist meist übertragen.


---

# Cover auf TikTok, Reels und Shorts: was die Plattformen sagen (Stand 31.12.2026)

Kernaussage: Im Haupt-Feed (For You, Reels-Feed, Shorts-Feed) startet das Video sofort. Dort zählt der **erste Frame bzw. die erste Sekunde**, nicht das Cover. Das Cover wirkt im **Profilraster, in der Suche und in Regalen** und entscheidet dort, ob jemand von außen einsteigt.

## 1. Wo das Cover gesehen wird
- **TikTok:** Das Cover ist laut TikTok das Vorschaubild „an Orten wie Profil oder Suchergebnisse“. Im For-You-Feed läuft das Video direkt. Quelle: TikTok Support, Artikel zur Cover-Auswahl (tiktok.com/support/faq_detail?id=7636670084584479253, ohne Datum, Inhalt nur per Suchauszug gelesen). *Anwendung:* Hook in Frame 1 legen. Das Cover ist fürs Profil und die Suche da. *Sicherheit:* belegt (Orte). Dass das Cover im Feed keine Rolle spielt, ist abgeleitet.
- **Instagram:** `cover_url` setzt laut Meta das Cover „für den Reels-Tab“. Mit `share_to_feed=true` erscheint das Reel auch im Feed bzw. Profilraster, dort mit Zuschnitt. Quelle: Meta, „IG User Media“ (developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media, API v27, ohne Datum). *Anwendung:* Immer `share_to_feed=true`, sonst fehlt das Reel im Raster. *Sicherheit:* belegt.
- **YouTube Shorts:** Der Shorts-Feed zeigt kein Thumbnail. Ein gewählter Frame erscheint laut YouTube-Hilfe in der Suche, auf Hashtag- und Audio-Seiten und auf der Kanalseite. Quelle: YouTube Help „Create YouTube Shorts“ (support.google.com/youtube/answer/10343433, ohne Datum) und Suchauszug derselben Hilfe. Drittquellen nennen zusätzlich Shorts-Regal und Startseite (vidIQ). *Anwendung:* Bei Shorts entscheidet der Einstieg. Das Thumbnail wirkt nur in Suche, Kanal und Regal. *Sicherheit:* belegt (Orte). Regal und Startseite sind unsicher.

## 2. Formate und sichere Zone
- **Instagram-Raster ist 3:4** (früher 1:1). Mosseri hat das im Januar 2025 angekündigt (Test seit August 2024) und begründet: Quadrate seien für 9:16-Videos „brutal“ zugeschnitten. Quelle: PetaPixel „Instagram Swaps Square Profile Grids for Rectangles“, 23.01.2025 (petapixel.com/2025/01/23/…). Bei einem 1080×1920-Cover bleibt der mittige Ausschnitt von etwa 1080×1440 sichtbar. **Wird das Reel im Feed geteilt, nimmt Meta laut API-Doku das mittige 1:1-Quadrat des Covers.** Cover-Datei: JPEG, höchstens 8 MB, sRGB, 9:16 empfohlen (Meta, s. o.). *Anwendung:* Gesicht und Text in die **mittlere quadratische Zone** (Bildhöhe etwa 28–72 %) legen. Dann passen 3:4 und 1:1. *Sicherheit:* 3:4 ist belegt, aber nur durch Presse, die Mosseri zitiert. 1:1 im Feed ist belegt (Meta).
- **TikTok-Raster:** Laut fast allen Drittquellen ein mittiger 3:4-Zuschnitt, eine Quelle nennt 1:1 (SocialRails). TikTok selbst gibt keine Zahl an. *Anwendung:* Dieselbe mittige Quadrat-Zone deckt beide Fälle ab. *Sicherheit:* unsicher.
- **Shorts:** Empfohlen sind 9:16 und 2160×3840 (mindestens 640 px Höhe), JPG/PNG, bis 50 MB. Quelle: YouTube Help „Add custom thumbnails“ (support.google.com/youtube/answer/72431, ohne Datum). Wie das Regal zuschneidet, ist offiziell nicht beschrieben. *Sicherheit:* Format belegt, Regal-Zuschnitt unsicher.
- **Abgleich mit unseren Regeln:** „Unten 20 % frei“ bleibt richtig, denn dort liegt die Feed-Oberfläche. Für das Raster gilt zusätzlich: **oben und unten je etwa 25 % sind unsicher.**

## 3. Cover per API oder Planungstool setzen
- **TikTok-API:** `post_info.video_cover_timestamp_ms` (int32, Millisekunden). Fehlt der Wert oder ist er ungültig, nimmt TikTok den ersten Frame. Ein eigenes Bild ist per Direct-Post-API nicht dokumentiert. Quelle: TikTok for Developers „Content Posting API – Direct Post“ (developers.tiktok.com/doc/content-posting-api-reference-direct-post). *Anwendung:* Den Zeitstempel unseres gewählten Standbilds übergeben. Das passt genau zu „Standbild aus dem Video“. *Sicherheit:* belegt.
- **Instagram-API:** `thumb_offset` (Millisekunden, Standard 0) oder `cover_url` (öffentliche JPEG-URL). Sind beide gesetzt, gewinnt `cover_url` (Meta, s. o.). *Anwendung:* `thumb_offset` reicht. `cover_url` nur verwenden, wenn Text aufs Bild soll. *Sicherheit:* belegt.
- **YouTube-API:** `thumbnails.set` gilt laut Doku ausdrücklich „auch für YouTube Shorts“. Erst aufrufen, wenn `processingStatus = succeeded` ist, sonst greift es eventuell nicht. Bei 403 fehlt die Berechtigung, bei 429 wurden zu viele Uploads gemacht. Quelle: Google Developers „Thumbnails: set“ (developers.google.com/youtube/v3/docs/thumbnails/set, ohne Datum). *Sicherheit:* belegt.
- **Shorts in der App und im Studio:** YouTube-Blog vom 24.07.2026, „Making thumbnails easier on YouTube“: Creator im Partnerprogramm können eigene Shorts-Thumbnails hochladen, am Desktop gibt es 3 Frame-Vorschläge, weitere Creator folgen (blog.youtube/news-and-events/making-thumbnails-easier-on-youtube/). Die Hilfe für die App beschreibt weiter nur die Frame-Wahl, auch nach dem Upload, und nur in der YouTube-App, nicht im Studio. Laut Hilfe ist dafür ein **verifizierter Kanal** nötig. *Sicherheit:* belegt, aber die Freischaltung hängt vom Konto ab.
- **Metricool:** Für TikTok, Reels und Shorts lässt sich jeweils ein Frame wählen oder ein Bild hochladen. Ein eigenes Bild auf TikTok braucht ein Business-Konto. Bei Shorts greift das Cover nur bei verifiziertem und freigeschaltetem Kanal, und Metricool kann das nicht prüfen. Quelle: Metricool Help „How to add a cover (thumbnail) to your posts“ (help.metricool.com/en/article/…-af6upv, „vor 2 Monaten aktualisiert“). *Sicherheit:* belegt (Herstellerangabe).
- **Buffer:** Bei TikTok und Instagram nur Frame-Wahl per Schieberegler (Standard 0 s), kein eigenes Bild. **Für YouTube Shorts gibt es kein eigenes Thumbnail.** Quelle: Buffer Support „Sharing videos through Buffer“ (support.buffer.com/article/616-…, ohne Datum). *Sicherheit:* belegt, die Seiten widersprechen sich aber leicht.

## 4. Empfehlungen der Plattformen und Test & Compare
- **Test & Compare gilt nicht für Shorts.** Laut Hilfe: „You cannot A/B test Shorts“. Bis zu 3 Titel oder Thumbnails, nur am Desktop. Der Gewinner wird nach **Anteil an der Wiedergabezeit** bestimmt, nicht nach Klickrate. Quelle: YouTube Help, Artikel zum A/B-Test von Titeln und Thumbnails (support.google.com/youtube/answer/13861714, ohne Datum). *Anwendung:* Cover-Varianten für Shorts lassen sich höchstens per Kanal-Vergleich bewerten. Bei unseren Long-Form-Videos könnte Test & Compare die Regeln aus den 90 Thumbnails prüfen. *Sicherheit:* belegt.
- **Dynamische Thumbnails** sind für Shorts ebenfalls ausgeschlossen (YouTube Help „Use dynamic thumbnails“, support.google.com/youtube/answer/18997321). *Sicherheit:* belegt (Suchauszug).
- **Ein Cover nachträglich ändern:** Instagram-Hilfe sagt, nach dem Upload nicht möglich. Laut Drittquellen kann man inzwischen den Zuschnitt im Raster anpassen. TikTok dokumentiert nur die Wahl vor dem Posten, Drittquellen nennen ein Bearbeitungsfenster von 7 Tagen. *Anwendung:* **Cover vor dem Posten festlegen** und keine spätere Korrektur einplanen. *Sicherheit:* unsicher.
- Konkrete Gestaltungstipps für Cover haben TikTok und Meta nicht offiziell veröffentlicht. Was man dazu findet, kommt von Tool-Anbietern wie CapCut, Planoly oder Kapwing. Das ist Meinung, keine Belegquelle.

---

# TikTok-Cover: was über die Grundregeln hinausgeht

Quelle: 15 Transkripte in `K:/Lernen/thumbnails_cover/1_tiktok_cover/`. Nur ein Video (#11) handelt wirklich von TikTok-Covern. Alle anderen behandeln YouTube-Thumbnails, deshalb gilt alles Folgende nur übertragen. Minuten stammen aus den Zeitmarken der Transkripte.

## Regeln (stärkste zuerst)

**1. Cover und erstes Bild zusammen planen (aber nicht gleich machen müssen).** Der Clip sollte mit einem Bild anfangen, das auch als Cover taugen würde. *Warum:* Im Feed läuft das Video sofort los, Bild 1 übernimmt dort also die Rolle des Covers. Das Cover selbst darf trotzdem ein stärkeres Bild aus einer späteren Stelle sein. In vidIQs Test mit 5 alten Videos gewann ein Anfangsbild, das nachträglich zum Cover gemacht wurde, nur 2-mal knapp (53,7 % zu 46,3 % und 51,4 % zu 48,7 %, der zweite Test lief noch). 3-mal verlor es deutlich. Ein zufälliges Anfangsbild ist also kein gutes Cover. Es wird erst eins, wenn man es so plant. *Quelle:* vidIQ, „The New Thumbnail Trick For More Views“, https://www.youtube.com/watch?v=XqrMMgQMUdk, ca. 1:00–6:30. *Anwendung:* Den Schnittpunkt so setzen, dass Bild 1 schon die Reaktion oder den Einsatz zeigt, nicht ein Einleitungssatz. Danach muss sofort etwas passieren. Text, den man nur aufs Cover legt, ist beim Abspielen weg.

**2. Ein unbearbeitetes Standbild genügt, wenn der Moment selbst stark ist.** Casual Geographic (über 1 Mio. Aufrufe pro Video) nimmt einfach Bilder aus dem Video. Einige seiner besten Videos haben Thumbnails ganz ohne Bearbeitung und ohne Text. Bei Moist Critical ist es ein Screenshot aus dem Video, und ein Bild aus einem Lokalnachrichten-Video kam auf über 3 Mio. Aufrufe. Zwischen lauten, überarbeiteten Bildern fällt das Schlichte und Ehrliche auf. *Quellen:* vidIQ Podcasts, „He Does Thumbnails WRONG…“, https://www.youtube.com/watch?v=KyRrgQ3xPNA, ca. 22:00–25:30; vidIQ, „9 YouTube Thumbnail Ideas…“, https://www.youtube.com/watch?v=45rN0lhiBlk, ca. 11:15; TDT, https://www.youtube.com/watch?v=lxIwWXqj85U, ca. 2:00–3:10 und 10:30. TDT ist eher Meinung als Beleg. *Anwendung:* Unser Vorgehen bestätigt sich. Die Arbeit liegt darin, den richtigen Moment zu wählen, nicht darin, das Bild zu bearbeiten. *Vorsicht:* Das sind Einzelfälle bekannter Kanäle, und auf YouTube hilft dort auch der Titel. Ein Beleg, dass das Schlichte immer reicht, ist es nicht.

**3. Das Cover muss ohne Titel neugierig machen.** Titel werden neben den Thumbnails immer kleiner, und die Augen überfliegen zuerst die Bilder. Im TikTok-Profilraster gibt es gar keinen Titel. Am meisten Klicks bringen Fragen oder Gefühle, nicht die bloße Passung zum Thema. Casual Geographic baut Bild, Bildtext und Titel so, dass mindestens zwei offene Fragen bleiben. Text auf dem Bild soll den Titel bzw. die Caption ergänzen, nicht wiederholen. *Quellen:* Aprilynne Alter, https://www.youtube.com/watch?v=KE4zqD0ONDI, ca. 2:00–3:30; KyRrgQ3xPNA ca. 24:20; Dan the creator, https://www.youtube.com/watch?v=xHWDOxcNKEs, ca. 17:20. Fünf Quellen sagen dasselbe. *Anwendung:* Vor der Bildwahl festlegen, welche Frage der Zuschauer haben soll. Die 0–4 Wörter stellen eine zweite Frage, nicht die Hook-Zeile noch einmal. Weil im Profil und in der Suche kein Titel daneben steht, muss das Thema trotzdem erkennbar bleiben: Neugier mit Thema, kein reines Rätsel.

**4. Den Bildraum ausnutzen, das Wichtige nah, nichts Ablenkendes.** MrBeast in echten Antworten: Das Interessante ist zu weit weg, die untere Hälfte bringt nichts, ungenutzter Rand ist verschenkt. Bei Aprilynne Alter lenken Störelemente vom Wesentlichen ab, und die Hauptfigur muss sich farblich abheben. *Quellen:* Braden Limb, „I Got Title & Thumbnail Advice from Mr. Beast“, https://www.youtube.com/watch?v=alOV2WVWvx4, ca. 2:00–5:10; KE4zqD0ONDI ca. 7:20–8:20. *Anwendung:* Unter mehreren Kandidaten das Bild nehmen, in dem Person und Objekt der Kamera am nächsten sind und der Hintergrund ruhig ist. Nur zuschneiden, wenn es scharf bleibt. Bilder mit Stangen, Leuten im Hintergrund oder Gegenlicht aussortieren. „Ausnutzen“ heißt bei TikTok: den mittleren 3:4-Ausschnitt füllen, den das Profilraster zeigt. Text gehört in eine ruhige, kontrastreiche Fläche des Bildes, sonst ist er ohne Effekte nicht lesbar.

**5. Das Gefühl muss zum Inhalt passen. Bewegung und Gefahr halten den Blick.** Ein beliebiges Lächeln reicht nicht. Der Ausdruck muss das Gefühl des Clips treffen. Plötzliche Bewegung, Beinahe-Unfälle oder jemand mitten im Sturz halten den Daumen an. Mehr als 2–3 solche Reize zugleich überfordern. *Quelle:* xHWDOxcNKEs, ca. 10:10–14:20 (Kursverkäufer, gesponsert, Aussagen ohne Daten). Vanessa Lau rät, zwischen sechs Grundgefühlen zu wechseln (https://www.youtube.com/watch?v=CSI5RwkePE4, ca. 3:00). *Anwendung:* Das Bild auf dem Höhepunkt der Bewegung oder Reaktion stoppen. Bewegungsunschärfe vermeiden, also bildweise suchen.

**6. Anders aussehen als das Umfeld. Trends altern.** Wenn 90 % gleich aussehen, fällt das Abweichende auf: ein leeres, ruhiges Bild oder ein dunkles, ernstes. Jeder Stil verliert an Wirkung, sobald ihn alle kopieren. Isaac rät, das Klischee der eigenen Nische nicht nachzumachen und sich Ideen aus anderen Nischen zu holen. *Quellen:* vidIQ, https://www.youtube.com/watch?v=Yv6RLQv889M, ca. 1:00–2:50 und 21:20; Isaac, https://www.youtube.com/watch?v=mI7cq4uHCZ4, ca. 6:15–7:20. *Anwendung:* Vor dem Posten die Covers der Nische ansehen und bewusst einen anderen Bildtyp wählen, zum Beispiel ein ruhiges Bild, wo alle anderen schreien.

**7. Klein und im Raster prüfen.** Den Entwurf auf etwa 10 % verkleinern, einer Person 2 Sekunden zeigen (Blitztest) und neben die eigenen früheren Covers stellen. Dabei sieht man, ob es zu dunkel ist oder dem letzten Cover zu sehr ähnelt. *Quellen:* CSI5RwkePE4 ca. 10:20; xHWDOxcNKEs ca. 17:40; Vanessa Lau, https://www.youtube.com/watch?v=AR1RjNQdpzc, ca. 9:10–10:10. *Anwendung:* Ein Skript legt das Cover zusammen mit den letzten 8 Covers als 3:4-Raster an. Das Cover verwerfen, wenn es dort nicht heraussticht oder dem Vorgänger gleicht.

**8. Text einheitlich halten, aber nicht verzieren.** Wenige fette, schlichte Schriften. Verspielte Schriften sind auf dem Handy unlesbar. Eine gleichbleibende Text-Optik macht den Account im Raster wiedererkennbar. Ein Gesicht reicht als Marke, ein Logo braucht es nicht. Isaac empfiehlt, den Stil etwa alle 5 Videos leicht zu variieren (Meinung). *Quellen:* CSI5RwkePE4 ca. 4:10–5:10; mI7cq4uHCZ4 ca. 1:30–2:30 und 7:50; alOV2WVWvx4 ca. 5:10–6:10. *Anwendung:* Eine feste Schrift und eine Akzentfarbe für das Reizwort.

**9. Fakten zu TikTok (unsicher).** Das Cover lässt sich nachträglich über „Beitrag bearbeiten → Cover bearbeiten“ ändern. Laut Video geht das nur bis 7 Tage nach Veröffentlichung, und manchmal wird die Auswahl nicht gespeichert. *Quelle:* Tongfix, https://www.youtube.com/watch?v=uvYAQueq6z8, ca. 1:00–3:00 (Kleinstkanal, 3 Aufrufe, nicht geprüft). *Anwendung:* Nach dem Posten das Profilraster prüfen und falsche Covers sofort korrigieren.

## Was den Vorgaben widerspricht (nicht übernehmen)
- Hintergrund entfernen, Umriss oder Leuchten um die Person, Hintergrund weichzeichnen: CSI5RwkePE4 ca. 3:30, AR1RjNQdpzc ca. 3:00–4:30, alOV2WVWvx4 ca. 2:00. Stattdessen ein Bild mit natürlich ruhigem Hintergrund wählen.
- Photoshop-Effekte, Licht-Overlays, Farbnachbearbeitung in Lightroom: mI7cq4uHCZ4 ca. 8:40–11:30.
- KI-Bilder: Nano-Banana-Workflow (https://www.youtube.com/watch?v=jOcztYdF0fc, gesamtes Video, Partnerlink), verzerrte Gesichter und gestellte KI-Szenen, die echt wirken sollen (Yv6RLQv889M ca. 13:30 und 18:30), „Blick in den Kopf“-Montagen (45rN0lhiBlk ca. 0:50).
- Fremde Oberflächen, Logos, Prominenten-Gesichter als Blickfang: Yv6RLQv889M ca. 9:00, xHWDOxcNKEs ca. 12:20, mI7cq4uHCZ4 ca. 4:10. Das verstößt gegen „keine Logos“, und Gesichter höchstens, wenn die Person im Clip vorkommt.
- Geteilte Bilder (vorher/nachher, Collagen, Raster) brauchen eine Montage und gehen mit einem einzelnen Standbild nicht. Der Kern lässt sich übernehmen: Der Gegensatz muss krass sein (45rN0lhiBlk ca. 9:50).

## Übersprungen bzw. kaum ergiebig
- #10 Grant Wisler: Comedy-Sketch ohne Ratschläge.
- #9 Timeworks: dynamische Thumbnails und KI-Funktionen von YouTube Studio, gilt nur für YouTube.
- #12 Zane Hoyer: KI-Workflow, widerspricht den Vorgaben.
- #4: Interview, relevant nur ca. 21:30–28:30.
- #8: überwiegend Algorithmus-Thesen.
- Bei #5 und #6 sind die meisten Formate gestaltete Grafiken für Langvideos.

## Einordnung
Kursverkäufer und Sponsoring: #14 (Kurs mit Rabatt, „Thumbnail = 50 % des Erfolgs“ ohne Beleg), #1 (1of10-Sponsoring, Accelerator), #12 (Partnerlink), vidIQ und TubeBuddy (eigene Werkzeuge). Belastbare Zahlen gibt es nur bei vidIQ: den A/B-Test in #2 (n = 5, klein) und die Ausreißer-Beispiele in #5 und #6 (ausgewählte Fälle, kein Test). Übertragen auf TikTok ist alles Annahme. Plattformwerte zum Profilraster (Aufrufzahl unten links, Zuschnitt) nennt keine Quelle. Sie müssen in der App geprüft werden.

---

# Reels-Cover (Instagram): was über die Vorgaben hinausgeht

Grundlage: 15 Transkripte in K:/Lernen/thumbnails_cover/2_reels_cover/. Zum Großteil Canva-Anleitungen und Klick-Hilfen, keine Messdaten. Kein Video belegt eine Klickrate mit Zahlen; "81 % besser" (Nr. 7) ist ein Werbetitel. Mehrere Kanäle verkaufen etwas: Vorlagen und Presets (2, 4, 6), Kurse (1, 7), dazu Sponsor 1of10 (7). Diese Aussagen sind deshalb schwächer gewichtet. Viele Regeln unten stützen sich trotzdem auf eine einzige Quelle. Das ist jeweils vermerkt, und am stärksten ist Regel 4, die mehrere Quellen bestätigen.

**Übersprungen, weil es nur um Bedienung geht:** 14 (OnePixel, reine Photoshop-Schritte), Canva-Klickpfade in 1, 2, 5, 6, 8, 11 sowie 9 und 10 (YouTube 16:9, nur die Tipps am Ende genutzt).

## Regeln

**1. Das Cover wird vor allem im Profil gesehen, kaum im Feed.**
- Warum: Im Reels-Feed startet sofort das Video. Das Standbild sieht man im Profilraster und im Reels-Tab.
- Quelle: 1 Jacqui Naunton, https://www.youtube.com/watch?v=HOKtAN5e4JA, ca. 2:00.
- Unsicher: Das sagt nur eine Quelle. 3 und 13 behaupten, das Cover erscheine vor dem Abspielen bzw. beim Scrollen, belegen es aber nicht.
- Anwendung: Das Cover gewinnt den Klick von Profilbesuchern. Die ersten 1–2 s des Clips (Hook) bleiben für den Feed wichtiger als das Cover.

**2. Vor dem Speichern die Rastervorschau prüfen und den Ausschnitt verschieben.**
- Warum: Im Dialog „Titelbild bearbeiten" gibt es einen Reiter „Profilraster". Dort kann man das Bild im Ausschnitt nach oben oder unten schieben und zoomen.
- Quelle: 1, ca. 2:30. 11 Tyler Symone, https://www.youtube.com/watch?v=504EJ6jPvU8, ca. 7:10. Beide zeigen es am Gerät.
- Anwendung: Bei jedem Upload kurz in den Reiter wechseln. Gesicht und Text müssen im Rasterausschnitt ganz zu sehen sein.

**3. Personen nicht an der Ausschnittkante abschneiden.**
- Warum: Ein Kopf, der gerade so aus der unteren Kante ragt, wirkt im kleinen Raster unbeholfen. Kopf und Schultern sollen ganz drin sein.
- Quelle: 1, ca. 7:10.
- Anwendung: Den Frame so wählen, dass der Kopf im mittleren Bilddrittel sitzt und nicht am oberen oder unteren Rand.

**4. Text groß, wenige Wörter, in die Mitte.**
- Warum: Im Raster ist das Bild daumengroß, kleiner Text ist dort unlesbar.
- Quellen, von mehreren bestätigt: 1 ca. 8:00; 8 Miracamp, https://www.youtube.com/watch?v=6P7yfM6sEzo, ca. 3:00 („kurz, mittig, lesbar"); 9 Philip Lemoine, https://www.youtube.com/watch?v=UEnVbNrlhKM, ca. 5:10 („höchstens 2–3 Wörter").
- Anwendung: Das passt zur Vorgabe von 0–4 Wörtern, eher 2–3. Schriftgröße so wählen, dass das Wort im Raster bei etwa 1/3 Bildschirmbreite noch lesbar ist.

**5. Covertext ergänzt das Bild, statt es zu beschreiben.**
- Warum: Ein Wort mit Gefühl oder Eigenschaft wirkt stärker als eine Wiederholung dessen, was ohnehin zu sehen ist oder im Titel steht.
- Quellen: 9 ca. 4:50; 10 Rob the Maritimer, https://www.youtube.com/watch?v=V7Ki4rWMWLk, ca. 6:50. Beides YouTube-Videos. Im Instagram-Raster stehen weder Titel noch Caption neben dem Bild. Das Cover muss dort also allein verständlich sein, die Begründung „Bild und Titel werden zusammen gelesen" gilt dort nicht.
- Anwendung: Das Reizwort oder die Zahl, die den Moment auflädt. Auf TikTok und Shorts nicht die Caption wiederholen.

**6. Frame ohne Unordnung, Hauptfigur hebt sich farblich ab.**
- Warum: Alles im Bild, das nicht mitwirkt, lenkt ab. Ein Beispiel: braunes Hemd vor braunem Holztisch geht im Bild unter.
- Quellen: 7 Aprilynne Alter, https://www.youtube.com/watch?v=KE4zqD0ONDI, ca. 7:30–8:10; 9 ca. 4:07.
- Anwendung: Retusche ist nicht erlaubt, nur das schlichte Text-Overlay aus der Vorgabe. Das Problem also bei der Frame-Wahl lösen. Einen Moment nehmen, in dem der Hintergrund ruhig ist und die Person sich in Farbe oder Helligkeit klar abhebt.

**7. Das Cover muss allein eine Frage oder ein Gefühl auslösen.**
- Warum: Titel werden auf den Oberflächen immer kleiner und nur bewusst gelesen. Das Bild trägt die Neugier allein. Bei der Ideenfindung also erst fragen „was soll man sich fragen oder fühlen?", dann „was zeige ich?".
- Quelle: 7, ca. 2:00–3:30. Die Begründung mit dem Titel stammt von YouTube. Im Profilraster fehlt der Titel ganz, dort gilt die Regel also erst recht. Erfahrene Einzelmeinung mit Sponsor.
- Anwendung: Unter mehreren Frames den nehmen, bei dem man fragt „was passiert hier gleich?".

**8. Textvarianten bewusst durchspielen.**
- Warum: Laut Quelle 7 die günstigste Verbesserung. Gemeint ist: zu jedem Covertext 5 Minuten lang Alternativen suchen.
- Quelle: 7, ca. 8:40.
- Unsicher: Für Reels-Cover gibt es in den Quellen keinen A/B-Test.
- Anwendung: Immer 2–3 Textvarianten erzeugen und die beste wählen.

**9. Nachbarn im Raster abwechseln.**
- Warum: Zwei gleichfarbige Cover oder zweimal dieselbe Person nebeneinander wirken eintönig.
- Quelle: 6 Melanie Grey, https://www.youtube.com/watch?v=RoTjAyzoMmw, ca. 4:00. Ästhetische Meinung einer Vorlagenverkäuferin, keine Klickdaten.
- Anwendung: Niedrige Priorität. Bei der Frame-Wahl kurz auf das zuletzt gepostete Cover schauen.

**10. Planungswerkzeuge können das Cover mitliefern.**
- Was: Meta Business Suite und Hootsuite bieten beim Reel „Frame wählen" oder „eigenes Bild hochladen".
- Quellen: 15 Three Step Guide, https://www.youtube.com/watch?v=s_x3HrwDOXw, ca. 1:00; 13 Guides With Garry, https://www.youtube.com/watch?v=jjlwaqugrIA, ca. 1:20.
- Anwendung: Das Standbild als eigenes Bild hochladen statt den Frame-Regler zu nutzen. Dann ist das Cover pixelgenau gleich wie im eigenen Ablauf.
- Unsicher: Ob man dort den Rasterausschnitt aus Regel 2 auch verschieben kann, zeigt keine Quelle. Darum das Bild so anlegen, dass die Mitte ohne Verschieben passt.

## Abweichungen von den Vorgaben

- **Cover nachträglich änderbar:** 4 Ivory Mix (https://www.youtube.com/watch?v=u9rgKXLbLoQ, ca. 2:00) und 12 WebPro (https://www.youtube.com/watch?v=wubH0JoPU2E, ca. 2:00, 2025) zeigen es: am alten Reel über ⋯ → Verwalten → Bearbeiten → Cover bearbeiten, inklusive Upload aus der Galerie. Das widerspricht „nachträglich kaum änderbar". Am eigenen Konto prüfen, die Funktion kann sich je nach Version und Kontotyp unterscheiden. Wenn es geht, ist das eine Korrektur der Vorgabe und kein Gestaltungstipp. Trotzdem gleich beim Posten richtig wählen.
- **Gestaltete Marken-Cover (nicht übernehmen):** Die meisten Quellen (1, 2, 4, 6, 8, 11) empfehlen Cover mit abgedunkeltem Hintergrund, Logo, Schrifteffekten wie Neon oder Lift, Freistellen und Umriss (10, 11). Das widerspricht den Vorgaben: Standbild, keine Effekte, keine Logos, kein Freistellen. Ihr Ziel ist ein einheitlich aussehendes Profil, nicht die Klickrate. Belege fehlen.
- **1:1-Mitte:** Die älteren Quellen (bis 2024) richten alles auf ein mittiges Quadrat aus. Laut Vorgabe ist das Raster heute 3:4. Kein echter Widerspruch: Wer die Inhalte ins mittlere Quadrat legt, ist auch für 3:4 und die 1:1-Feedvorschau sicher.
- Export: 5 empfiehlt JPG mit Qualität 100, 2 und 4 PNG. Unwichtig, beides geht.

---

# YouTube-Shorts-Thumbnails – was über die Vorgaben hinausgeht

Quelle: 15 Transkripte in K:/Lernen/thumbnails_cover/3_shorts_thumbnail/. Nur 7 davon behandeln Shorts (04, 05, 07, 09, 12, 13, 14). Belege sind fast nur Eigenangaben von Tool- und Kursanbietern (vidIQ, TubeBuddy, Alex Christian). Es gibt kein Vorher/Nachher speziell für Shorts.

## Regeln

**1. Erst die Traffic-Quelle prüfen, dann Aufwand ins Cover stecken**
- *Was:* In YouTube Analytics je Short nachsehen, welcher Anteil der Aufrufe *nicht* aus dem Shorts-Feed kommt (Suche, Suchfunktionen/Browse, „Extern" = meist Google).
- *Warum:* Nur dort sieht jemand das Cover, bevor er klickt. Drei Kanäle nennen eigene Zahlen: vidIQ hat ca. 75 % der Shorts-Aufrufe aus der Suche, TubeBuddy weniger als 10 % aus dem Feed, und Alex Christian hatte einen Short mit 85 Mio. Aufrufen, davon 82 % aus Browse.
- *Vorsicht:* Das sind Tutorial-Kanäle, deren Zuschauer gezielt suchen. Bei Unterhaltungsclips dürfte der Feed stark überwiegen. Alex verkauft einen „Shorts Blueprint" und schreibt den Erfolg allein dem Cover zu, ohne Gegenprobe.
- *Quellen:* vidIQ „How to Add Custom Thumbnails to YouTube Shorts [2026]" https://www.youtube.com/watch?v=mgqkfDBT7gU (~2:00); TubeBuddy „YouTube Finally Adds Thumbnail Options…" https://www.youtube.com/watch?v=6j6iv9pVR0M (~1:10); Alex Christian „How to Add Custom Thumbnails on YouTube Shorts (2026)" https://www.youtube.com/watch?v=l187yRhYurc (~0:00)
- *Vorsicht 2:* Auf der Mobil-Shelf (Teil von Browse) läuft teils eine Videovorschau statt des Covers. Und Such-Traffic wächst oft erst nach Wochen.
- *Anwendung:* Nach 28 Tagen pro Kanal den Anteil ohne Feed notieren. Liegt er bei etwa 15–20 % oder mehr, gehört die Coverwahl fest in den Ablauf. Liegt er darunter, reicht ein ordentliches Standbild. Die Schwelle ist meine eigene Schätzung und wird in den Quellen nicht genannt.

**2. Im Feed ist der Anfang das Cover**
- *Was:* Im Shorts-Feed und auf der Mobil-Shelf läuft eine Videovorschau statt des Covers. Die ersten Sekunden übernehmen also die Rolle des Thumbnails.
- *Warum:* Laut TubeBuddy soll schon der erste Frame ohne Text zeigen, worum es geht („First-Frame-Prinzip", Beispiele Dude Perfect und MrBeast). Laut Drost Video zählen die ersten Sekunden für die Vorschau.
- *Quellen:* TubeBuddy „How to Add Thumbnail to YouTube Shorts (TWO METHODS)" https://www.youtube.com/watch?v=WVYFr8BjKoA (~1:00); Drost Video „Get More Views on Your YouTube Shorts…" https://www.youtube.com/watch?v=Y7RMTY1od10 (~2:50)
- *Anwendung:* Den Cover-Moment möglichst in den ersten 1–2 s kurz anteasern, ohne die Pointe vorwegzunehmen. Dann wirken Feed-Vorschau und Such-Cover gleich, und das passt zu „eine Idee in 1 s".

**3. Den Frame aktiv wählen, nie die Automatik nehmen**
- *Was:* In der Mobil-App über das Stift-Symbol den Regler gezielt auf den Frame schieben. Wer einfach „Fertig" tippt, bekommt einen automatisch gewählten Frame, auch wenn der richtige gerade angezeigt wird.
- *Warum:* Die Automatik-Frames sehen laut zwei Quellen schlecht aus. Am Desktop bietet die Frame-Wahl nur 3 Vorschläge, in der App ist jeder Frame wählbar, dazu Text und Emojis.
- *Quellen:* Studio Hacks „The YouTube Shorts Thumbnail Problem…" https://www.youtube.com/watch?v=jMsQ41dVGls (~2:20–3:10); vidIQ 2026 (s. o., ~0:30)
- *Anwendung:* Für Partnerkanäle den gewählten Frame in voller Auflösung aus dem Clip exportieren und am Desktop als eigenes Thumbnail hochladen. So bleibt es ein Standbild aus dem Video, aber der Frame ist exakt. Ohne Upload-Recht: Frame in der App per Regler wählen. Die 0–4 Wörter gehen auch über das Textwerkzeug der App.

**4. Cover nachträglich tauschen, aber nur bei lebenden Shorts und mit Messung**
- *Was:* Seit 2024 lässt sich das Shorts-Cover nach dem Upload in der App ändern. Die Videos von 2023 (04, 12) sagen noch „nur einmal möglich", das ist veraltet.
- *Warum:* Ein neues Cover hilft fast nur, wenn das Video noch Reichweite hat. Bei Dexxter Clark stiegen nach einem Tausch die Aufrufe 24 h lang, dann sank die Wiedergabequote von 19 % auf 10 %, und die Aufrufe fielen wieder. Der Beleg stammt aus einem Langvideo und ist nur ein Einzelfall.
- *Quellen:* TubeBuddy 2024 (s. o., ~0:40); Alex Christian (s. o., ~4:05); Dexxter Clark „Does changing YouTube video title or thumbnail affect views?" https://www.youtube.com/watch?v=3IOaZI2zGHI (~1:00)
- *Anwendung:* Nur Shorts mit spürbarem Traffic aus Suche oder Browse neu bebildern. 48 h vorher und nachher Aufrufe und Wiedergabequote vergleichen und notieren. Fällt die Quote, passt das Cover nicht zum Inhalt, also zurücktauschen.

**5. Mittig komponieren, auch für den 4:5-Ausschnitt**
- *Was:* YouTube schneidet Vorschaubilder je nach Fläche zu, auf Startseite und Abos zum Beispiel auf 4:5.
- *Quelle:* Drost Video zitiert eine YouTube-Hilfeseite (~3:30). *Unsicher:* Der Stand ist von 2022, die aktuelle Fläche wird nicht belegt.
- *Anwendung:* Ein mittiger 4:5-Ausschnitt aus 9:16 schneidet oben und unten je etwa 15 % ab. Zusammen mit „unten 20 % frei" bleibt als sichere Zone das Band von 15 % bis 80 % der Höhe, gemessen von oben. Gesicht, Objekt und Text gehören dorthin.

## Testidee (kein Beleg)
- **Ein-Wort-Etikett:** Laut Alex Christian (~1:00) zeigen die erfolgreichsten Covers eines Shorts-Kanals ein einzelnes rotes Wort wie „disaster", „karma" oder „nightmare". Das passt zu 0–4 Wörtern und taugt als Testidee. Es ist aber nur ein Kanal, ohne Zahlen.

## Widerspricht den Vorgaben – nicht übernehmen
- **Gestaltetes Bild als letzte 1–2 Frames einschmuggeln, mit KI (Nano Banana), weichgezeichnetem Hintergrund und mehr Sättigung** (Alex Christian ~1:00–3:30; ähnlich TubeBuddy 04 und vidIQ 12): Das verstößt gegen „keine Effekte, keine KI". Für Partnerkanäle ist er außerdem überflüssig, weil sie seit Juli 2026 eigene Bilder hochladen können. Alex' Video ist von Nov. 2025. Laut vidIQ und TubeBuddy funktioniert das Wegschneiden der Frames nicht mehr, sobald ein App-Sound im Short ist.
- **Logos und Plattform-Icons** (Think Media 06, Dan the creator 02) widersprechen „keine Logos". **Freistellen** (Think Media 06) und **Photoshop-Effekte** (Isaac 03) widersprechen „kein Freistellen, keine Effekte".
- **„Eigenes Foto statt Standbild aus dem Video"** (TubeBuddy 08, ~1:30) widerspricht der Standbild-Vorgabe.
- **Externe Tools (vidIQ/TubeBuddy-Erweiterung)** für Shorts-Covers: Laut Drost Video wirkten sie 2022 nur in der Google-Suche. Das ist veraltet und für heute unklar.

## Themenfremd bzw. nur Langvideo (übersprungen)
01 Aprilynne Alter (TV-Ansicht, 50-%-Test, Referenzen; Programm- und Sponsorwerbung), 02 Dan the creator (Neugier-Lücke, 2-s-Blitztest; verkauft einen Kurs), 03 Isaac (Photoshop), 06 Think Media (16:9 in 3 Minuten), 08 TubeBuddy (11 allgemeine Tipps), 10 vidIQ (A/B-Tests: viele Impressionen nötig, gilt nicht für Shorts), 15 Think Media (A/B-Test mit Werbetool, Klickrate 4,17 → 6,07 %, Langvideo). 11 Dexxter Clark ist ebenfalls ein Langvideo und nur als Einzelbeleg in Regel 4 verwendet. Allgemein brauchbar daraus: Das Cover muss halten, was es zeigt (08, 15), und ein 2-s-Blitztest bei kleiner Ansicht (02). Beides deckt sich mit den bestehenden Regeln.

---

# Frame-Auswahl & Cover-Aufbereitung – was über die bestehenden Regeln hinausgeht

Quelle: 15 Transkripte in `K:/Lernen/thumbnails_cover/4_frame_auswahl/`. Fast alles bezieht sich auf YouTube-Querformat; die Übertragung auf 9:16 ist meine Ableitung und steht jeweils dabei.

## Regeln

1. **Den Frame danach wählen, was er im Zuschauer auslöst, nicht danach, wie gut er das Thema zeigt.** Grund: Fragen und Gefühle bringen mehr Klicks als bloße Relevanz. Quellen: Aprilynne Alter, „give me 9 minutes…“ (youtube.com/watch?v=KE4zqD0ONDI, ca. 2:30–3:40) und Dan the creator, „The Thumbnail Trick…“ (youtube.com/watch?v=xHWDOxcNKEs, ca. 1:02–2:02, zitiert Paddy Galloway: 80–90 % Psychologie, 10–20 % Design). Beide verkaufen Kurse, und es ist Erfahrung, keine Messung. Anwendung: Vor der Laplace-Auswahl je Clip festlegen, welche Frage oder welches Gefühl das Cover auslösen soll (z. B. „Was passiert gleich?“), und im ±0,5-s-Fenster den Frame nehmen, der das am stärksten zeigt.

2. **Den Moment kurz vor der Auflösung nehmen, nicht die Auflösung selbst.** Grund: Die Neugier-Lücke schließt sich erst, wenn man klickt (Dan, ca. 4:06–5:07). TubeBuddy nennt als häufiges Muster den Standbild-Moment „mitten in der Aktion“ (MrBeast mit ausgestrecktem Arm). Quelle: „killer youtube thumbnail templates“ (youtube.com/watch?v=phP8igqHfmA, ca. 2:02). Dan nennt außerdem Bewegung, Gefahr und „jemand mitten im Fall“ als starke Blickfänger (ca. 13:15). Isaac rät, das Ergebnis zu verwischen (youtube.com/watch?v=mI7cq4uHCZ4, ca. 4:05). Das ist ein Effekt und widerspricht den Vorgaben. Anwendung: Das Fenster eher vor den Höhepunkt legen (z. B. −0,5 bis 0 s), wenn der Clip auf eine Auflösung hinausläuft.

3. **50-%-Test: Die obere Hälfte muss allein verständlich sein.** Grund: Auf der YouTube-TV-Oberfläche ist zuerst nur der obere Teil sichtbar (Aprilynne, ca. 0:32–1:30). Für 9:16 übertragen: Unten verdecken Caption und Bedienelemente das Bild. Anwendung: Den Bildausschnitt so legen, dass Gesicht, Reaktion und Einsatz in den oberen 50–60 % liegen. Prüfen, indem man die untere Hälfte abdeckt: Versteht man noch, worum es geht? Das gilt für den ersten Frame im Feed, aber unterhalb der Tab- und Statusleiste. Für das Cover im Profil-Grid gilt etwas anderes: Instagram und TikTok zeigen dort einen mittigen Ausschnitt von etwa 3:4. Das ist ein Hinweis von Gemini, nicht aus den Transkripten, aber plausibel. Gesicht und Text deshalb in die mittlere 3:4-Fläche setzen, nicht ganz an den oberen Rand.

4. **Unordnung vermeiden, die Hauptfigur muss sofort auffallen.** Grund: Alles, was nicht hilft, lenkt ab (Aprilynne, ca. 7:10–8:40). Sie retuschiert Störendes weg und färbt Kleidung um. Beides sind Eingriffe, die nach den Vorgaben nicht erlaubt sind. Anwendung ohne Effekte: Bei gleich scharfen Kandidaten den Frame mit dem ruhigsten Hintergrund nehmen und den 9:16-Ausschnitt enger auf die Hauptfigur legen. Höchstens 2–3 Blickfänger pro Cover, z. B. Gesicht + Einsatz (Dan, ca. 14:16).

5. **Kontrast gegen die dunkle Oberfläche, nichts Unterbelichtetes.** Grund: In Dans Umfrage schauen ¾ seiner Zuschauer im Dark Mode (ca. 9:13; das ist eine Umfrage im eigenen Kanal). Der Feed ist dunkel, Profil-Grid und Suche sind oft hell. Das Cover muss auf beidem gut aussehen. Anwendung: Sehr dunkle Kandidaten aussortieren. Eine dezente, globale Korrektur ist in Ordnung: etwas Helligkeit, Kontrast und Sättigung, leicht schärfen (Think Media, „How to Make a YouTube Thumbnail in 5 Minutes“, youtube.com/watch?v=lXhGEv3PUnE, ca. 3:03, Begründung: wird klein sonst schlecht erkannt; MidnightMan, youtube.com/watch?v=4p-xY7hWn90, ca. 12:13–13:14 und 18:19). Grenze: „nicht unnatürlich aussehen lassen“, Haut darf nicht gelb, grün oder rot werden (MidnightMan, ca. 13:14–14:15). Unscharfe Hintergründe und Leuchtränder (MidnightMan, Think Media, Matt Loui) sind Effekte und gegen die Vorgaben.

6. **Den Frame aus der Originaldatei in voller Auflösung holen.** Grund: Unscharfe oder kleine Elemente wirken billig (MidnightMan, ca. 17:19). Wer mit 60 fps filmt, hat mehr Kandidaten (Think Media, ca. 0:00–1:00). Anwendung: Nicht aus der Vorschau oder per Screenshot exportieren, sondern direkt aus der Quelle mit nativer Bildrate. Die Laplace-Auswahl läuft über alle Frames im Fenster.

7. **Erster Frame im Feed: schon in Bewegung, Thema sofort klar.** Grund: Kallaway (youtube.com/watch?v=LmXpbP7dD48, ca. 9:09–11:12) hält visuelle Hooks für deutlich stärker als gesprochene. Er rät zu 3–5 großen Wörtern ab dem ersten Bild, die das Thema klar benennen, damit Zuschauer selbst entscheiden, ob es sie interessiert. Und er rät zu „gerade genug Bewegung“: Ein Standbild langweilt, Chaos überfordert. Für Kurzvideos setzt er etwa 4 Sekunden an, bis sich der erste Nutzen zeigen muss (ca. 13:15). Das sind Meinung und Erfahrung eines Kursverkäufers, keine Daten. Anwendung: Das Video nicht mit einem eingefügten stehenden Cover-Bild beginnen. Matt Loui rät in CapCut ausdrücklich, „Videocover am Anfang hinzufügen“ abzuschalten (youtube.com/watch?v=w138ZWwH5r4, ca. 9:12). Stattdessen ein laufender Frame direkt vor oder am Moment, der Text ist ab Frame 0 sichtbar. Die Wörter so wählen, dass sie nicht missverstanden werden können (Kallaway, ca. 10:10). Der erste Frame läuft im Feed, das Cover steht im Grid. Das sind zwei getrennte Dinge: Kallaways 3–5 Wörter gelten für den Video-Hook, Regel 9 (0–2 Wörter) gilt für das Cover.

8. **Text ist ein zweiter Hook, keine Wiederholung von Titel oder Caption.** Das sagen mehrere Quellen übereinstimmend: Rob the Maritimer (youtube.com/watch?v=V7Ki4rWMWLk, ca. 6:09), Virginia Kerr (youtube.com/watch?v=wqJGWQTKXcQ, ca. 3:01), TubeBuddy (ca. 2:02, Veritasium: Titel erklärt, Thumbnail sagt „This Feels Illegal“) und Matt Loui (ca. 1:00). Anwendung: Die Caption erklärt, das Cover-Wort weckt das Gefühl oder die Frage. Ein Schlüsselwort darf gelb sein, das passt zur bestehenden Weiß/Gelb-Regel. Einschränkung: Im Profil-Grid sieht man die Caption nicht. Ein rein rätselhaftes Wort hat dort keinen Zusammenhang mehr, das Bild selbst muss das Thema zeigen.

9. **Im Zweifel weniger oder gar kein Text.** Am besten belegt: TubeBuddy hat 630 Thumbnails von 105 großen Kanälen ausgewertet (ca. 0:00–1:01). Etwa die Hälfte hat kein einziges Wort, etwa ¾ haben höchstens 3 Wörter. Lifestyle, Food und Entertainment nutzen fast nie Text, Business und Bildung fast immer. Einschränkung: Es geht um YouTube-Thumbnails und die Studie kommt von einem Tool-Anbieter. Anwendung: Bei Entertainment- und Reaktionsclips standardmäßig 0–2 Wörter. Text nur, wenn das Bild die Frage nicht allein aufwirft. Wenn eine Zahl den Einsatz zeigt, ist die Zahl mit Einheit das größte Textelement und es kommt nichts weiter dazu (TubeBuddy, ca. 5:06).

10. **Lesbarkeit: eine Schrift, die man auf hellem und dunklem Grund lesen kann, weg vom rechten Rand.** Grund: Ein Schlagschatten hält Text auf gemischtem Hintergrund lesbar (Rob, ca. 6:09). Isaac dunkelt den Bereich hinter dem Text weich ab (ca. 10:22). Das ist ein lokaler Eingriff und ein Grenzfall zu den Vorgaben. Rechts unten liegen bei YouTube Overlays (Virginia, ca. 3:01; Rob, ca. 6:09). Übertragung auf 9:16 (meine Ableitung): Bei TikTok und Reels liegt rechts die Icon-Spalte. Anwendung: Zur schwarzen Kontur einen weichen schwarzen Schatten geben. Text nicht in das rechte Sechstel setzen. Den Text oben auf eine ruhige Bildfläche legen.

11. **Klein- und 2-Sekunden-Test vor dem Posten.** Grund: Was man klein nicht erkennt, funktioniert im Feed nicht (Dan, ca. 16:19–17:19; Isaac, ca. 11:25, nutzt thumbsup.tv). Anwendung: Das Cover automatisch auf etwa 130 px Breite (3er-Grid am Handy) im 3:4-Ausschnitt verkleinern und prüfen, ob das Gesicht oder Objekt und der Text noch erkennbar sind. Jemandem 2 Sekunden lang zeigen und fragen, was er gesehen hat.

12. **Gesichtsausdruck passend zur Emotion des Clips, nicht übertrieben.** Ein generisches Lächeln reicht nicht (Dan, ca. 10:13). Bei Virginia liefen übertrieben genervte Gesichter schlecht (ca. 1:00–2:01, Erfahrung aus ihrem eigenen Kanal). Anwendung: Im Fenster den Ausdruck wählen, der zur Clip-Emotion passt, nicht einfach den extremsten.

13. **Textvarianten testen.** Aprilynne (ca. 8:40) und Matt Loui (ca. 2:02, YouTube „Test & Compare“) raten dazu. Unsicher ist, ob es dieses Testwerkzeug für Shorts und Cover auf TikTok gibt. Anwendung: Allenfalls grob über viele Posts beobachten – Thema und Hook wirken viel stärker als ein Cover-Wort, Einzelvergleiche sind kaum aussagekräftig.

## Technische Ergänzungen (aus der Gemini-Prüfung, nicht aus den Transkripten)
- Die Laplace-Varianz nur in der Region von Gesicht oder Motiv messen. Sonst gewinnen unruhige Hintergründe und Bildrauschen, was Regel 4 widerspricht.
- Zusätzlich zu Blinzel-Frames auch Sprech-Zwischenframes (halb offener Mund) aussortieren.
- Videos vom Handy sind oft HDR. Beim Export des Frames nach SDR umrechnen (Tone-Mapping), sonst sieht das Cover grau und ausgewaschen aus.
- YouTube Shorts: Das Cover wird im Wesentlichen über die Frame-Auswahl in der App bestimmt. Ob dort eigener Cover-Text möglich ist, ist unsicher, vor dem Einsatz prüfen.

## Übersprungen bzw. widerspricht den Vorgaben
- Reine Bedienung oder Werbung: 02 (Werbung für ein KI-Thumbnail-Tool, KI-Gesichter → widerspricht den Vorgaben), 06 und 09 (Upload-Anleitung), 11, 14, 15 (CapCut-Klickwege, bis auf den Cover-Hinweis in Regel 7), große Teile von 03, 08 und 12 (Klickwege in Canva und Photopea).
- Gegen die Vorgaben, daher nicht empfohlen: Freistellen bzw. Hintergrund entfernen (03, 04, 08, 12, 15), Hintergrund unscharf machen, Leuchtrand und Kontur um die Person (08, 12, 15), KI-Hautretusche (08), Verwischen, Verzerren und Glow in Photoshop (01), Retusche und Umfärben (07). Pfeile oder Kreise (TubeBuddy, Design 4) sind eine zusätzliche Grafik und von den Vorgaben nicht gedeckt. Wenn überhaupt, nur als bewusster Test.
- Mit Vorsicht zu lesen: Fast alle Videos haben Sponsoren oder verkaufen Kurse (Kallaway, Dan, Aprilynne, Think Media/Canva, TubeBuddy). „81 % besser“ (Aprilynne) und „Thumbnails machen 50 % des Erfolgs aus“ (Dan) sind unbelegt.

---

# 5 Klickpsychologie, Fehler, Testen (15 Transkripte)

Nummern = Datei/liste.json. Zeiten sind ungefähre Minuten. Nur, was über die vorhandenen Regeln hinausgeht oder ihnen widerspricht.

## A. Testen (am besten belegt)
1. **YouTube „Test & Compare“ wertet den Anteil an der Wiedergabezeit aus, nicht die CTR.** Bis zu 3 Varianten. Ein reißerisches Cover kann die Klicks gewinnen und den Test trotzdem verlieren, wenn die Leute nicht dranbleiben. Quellen: Nick Nimmin (#3, youtu.be/-zP7SOk032s, ca. 2:00), vidIQ (#9, youtu.be/XY3MFjPVvwc, ca. 3:30). *Anwendung:* Bei YouTube-Langvideos zählt das Cover, das zum Inhalt passt, nicht das lauteste.
2. **Zum Start ganz verschiedene Ideen testen, kleine Änderungen erst später.** Gegen eine Farbänderung entscheidet der Test meist nichts („inconclusive“). vidIQ fand bei 9 von 10 Tests fast gleiche Werte. Nimmin (#3, ca. 3:40), vidIQ-Podcast (#2, youtu.be/-rBAZR6_-a8, ca. 0:50). *Anwendung:* Zwei verschiedene Standbilder (z. B. Moment davor gegen Reaktion) testen, nicht dasselbe Bild mit anderem Text.
3. **Die schwächere Variante kostet echte Klicks.** Wer sie gesehen und nicht geklickt hat, bekommt das Video nicht automatisch mit dem Gewinner-Cover noch einmal gezeigt. Laut vidIQ (#2, ca. 1:30, Aussage eines YouTube-Mitarbeiters) testet man nur mit zwei Covern, die man beide veröffentlichen würde.
4. **Frühe Ergebnisse sind verzerrt.** In den ersten Tagen sehen vor allem Stammzuschauer das Video, und bei ihnen gewinnt oft das Cover mit dem bekannten Gesicht. Kalte Zuschauer reagieren anders (#2, ca. 3:30). Rough Take (#14, youtu.be/kA4Biul9BY0, ca. 9:00): Das schwächere Cover wird überwiegend von Fans geklickt, die lange schauen. Das ist allerdings nur eine Überlegung: Gewertet wird die gesamte Wiedergabezeit, also Klicks mal Sehdauer, und weniger Klicks drücken sie. Ein Testsieger ist trotzdem ein Hinweis und kein Beweis. Kleine Kanäle haben oft zu wenige Impressionen für ein klares Ergebnis (#2, ca. 2:30). Tests liefen bei vidIQ 2 Stunden bis 2,5 Tage (#9, ca. 3:00). Bei kleinen Kanälen dauern sie länger. Website Learners (#12) nennt einige Tage bis zwei Wochen.
5. **Belegte Einzelergebnisse von vidIQ (#9, ca. 4:40–6:30):** Ein Cover mit Grafik und ohne Person schlug eines mit Person. Nur Hintergrund und Logo zu tauschen, brachte 4,5 % Unterschied in der Wiedergabezeit. Das Gewinner-Cover hob die Leistung des Videos spürbar, aber ein schwaches Video retten Tests nicht. *Unsicher:* Es sind Einzeltests auf einem einzigen Kanal.
6. **Neu 2026, Ankündigung von YouTube selbst (#15, youtu.be/ImqahdmBXo8, ca. 2:10–3:10):** A/B-Tests für ganze Videoschnitte, **ausdrücklich auch für Shorts** (z. B. zwei verschiedene Hooks), mit Haltekurven. Dazu „dynamische Thumbnails“, die YouTube je nach Zielgruppe ausspielt. Ob die auch für Shorts gelten, sagt das Video nicht. Ein Thumbnail-A/B-Test für Shorts wird in keiner Quelle genannt. *Anwendung:* Bei Shorts lohnt es sich mehr, die ersten Sekunden zu testen, als das Cover. Ob es das schon für unseren Kanal gibt, in YouTube Studio prüfen.
7. **Alte Cover austauschen:** Bei Videos, die noch Impressionen bekommen, ist ein neues Cover der günstigste Hebel (#14, ca. 9:40). grouphugs (#11, youtu.be/-PmQJjDxaZE, ca. 1:30) setzt die Grenze bei unter 5 % CTR. Die Zahl ist nicht belegt und hängt stark von der Nische ab.

## B. Wo das Bild gesehen wird
8. **TV: die obere Hälfte muss allein reichen.** Auf dem Fernseher zeigt YouTube von empfohlenen Videos zunächst nur den oberen Teil. In den USA liegt TV inzwischen vor dem Handy. Test: untere Hälfte abdecken, ist die Idee dann noch klar? Erst ab etwa 10 % TV-Anteil in den Analytics wichtig. Aprilynne Alter (#1, youtu.be/KE4zqD0ONDI, ca. 0:30–1:30). Gilt nur für YouTube-Langvideos.
9. **Titel werden kleiner, das Cover muss allein Neugier wecken** (#1, ca. 2:00). Das bestätigt „Text nie = Titel“.
10. **Unten rechts verdeckt die Zeitanzeige, und die Ränder werden beschnitten.** Dort nichts Wichtiges hinlegen (#11, ca. 12:10; #14, ca. 6:40). *Eigene Übertragung, nicht aus den Quellen:* Bei 9:16 läuft im Feed meist das Video selbst. Das Cover sieht man vor allem im Profilraster, und dort schneiden die Plattformen oben und unten ab (Instagram zeigt 3:4). Gesicht und Einsatz gehören deshalb in die Mitte.
11. **Dunkelmodus:** Laut einer eigenen Umfrage von Dan (#10, youtu.be/xHWDOxcNKEs, ca. 9:40) schauen 75 % dunkel, grouphugs nennt ohne Quelle 80 %. Cover auf dunklem und hellem Hintergrund ansehen. HimanshuGs „20 % durch den Hell/Dunkel-Schalter“ (#8, ca. 11:30) ist unbelegt.
12. **Blitz- und Verkleinerungstest:** Das Cover 0,5–2 s zeigen und fragen, was man gesehen hat. Außerdem winzig ansehen (#14, ca. 1:50; #10, ca. 17:20; Dill Toma #7, youtu.be/F86G7_SEiHA, ca. 5:30). Vorschau-Werkzeug: thumbsup.tv.

## C. Klickpsychologie: was neu ist
13. **Der Moment kurz vor dem Ergebnis schlägt das Ergebnis.** Man zeigt so viel, dass klar ist, was gleich passiert, aber nicht, wie es ausgeht. „Action over static“ und „Pause-Thumbnail“: Es soll aussehen, als sei das Video im Höhepunkt angehalten. Dill Toma (#7, ca. 7:40), Rough Take (#14, ca. 15:00), HimanshuG (#8, youtu.be/9_7q6vUaRsM, ca. 7:50). *Anwendung, für Standbilder ideal:* Das Bild 0,5–1 s vor der Pointe wählen, nicht die Pointe selbst.
14. **Das Cover-Motiv früh im Clip zeigen.** Wer klickt, will in den ersten Sekunden bestätigt sehen, dass er richtig ist. Das schafft Vertrauen und verhindert, dass der Klick sich wie Clickbait anfühlt (#11, ca. 13:15; #8, ca. 6:00: das Versprechen in den ersten 30 s einlösen). *Anwendung:* Das Standbild aus den ersten Sekunden nehmen oder den Moment im Hook kurz anteasern.
15. **Nur eine einzige Emotion, und sie muss zum Inhalt passen.** Zwei Gefühle heben sich auf, und ein Schock-Gesicht auf jedem Cover wirkt bald unecht (Dan #6, youtu.be/TY4cm66X_oY, ca. 4:30 und 6:00; #11, ca. 11:40). Es ist Meinung, aber in allen Quellen gleich.
16. **Glaubwürdigkeit:** Große Zahlen oder Behauptungen wirken nur, wenn man sie glaubt. Ein kleiner Kanal mit „5.000 $ pro Video“ wird übergangen (#6, ca. 9:50). *Anwendung:* Echte Zahlen aus dem Clip verwenden, nichts übertreiben.
17. **Abheben vom Feed statt Stil kopieren.** Neo-Minimalismus (ein Objekt, 50 % freie Fläche) gewinnt gerade nur, weil alles andere schreit. Jeder Stil nutzt sich in Monaten ab (vidIQ #13, youtu.be/Yv6RLQv889M, ca. 1:00–2:30; Adam Ivy #4, youtu.be/fQvp0c0t0H0, ca. 4:30). Ideen aus anderen Nischen holen, nicht aus der eigenen (Isaac #5, youtu.be/mI7cq4uHCZ4, ca. 6:10; #11, ca. 0:10). Vorbilder sind **eigene und fremde Ausreißer**, also Videos, die deutlich besser liefen als der Schnitt ihres Kanals (#1, ca. 4:20).
18. **Eine klar erkennbare Hauptfigur:** Sie muss sich durch Farbe oder Helligkeit vom Rest abheben. Das Auge springt zum stärksten Kontrast, laut #14 meist zum Hellsten (#1, ca. 8:10; #14, ca. 2:40). Höchstens 1–3 Blickpunkte (#8, ca. 3:00; #14, ca. 7:20).
19. **Für jeden Covertext etwa 5 Alternativen aufschreiben** und die besten testen. Das sei der einfachste Hebel (#1, ca. 8:40).

## D. Widersprüche zu den Vorgaben (nicht übernehmen, nur kennen)
- **Direkter Blickkontakt in die Kamera** (#14, ca. 4:00) gegen unsere Regel „Blick auf den Einsatz“. Beides ist Meinung, und unsere Regel ist aus den 90 Thumbnails abgeleitet. Bei Clip-Standbildern kommt Blickkontakt ohnehin selten vor. Höchstens per A/B-Test prüfen.
- **„Im Zweifel lächeln“** (#11, ca. 12:00) steht gegen „echte Reaktion“. Verworfen.
- **Text als Stichwort für Googles Texterkennung** (#11, ca. 7:10) steht gegen „Text optional“. Die Behauptung ist nicht belegt.
- **Bekannte Oberflächen wie Tweet, Haken oder App-Karte leihen Glaubwürdigkeit** (#13, ca. 9:00; #10, ca. 12:15). Das ist etwas anderes als Serien-Logos und nur erlaubt, wenn das Element wirklich im Video vorkommt.
- **„Candid fake“ mit KI, verzerrte Gesichter, Photoshop-Effekte** (#13, ca. 13:15 und 18:20; #5, ca. 8:30) verstoßen gegen „kein Effekt, keine Gesichts-KI“. Verworfen.

## E. Was nicht trägt, und was übersprungen wurde
- **Unbelegt oder Mythos:** „Thumbnail = 50 % des Erfolgs“ (#10), „80 % der Entscheidung ist das Thumbnail“ (#11), Aufteilung in „linkes und rechtes Gehirn“ (#6, ein Mythos). **Echt, aber übertragen:** Mary Potter vom MIT (#8, ca. 1:00): 13 ms Darbietung reichen, um den Bildinhalt über dem Zufall zu erkennen. Die Verarbeitung im Gehirn dauert länger. Gesichter werden nach etwa 150 ms erkannt (#4); das passt zur Hirnforschung (N170). Beides stützt „eine Idee auf einen Blick“, misst aber keine Klicks. Der Blick startet oben links (#11, #14); das ist für Textseiten per Eye-Tracking belegt. Bei Bildern lenken Gesichter und Kontrast den Blick oft stärker als die Leserichtung.
- **Kursverkäufer und Werbung:** #1 und #4 sind 1of10-Werbung (bei #4 ab ca. 8:00 fast nur Werbung), #6 und #10 verkaufen Kurse und zeigen Erfolge ihrer Schüler ohne Kontrollgruppe, #7 und #11 werben für Beratung, #12 für ein KI-Werkzeug.
- **Übersprungen, weil themenfremd:** #5 ab ca. 8:30 (Photoshop-Anleitung, Farbpalette), #10 ca. 3:10–4:00 (Werbung für Nexus Clips), #12 und der größte Teil von #3 (nur Bedienung des Studios), #15 außer dem Testteil (Insights, Ask Studio).
- **Lücke:** Kein Video behandelt TikTok- oder Reels-Cover. Alle Regeln stammen von YouTube-Langvideos und sind für 9:16 übertragen.

---

# Virale Thumbnail-Muster – was über die bisherigen Regeln hinausgeht (15 Videos)

Belegstärke: **B** = Zahlen, Vorher/Nachher oder viele Beispiele · **M** = Meinung oder Erfahrung · (K) = verkauft Kurs, Tool oder Agentur.
Quellen: [01] Aprilynne „81% better“ (K) KE4zqD0ONDI · [02] Isaac „Viral Thumbnails“ mI7cq4uHCZ4 · [03] Think Media „Pro YouTuber“ A0079AhtlVU · [05] TubeBuddy „11 Hacks“ (K) dB6DXcZo6hE · [07] Internet Stamp „every Thumbnail“ 3hZVVMR7u_0 · [08] Kallaway (K) Iqy644uOOqM · [09] JackSucksAtLife „900%“ nk8vbArmo6U · [10] Marcus Jones „2,000 Thumbnails“ (K) -8AkvDSZ1cg · [11] vidIQ „2026“ (K) Yv6RLQv889M · [13] Tyler „21 Formats“ Z88_PSpCPwU · [14] Jon Dorman VZuqWfGky_Y. Alle Links: youtube.com/watch?v=ID

## A. Neue Regeln, direkt fürs Standbild-Cover

1. **Das Wichtige gehört in die obere Hälfte, unten rechts bleibt frei.** Auf dem Fernseher ist zuerst nur die obere Hälfte sichtbar. Unten rechts steht die Videolänge. *Test:* Deckt man die untere Hälfte ab, muss man trotzdem neugierig werden. – [01] 0:00–1:00, [03] ~16:30, [08] ~24:20 (M, aber übereinstimmend). *Für Hochformat (eigene Übertragung, nicht geprüft):* Das Profilraster beschneidet 9:16-Cover oben und unten, ungefähr auf 3:4 bzw. 4:5. Gesicht und Wörter gehören deshalb in die **senkrechte Mitte**, nicht an den oberen Rand.
2. **Das Cover muss allein Neugier wecken.** Titel werden auf den Oberflächen immer kleiner, die Augen lesen nur noch Bilder. Am Anfang steht deshalb nicht die Frage „Was zeige ich?“, sondern „Was soll man sich fragen oder fühlen?“. – [01] ~2:00–3:05.
3. **Das Cover-Bild muss gleich am Anfang des Clips vorkommen** (bei langen Videos in den ersten 5–10 s, bei Clips eher in den ersten 1–2 s). Wer klickt, will sofort bestätigt bekommen, was er gesehen hat. Ein Beispiel mit sofortiger Einlösung hatte 5–6 Mio. Aufrufe. – [03] 0:00 und ~10:10–11:15 (M mit Beispiel), [05] ~5:07. *Anwendung:* Das Standbild aus dem Hook nehmen. Liegt der beste Moment am Ende, kommt er als kurze Vorschau an den Anfang, damit Cover und Einstieg zusammenpassen (vgl. Regel 4).
4. **Das Bild kurz vor dem Höhepunkt wählen.** Zwei Dinge dicht nebeneinander, kurz bevor etwas passiert (Tier und Mensch, Auto an der Kante). Den Ausgang nicht zeigen. – [07] ~22:27–23:28 (viele Beispiele). Das macht „Neugier statt Pointe“ konkret für die Auswahl des Bildes.
5. **Extrem, aber glaubhaft.** Wenn Zuschauer denken „niemals“, halten sie es für Köder. Zahlen sollen nachvollziehbar sein, die Zielgruppe muss sich wiedererkennen: „43 → 100.000 Aufrufe“ brachte 5,2 Mio., ein unrealistisches Ziel nicht. – [10] ~7:03–10:05 (ein Beispiel, kein sauberer Vergleich). Gelogene Cover (Bananen-Flip, „Guess her age“) gingen viral, wurden aber nach Ärger ausgetauscht. – [04] ~13:15 und ~15:17.
6. **Die Hauptfigur hebt sich farblich ab.** Ein knalliges Kleidungsstück vor einem entsättigten Hintergrund ist das „Orangener-Overall“-Muster. Der Kanal hat die Sättigung 12 h nach dem Upload sogar noch erhöht. Ein dezenter, echter Ausdruck wirkt glaubwürdiger als übertriebener. – [13] ~7:06, [08] ~7:07, [01] ~8:10. *Anwendung:* Ein Bild mit Farbkontrast zwischen Person und Hintergrund suchen und ein ruhiges Bild ohne Störendes im Hintergrund nehmen. Unordnung arbeitet gegen das Cover [01] ~7:10.
7. **Größeres Gesicht = schneller lesbar.** Zwei fast gleiche Videos zum selben Thema: Gewonnen hat das mit dem größeren, besser lesbaren Gesicht. – [13] 0:00–1:00 (ein Paar, Hinweis, kein Beweis). *Anwendung:* Eng zuschneiden statt die ganze Szene zu zeigen.
8. **Der Gesichtsausdruck verspricht das Gefühl des Videos.** Wer Schock zeigt, verspricht Schock. Ein unbekanntes Gesicht hilft nur durch seine Emotion, ein bekanntes Gesicht ist ein starker Hebel. Ein altes Video stieg nur durch ein Cover mit Prominentem um 978 % (1.800 → 18.900 pro Monat, niedriger Ausgangswert). – [08] ~8:08 und ~13:12, [09] ~11:15–12:16 (echte Vorher/Nachher-Zahlen, aber nur ein Fall), [02] ~4:05. *Anwendung:* Bei Clips mit bekannten Gästen oder Streamern deren Gesicht nehmen, nicht das des Moderators.

## B. Text (0–4 Wörter) – was neu ist

9. **Der Text macht ein langweiliges Bild zum Rätsel.** Ein Ventilator am Fenster ist langweilig, mit „weiter weg ist besser“ wird er zur Frage. Wenn sich etwas nicht zeigen lässt, schreibt man es. – [07] ~10:13–13:17 (viele Beispiele).
10. **Der Text nennt das Gefühl oder den Gedanken des Zuschauers**, nicht den Inhalt („fühlt sich an wie Schummeln“ statt „Masterclass“). – [08] ~13:12. Ein Zitat aus dem Clip als Text wirkt stark, gerade bei Podcast-Clips. – [13] ~2:00. Bei einer Titel-Frage kann ein einzelnes Wort antworten („NEIN“). Das geht nur dort, wo ein Titel neben dem Cover steht, also auf YouTube und nicht im TikTok- oder Reels-Raster. – [13] ~3:03–4:01.
11. **Text-Varianten aus erfolgreichen Ausreißern übernehmen, nicht raten.** Für jeden Text 3–5 andere Formulierungen sammeln. – [10] ~11:05 (K), [01] ~8:10. Grün und Rot für gut und schlecht versteht man sofort, andere Farben nicht. – [08] ~23:22.

## C. Trends 2026 (vidIQ (K), eigene Tests, keine Zahlen offengelegt)

12. **Neo-Minimalismus:** ein Objekt, mindestens 50 % freie Fläche, höchstens 2 Farben. Das wirkt wie eine „Ruhezone“ im lauten Feed. – [11] ~1:00–2:00. Gleiche Idee: ein schlichter Screenshot fällt zwischen überladenen Covern auf. [02] ~3:03, [13] ~4:01.
13. **Das „Anti-Cover“:** dunkel, ernst, direkter Blick in die Kamera, dazu eine krumme, kleine Zahl („59 Sekunden“). Die Zahl signalisiert, dass man nur wenig Zeit investieren muss. Mehrere Videos mit Millionen Aufrufen nutzen das. – [11] ~21:20–22:22. *Für Clips:* Ein ruhiges, ernstes Standbild mit Blick in die Kamera fällt zwischen lauten Covern auf. Die Zeitangabe bringt bei kurzen Clips weniger.
14. **Text als Teil der Szene:** wenige Wörter in der Szene statt als Balken oben, oft gelb. Das Cover soll wie ein Standbild aus einer Serie wirken, nicht wie Werbung. – [11] ~11:09–13:12. *Achtung:* Auf unruhigen Standbildern und briefmarkengroß im Raster wird das schnell unlesbar. Text deshalb nur auf eine ruhige Fläche setzen, mit starkem Hell-Dunkel-Kontrast.
15. **Abschied von Pfeilen und Kreisen:** Das Bild soll wie ein echter, zufällig erwischter Moment wirken. – [11] ~19:20–20:20. Das bestätigt das Standbild-Prinzip.
16. **Trends halten nicht lange.** Was alle kopieren, verliert. Kopierte Cover lassen Zuschauer denken „schon gesehen“. Besser Muster aus anderen Nischen übertragen. – [11] ~2:00 und ~23:25, [10] ~4:02, [02] ~6:12.

## D. Testen

17. **Mehrere Cover pro Clip.** Ein Kanal macht 7 Entwürfe und testet die besten 3. Das gleiche Video hatte mit anderem Cover (und anderem Kanal, also kein sauberer Vergleich) 1.700 statt 1,2 Mio. Aufrufe. – [08] ~1:01 und ~22:21. Neue Cover für alte Videos brachten meist wenig, bei einem aber +978 %. – [09]. Vor dem Posten mindestens 5 Leute fragen „Würdest du klicken?“. – [14] ~4:09. *Anwendung:* 2–3 Standbilder pro Clip auswählen. Die eingebaute A/B-Testfunktion gibt es sicher nur für YouTube-Langvideos, bei Shorts, TikTok und Reels ist sie unklar. Dort Muster über viele Clips vergleichen und Gewinner notieren. Die Umfrage unter 5 Leuten ist nur ein grober Filter, kein echter Test.

## E. Widersprüche zu den Vorgaben (nicht übernehmen)

- Fotos statt Video-Standbildern, weil schärfer [05] ~1:02. Dagegen funktionieren laut [03] ~10:10 Screenshots aus dem Video. *Lösung:* ein scharfes Bild ohne Bewegungsunschärfe in voller Auflösung wählen.
- Pfeile und Kreise [08], [12], [13] · Freistellen, Collagen, Photoshop-Glanz, Unschärfe oder Pixel als Köder [02], [06], [13] · verzerrte oder doppelt belichtete Gesichter [11] ~13:12 · KI-Upscaling, KI-Personen, KI-Hintergründe [03], [06], [10] · „Candid Fake“ mit KI [11]. Logos und fester Serien-Look [05], [13] widersprechen der Regel „keine Serien-Logos“.

**Übersprungen bzw. kaum verwertbar:** [04] Konky und [15] whirow (Unterhaltungs-Ranglisten, nur die Warnung vor Lügen-Covern), [06] Joseph Blaze (reine Photoshop- und KI-Montage), [12] Nathan (Kurswerbung, Pfeile), [14] ab ~8:26 (themenfremd, Religion). **Unsicher:** Zahlen der Kursverkäufer (80-px-Rand [10], Graustufen-Tests) sind nicht überprüfbar. „Mund geschlossen“ ist im Test [09] uneinheitlich: einmal besser, einmal nicht.

---

# 7 – Bilder: starke und schwache Cover/Thumbnails im Vergleich

Videos: A = https://www.youtube.com/watch?v=q_M68Asg7Q4 · B = https://www.youtube.com/watch?v=Yv6RLQv889M · C = https://www.youtube.com/watch?v=-8AkvDSZ1cg · D = https://www.youtube.com/watch?v=nk8vbArmo6U · Cover-Raster: E = https://www.youtube.com/watch?v=u9rgKXLbLoQ (Reels-Raster), F = https://www.youtube.com/watch?v=uvYAQueq6z8 (TikTok-Cover wählen).
Bilderbögen: K:/Lernen/thumbnails_cover/bilder/bilder_<id>/bogen_NN.jpg

## Was auch mit einem reinen Standbild geht

0. **Ohne Text aus dem Video herausziehen.** Ein echtes Standbild trägt oft eingebrannte Untertitel oder einen Hook-Text, der mit dem Cover-Text zusammenstößt. Darum den Frame aus der Fassung *ohne* Untertitel ziehen oder einen textfreien Moment wählen.

1. **Der Ausnahme-Moment, ganz ohne Text.** Ein Rohbild aus dem Video zeigt einen Menschen in voller Größe mitten in einer Eskalation, und das reicht für einen Riesenerfolg. Kein Text, keine Bearbeitung, nur der seltsamste Moment. *Warum:* Die Situation selbst ist die Frage („Was passiert hier?“). Quelle: A, 3:00 und 4:05. *Cover:* Den Frame mit dem Höhepunkt nehmen (Wurf, Sprung, Schrei), auch wenn er weit und leicht unscharf ist. Bewegung schlägt Schönheit. Eine Totale geht aber nur ohne Text und mit sofort lesbarer Körperhaltung vor ruhigem Hintergrund (sonst siehe 8).

2. **Gesicht groß, Mund offen, Augen weit.** Die starken Beispiele zeigen das Gesicht auf 30–50 % der Bildhöhe, nah, mit klar ablesbarer Gefühlslage (Staunen, Schock, Lachen). Schwache Beispiele: Sprecher in normaler Webcam-Distanz mit neutralem Blick. Quelle: A, 5:55–6:40; D, 4:35–5:15. *Cover:* Für 9:16 im Video den Frame mit der stärksten Mimik suchen und so zuschneiden, dass das Gesicht groß in der oberen Bildmitte sitzt (innerhalb des 3:4-Ausschnitts, siehe 9). Frames mit halb geschlossenen Augen oder Sprechlauten verwerfen. Gegenhinweis in D, 3:40: Auch geschlossener Mund kann besser laufen. Also die *echte* Reaktion wählen, nicht immer die lauteste.

3. **Neutrales Gesicht + ruhige Kamera = schwach.** In D ab 7:40 wird ein normaler Sitz-Frame vor vollem, dunklem Zimmer als Vorschau gezeigt, die Zahlen dazu (D, 1:25; 6:15; 6:55) sind sehr niedrig. *Warum:* Nichts zieht das Auge an, der Hintergrund ist so laut wie die Person. *Cover:* Frames vermeiden, in denen nur geredet wird. Lieber den Moment mit Geste, Gegenstand oder Reaktion.

4. **Ein Motiv, viel leere Fläche („weniger ist mehr“).** Ein Hauptmotiv, die halbe Bildfläche bleibt ruhig, höchstens zwei Hauptfarben, eine kurze Zahl oder Frage (z. B. ein Preis, „WORTH IT?“). Quelle: B, 1:40–2:20. *Cover:* Frames wählen, bei denen hinter der Person ruhiger Himmel, Wand oder Unschärfe ist. Dort hat der Text seinen Platz.

5. **Gegenstand + Gesicht als Paar.** Person hält das Objekt, um das es geht, nah an die Kamera (Auszeichnung, Gerät, Essen). Quelle: D, 4:40–5:15; A, 6:15. *Cover:* Im Clip den Moment nehmen, in dem der Gegenstand im Bild ist und die Person reagiert. Das erklärt das Thema in einer Sekunde.

6. **Text: 1–3 Wörter, fett, quer über ruhige Fläche.** Starke Texte: ein Wort oder eine Zahl, sehr dicke serifenlose Schrift, weiß oder gelb mit dunklem Rand/Schatten, nie über dem Gesicht. Gut: „RIP“ rechts neben einem Schwarz-Weiß-Gesicht (A, 4:20), „DAY 4“ oben in der Ecke (A, 7:25). Schwach: dünne, verspielte oder Schreibschrift (E, 1:15–1:35, Raster aus Text-Covern) – im Profilraster nicht mehr lesbar. *Cover:* Höchstens 4 Wörter, Bei 9:16 ist die Schrift ungefähr 5–8 % der Bildhöhe hoch (bis 10 % für ein einzelnes kurzes Wort), 1–2 Wörter pro Zeile. Der Text steht über oder unter dem Gesicht, nicht daneben (das schmale Format lässt seitlich keinen Platz). Er bleibt innerhalb des 3:4-Ausschnitts, also nicht ganz oben und nicht ganz unten. Unten links liegt im Raster der Aufrufzähler, im Feed liegen unten Beschreibung und Knöpfe. Weiß/gelb nur mit kräftiger dunkler Kontur, auf hellem Grund lieber dunkle Schrift.

7. **Text muss neues Wissen bringen.** Der Text wiederholt nicht, was man sieht, sondern ergänzt ihn: eine Zahl, ein Ergebnis, eine Behauptung. Als schlechtes Beispiel gezeigt: eine unrealistisch hohe Zahl im Bild, die keiner glaubt (C, 7:15). *Cover:* Glaubhafte, konkrete Zahl („3 Tage“, „0 €“) statt Übertreibung.

8. **Weite Aufnahme + kleiner Text = im Raster unsichtbar.** In F (1:15–2:40) wird ein Cover aus einer Totalen mit kleinem Textschild gewählt. Im Profilraster ist es dann ein Briefmarkenbild: zwei kleine Figuren, Text unleserlich. Der Nahframe (F, 1:05) mit zwei großen Gesichtern wäre deutlich stärker. *Cover:* Jedes Cover auf etwa 120 px Breite verkleinern und prüfen: Erkennt man Gesicht und Wort noch?

9. **Profilraster schneidet zu.** Reels zeigen das 9:16-Cover im Raster als 3:4-Ausschnitt aus der Mitte (E, 2:15–3:00). *Cover:* Gesicht und Text in die mittleren ~75 % der Höhe legen. Oben und unten nichts Wichtiges.

10. **Kontrast zum Umfeld.** Raster mit gleichförmigen Pastell-Text-Covern (E, 1:40–2:00) wirken wie eine Fläche. Hervor stechen die Kacheln mit Fotos und Gesichtern. Auf YouTube stechen klare Farbblöcke und helle, gesättigte Hintergründe hervor (B, 5:20–5:40; A, 1:05). *Cover:* Frame mit hellem, farbigem Licht und klarer Trennung zwischen Person und Hintergrund wählen. Erlaubt ist nur Grundkorrektur (leicht Helligkeit/Sättigung) und Textkontur für die Lesbarkeit. Alles Weitere (Glow, Verläufe, Freisteller) ist tabu.

## Gesehen, aber gegen unsere Vorgaben (nicht übernehmen)
- **Freistellen** von Personen und neuer Hintergrund (D, 1:30–2:10; Ebenen-Stile, Gold-Verlauf D, 2:45–3:10).
- **Montagen** aus mehreren Bildern, Pfeile, Kreise, Emojis aufs Objekt (D, 3:20; 5:15; A, 1:00).
- **Glow/Leuchtrand**, Farbregenbogen-Raster „7 Level“ (B, 0:05; 5:20), gemalte Illustrationen (B, 1:55).
- **KI-Gesichtstausch** und erzeugte Thumbnails (C, 0:05; 5:20–6:15; 7:00).
- **TikTok-Textstile** mit Glitch-Rahmen (F, 1:45–2:05): wirken billig und sind im Raster unlesbar.
- Doppelt geklonte Personen oder vergrößerte Köpfe (D, 4:05–4:15).

## Kurzregel für das Team
Höhepunkt-Frame mit echter Reaktion → Gesicht groß im mittleren Bereich → ruhige Fläche daneben → 0–3 dicke Wörter (Vorgabe max. 4) mit Kontur über/unter dem Gesicht → Test bei 120 px.
