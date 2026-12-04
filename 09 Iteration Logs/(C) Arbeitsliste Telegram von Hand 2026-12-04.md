# (C) Arbeitsliste: 33 Konten ohne Telegram-ID, mögliche Accounts in Main + Scalp
> ↩ [[CLAUDE|FCT Copytrading]] · gehört zu [[09 Iteration Logs/(C) Nichtzahler-Check 2026-12-04|(C) Nichtzahler-Check 2026-12-04]] · Stand 04.12.2026, 17:22 UTC

Auftrag Max W. (04.12.): je Konto Name, E-Mail und die Accounts in Main und Scalp, deren Anzeigename oder Benutzername passen könnte, auch Teiltreffer. **Nur gelesen. Niemand wurde entfernt, an der Datenbank ist nichts geändert.** Das gilt für die Liste selbst. Was danach passiert ist, steht im nächsten Abschnitt.

## Stand nach der Antwort von Max W. (04.12.2026, 18:04 UTC)

Max W. hat die fünf mittleren Treffer unter zwei Bedingungen bestätigt, die je Konto vorher zu prüfen waren: Der Telegram-Account gehört zu keinem anderen Konto. Und es gibt kein anderes Konto, auf das er genauso gut passen würde (gleicher Vorname mit passendem Initial oder Anlage im selben Zeitfenster). Sonst nicht entfernen und das Konto nennen.

| Konto | Telegram-ID | Prüfung der zwei Bedingungen | Stand |
|---|---|---|---|
| 272 Dejan Trandafilovic | `5019802926` | erfüllt: kein anderes Konto und kein anderer Zahler heißt Dejan | entfernt 18:03 UTC, Zeile 74 `done` |
| 370 Albertas Maciukaitis | `1298659668` | erfüllt: einziges Konto im Zeitfenster, Mail des Kontos enthält „alberto“; Albert Maier (146) wurde am 28.06. angelegt, nicht im Fenster | entfernt 18:03 UTC, Zeile 76 `done` |
| 372 Alexander Trumpes | `7829482865` | erfüllt: einziges Konto im Zeitfenster (Beitritt 6 Minuten nach Anlage); 14 andere Alexander/Alex/Sascha, keiner im Fenster, Profil ohne Initial | entfernt 18:03 UTC, Zeile 92 `done` |
| 428 Josef Zierhofer | `7535739185` | erfüllt: einziges Konto im Zeitfenster (Beitritt 3 Minuten nach Anlage); Josef Knechtges (380) wurde am 06.07. angelegt | entfernt 18:03 UTC, Zeile 98 `done` |
| 420 Marco Schenk | `8288319595` | zweite Bedingung zuerst nicht eindeutig; Max W. danach: „420 ja, wenn weder 418 Cakir noch 419 Schnoor mit Vornamen Marco heißt“. Geprüft: 418 heißt Öznur, 419 Johann | entfernt 18:45 UTC, Zeile 81 `done` |

- **Die vier Entfernten:** Telegram-ID in `dashboard_users` nachgetragen, bestehende Zeile von `needs_manual` auf `pending` gestellt, Probelauf (genau diese vier fällig, alle `member`/`member`), dann der Ablauf-Job. Ohne Sperre (`kulanz`). Unabhängig gegengeprüft: alle vier `left` in Main und Scalp. Telegram zählt danach 350 (Main) / 328 (Scalp), vorher 354 / 332.
- **420 Schenk, warum zurückgestellt:** Der Account „Marco“ @SirHawkman trat am 20.07. um 20:29 in Scalp bei, eine Minute nach der Anlage von Konto 420. Im selben Zeitfenster wurden aber zwei weitere Konten angelegt: 419 Johann Schnoor (14 Minuten vor dem Beitritt, selbst einer der 33) und 418 Öznur Cakir (33 Minuten davor, zahlt, ohne Telegram-ID). Nach dem Wortlaut der zweiten Bedingung („Anlage im selben Zeitfenster“) ist das nicht eindeutig. Für 420 spricht der Vorname: kein anderes Konto mit Marco/Mark liegt im Fenster. **Nachtrag 18:45 UTC:** Max W. hat 420 freigegeben, falls 418 und 419 nicht Marco heißen. Beide heißen anders (Konto-Name und Zahlername bei Ablefy geprüft). Die drei anderen Konten namens Marco (261 Krüger, 275 Spohn, 276 Gaggiato) wurden am 30.06. und 01.07. angelegt, drei Wochen vor dem Beitritt. ID eingetragen, Zeile 81 auf `pending`, Probelauf (nur diese Zeile fällig), Ablauf-Job, gegengeprüft `left` in Main und Scalp. Telegram zählt danach 349 (Main) / 327 (Scalp).
- **Die übrigen 28 bleiben, wie sie sind** (Max W., 04.12.: „Von Hand entferne ich niemanden.“). Sie sind in DB und Close gesperrt, die Einladungslinks sind widerrufen. Ob sie noch in den Gruppen sitzen, kann der Bot nicht feststellen (11 mit schwachem Treffer, 17 ohne möglichen Treffer).
- **Nicht auf dieser Liste, aber im selben Zug:** Martin Quinke (383) = `265501241` (von Max W. bestätigt, früher @quinkem). Er hat eine Zeile zum Laufzeitende 06.12. bekommen (Zeile 100), ebenso Andreas Baur (495, Zeile 101).

## Ergebnis in Kürze

- **Kein einziger Account erfüllt die Namensregel vom 04.12.** (Vor- und Nachname passen, oder der Nachname ist in der Gruppe einmalig). Starke Treffer: 0.
- **Mittlere Treffer bei 5 Konten**, schwache (nur der Vorname) bei 11 Konten, kein möglicher Treffer bei 17 Konten.
- Die Gegenprobe zeigt bei mehreren scheinbaren Treffern auf einen **zahlenden Kunden gleichen Namens**. Wichtigster Fall: „Dr. Hartmut Sauer“ gehört zu Konto 234 (zahlt), nicht zu „Fa Sauer“ (114).
- **So geht es weiter:** Du bestätigst je Konto die Telegram-ID, zum Beispiel „420 = 8288319595“. Danach trage ich die ID ein und lege die Zeile an, der Ablauf-Job entfernt aus Main + Scalp, ohne Sperre. Ohne deine Bestätigung wird niemand entfernt.

## Woher die Namen kommen und was fehlt

- Der Bot kann die Mitgliederliste einer Gruppe nicht abrufen. Bekannt sind 466 Telegram-IDs aus dem Bot-Journal (Scalp-Beitritte und Beitritte über Einladungslinks seit Juli), dem Support-Log und der Datenbank. Für jede ID wurde der Status in Main und Scalp abgefragt (934 Lese-Aufrufe, 0 Fehler).
- Telegram zählt **354 Mitglieder in Main und 332 in Scalp**. Der Bot kennt davon 337 und 330. **17 Mitglieder in Main und 2 in Scalp sieht er nicht.** Wer nie in Scalp beigetreten ist und nie dem Support geschrieben hat, fehlt. „Kein möglicher Treffer“ heißt deshalb nicht „sitzt nicht in der Gruppe“.
- Von den 338 sichtbaren Mitgliedern sind 42 einem Konto zugeordnet. Gegen die übrigen 294 (ohne die beiden Admins) wurde abgeglichen. Die meisten davon sind zahlende Kunden, deren Telegram-ID nie erfasst wurde: 234 zahlende Konten haben keine ID.
- Verglichen wurden der heutige Anzeigename und Benutzername, dazu ältere Namen aus Journal und Support-Log, gegen Vorname, Nachname und Mail-Adresse des Kontos.

## Wie die Stufen zu lesen sind

- **Stark:** Vor- und Nachname stehen im Profil. Kommt nicht vor.
- **Mittel:** Vorname plus Initial des Nachnamens, oder Vorname plus Scalp-Beitritt höchstens 30 Minuten nach der Kontoanlage.
- **Schwach:** nur der Vorname, das Profil zeigt keinen Nachnamen. Dabei steht, wie viele andere Konten ohne Telegram-ID denselben Vornamen tragen.
- **Nur zeitlich:** kein Namensbezug, aber Scalp-Beitritt höchstens 10 Minuten nach der Kontoanlage.
- **Unwahrscheinlich:** der Vorname passt, der Account war aber schon in Scalp, bevor es das Konto gab.
- **Gehört eher zu einem anderen Konto:** der Account passt mindestens so gut zu einem zahlenden Kunden ohne Telegram-ID. Nicht entfernen.
- **Zur Zeit-Regel:** geprüft an 65 Konten mit bekannter Telegram-ID. 47 traten innerhalb von 10 Minuten nach der Kontoanlage in Scalp bei, 52 innerhalb von 30 Minuten, keiner davor. Sie sagt nur etwas für Konten, die nach dem 04.07. mittags angelegt wurden. Davor traten alle am 04.07. gleichzeitig bei.
- Die Zahl in Schreibmaschinenschrift ist die Telegram-ID. „Scalp-Beitritt“ ist der erste Beitritt, den der Bot gesehen hat.

## Übersicht

| Konto | Name | E-Mail | Grund | Ergebnis |
|---|---|---|---|---|
| 96 | Thomas Usemann | info@seo-komplott.de | Zahlungsausfall | schwach: 2 Accounts |
| 259 | Elias Sardi | elias.sa773@gmail.com | Zahlungsausfall | kein möglicher Treffer |
| 135 | Delil Dogan | delil.dogan1992@icloud.com | Zahlungsausfall | kein möglicher Treffer |
| 139 | Jens Kuhlmann | jenskuhlmann85@gmail.com | Zahlungsausfall | schwach: 1 Account |
| 165 | Nico Kapferer | nico@nicokapferer.com | Zahlungsausfall | schwach: 2 Accounts |
| 196 | Antonius Merk | antoniusmerk@proton.me | Zahlungsausfall | kein möglicher Treffer |
| 225 | Eldin Sultanovic | eldinsultan@gmail.com | Zahlungsausfall | kein möglicher Treffer |
| 272 | Dejan Trandafilovic | dejan.trandafilovic@hotmail.com | Zahlungsausfall | mittel: 1 Account |
| 329 | Santo Castagnaro | soteria@outlook.de | Zahlungsausfall | schwach: 1 Account |
| 370 | Albertas Maciukaitis | albertomaciukaitis@gmail.com | Zahlungsausfall | mittel: 1 Account |
| 371 | Benjamin Vollbehr | benny.vollbehr@bluewin.ch | Zahlungsausfall | kein möglicher Treffer (Name passt bei 3, war aber schon vor der Kontoanlage in Scalp) |
| 379 | Sascha Lutz | sascha1302@web.de | Zahlungsausfall | kein möglicher Treffer (Name passt bei 2, war aber schon vor der Kontoanlage in Scalp) |
| 380 | Josef Knechtges | j_k@live.de | Zahlungsausfall | schwach: 1 Account (dazu 1 nur zeitlich) |
| 392 | Andreas Ternus | andreas.ternus@yahoo.de | Zahlungsausfall | kein möglicher Treffer (Name passt bei 1, gehört aber eher zu einem zahlenden Kunden) |
| 420 | Marco Schenk | crypto@trading-invest.ch | Zahlungsausfall | mittel: 1 Account |
| 43 | Luca Krauss | luckrauss94@gmail.com | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer |
| 61 | Robert Piskorski | piskorski@freenet.de | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer |
| 114 | Fa Sauer | herr-sauer@hotmail.com | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer (Name passt bei 1, gehört aber eher zu einem zahlenden Kunden) |
| 216 | Max Ingrisch | maxwer6789@web.de | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer |
| 226 | Christian Vitacca | c.vitacca25@gmail.com | selbst gekündigt, Laufzeit abgelaufen | schwach: 3 Accounts |
| 287 | Julian Ellmaier | trading@medientyp.de | selbst gekündigt, Laufzeit abgelaufen | schwach: 1 Account |
| 297 | Thomas Nenning | tnenning@googlemail.com | selbst gekündigt, Laufzeit abgelaufen | schwach: 2 Accounts |
| 306 | Belmin Dizdarevic | belmindiz02@gmail.com | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer |
| 342 | Inna Frank | inna.janot@googlemail.com | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer (Name passt bei 1, gehört aber eher zu einem zahlenden Kunden) |
| 346 | Rene Hofer | info@hofer.ae | selbst gekündigt, Laufzeit abgelaufen | schwach: 2 Accounts |
| 372 | Alexander Trumpes | alexander.trumpes@gmail.com | selbst gekündigt, Laufzeit abgelaufen | mittel: 1 Account (dazu 1 schwach) |
| 374 | Andreas Komuth | andreas334@hotmail.com | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer (Name passt bei 1, gehört aber eher zu einem zahlenden Kunden) |
| 387 | Kevin Adams | kevinadams792@gmail.com | selbst gekündigt, Laufzeit abgelaufen | schwach: 1 Account |
| 419 | Johann Schnoor | johannschnoor@gmx.net | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer (Name passt bei 1, war aber schon vor der Kontoanlage in Scalp) |
| 423 | Tom Leon Alegre | tom.leon@soleni.de | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer (Name passt bei 1, war aber schon vor der Kontoanlage in Scalp) |
| 425 | Tobias Walter | tobiaswalter87@gmail.com | selbst gekündigt, Laufzeit abgelaufen | schwach: 1 Account |
| 428 | Josef Zierhofer | josef.zierhofer@hotmail.com | selbst gekündigt, Laufzeit abgelaufen | mittel: 1 Account |
| 282 | Hakan Secerli | hakansecerli@web.de | selbst gekündigt, Laufzeit abgelaufen | kein möglicher Treffer |

## Je Konto

### 96 · Thomas Usemann

- **E-Mail:** info@seo-komplott.de · Zahlungsausfall · Zeile 45 · Konto angelegt 28.06.
- **Schwach:** `1436744780` „Tommy“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 4 weitere Konten ohne Telegram-ID, davon 4 zahlend · steht auch bei Konto 297 (schwach), 423 (unwahrscheinlich)
- **Schwach:** `5643438645` „Thomas“ @Fasttommy · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 2 zahlend · steht auch bei Konto 297 (schwach)
- **Gehört eher zu einem anderen Konto:** `702056303` „Thomas S.“ @Thomas_Ghosthunter, früher/anderswo „Thomas“ · Main drin, Scalp drin · nur Vorname; Initial im Profil (S) passt nicht zum Nachnamen · Scalp-Beitritt 04.07. · ⚠️ passt mindestens so gut zu Konto 46 Thomas Strejcek (zahlt) · steht auch bei Konto 297 (gehört eher zu einem anderen Konto)

### 259 · Elias Sardi

- **E-Mail:** elias.sa773@gmail.com · Zahlungsausfall · Zeile 46 · Konto angelegt 30.06.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 135 · Delil Dogan

- **E-Mail:** delil.dogan1992@icloud.com · Zahlungsausfall · Zeile 69 · Konto angelegt 28.06.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 139 · Jens Kuhlmann

- **E-Mail:** jenskuhlmann85@gmail.com · Zahlungsausfall · Zeile 70 · Konto angelegt 28.06.
- **Schwach:** `5168282592` „Jens“ @jkKrypto · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · kein anderes Konto ohne Telegram-ID trägt diesen Vornamen

### 165 · Nico Kapferer

- **E-Mail:** nico@nicokapferer.com · Zahlungsausfall · Zeile 71 · Konto angelegt 28.06.
- **Schwach:** `6548005900` „Niko“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 1 weiteres Konto ohne Telegram-ID, zahlend
- **Schwach:** `7477558728` „Nico“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 3 weitere Konten ohne Telegram-ID, davon 3 zahlend
- **Gehört eher zu einem anderen Konto:** `8603629551` „Nicky“ @tgnicky4 · Main drin, Scalp drin · Vorname im Benutzernamen, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · ⚠️ passt mindestens so gut zu Konto 142 Nicky Sauer (zahlt)

### 196 · Antonius Merk

- **E-Mail:** antoniusmerk@proton.me · Zahlungsausfall · Zeile 72 · Konto angelegt 29.06.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 225 · Eldin Sultanovic

- **E-Mail:** eldinsultan@gmail.com · Zahlungsausfall · Zeile 73 · Konto angelegt 29.06.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 272 · Dejan Trandafilovic

- **E-Mail:** dejan.trandafilovic@hotmail.com · Zahlungsausfall · Zeile 74 · Konto angelegt 30.06.
- **Mittel:** `5019802926` „Dejan T“ (kein Benutzername), früher/anderswo „Dejan“ · Main drin, Scalp drin · Vorname + Initial des Nachnamens · Scalp-Beitritt 05.07.

### 329 · Santo Castagnaro

- **E-Mail:** soteria@outlook.de · Zahlungsausfall · Zeile 75 · Konto angelegt 01.07.
- **Schwach:** `1111724630` „Santo“ @Neo880XX · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · kein anderes Konto ohne Telegram-ID trägt diesen Vornamen

### 370 · Albertas Maciukaitis

- **E-Mail:** albertomaciukaitis@gmail.com · Zahlungsausfall · Zeile 76 · Konto angelegt 05.07.
- **Mittel:** `1298659668` „Alberto“ @fialee7 · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; Scalp-Beitritt 21 Min. nach Kontoanlage · kein anderes Konto ohne Telegram-ID trägt diesen Vornamen

### 371 · Benjamin Vollbehr

- **E-Mail:** benny.vollbehr@bluewin.ch · Zahlungsausfall · Zeile 77 · Konto angelegt 05.07.
- **Unwahrscheinlich:** `1724764661` „Benjamin“ @benjaminbtchell · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 2 zahlend
- **Unwahrscheinlich:** `1736759008` „Ben“ @BenTheBoss82 · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 3 weitere Konten ohne Telegram-ID, davon 2 zahlend
- **Unwahrscheinlich:** `7010977490` „Ben“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 3 weitere Konten ohne Telegram-ID, davon 2 zahlend
- **Sonst kein möglicher Treffer.**

### 379 · Sascha Lutz

- **E-Mail:** sascha1302@web.de · Zahlungsausfall · Zeile 78 · Konto angelegt 06.07.
- **Unwahrscheinlich:** `1199147236` „xsaschap“ @xsaschap · Main drin, Scalp drin · Vorname im Benutzernamen, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 4 weitere Konten ohne Telegram-ID, davon 3 zahlend
- **Unwahrscheinlich:** `929227032` „Sascha“ @Duffi1000 · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 4 weitere Konten ohne Telegram-ID, davon 3 zahlend
- **Sonst kein möglicher Treffer.**

### 380 · Josef Knechtges

- **E-Mail:** j_k@live.de · Zahlungsausfall · Zeile 79 · Konto angelegt 06.07.
- **Schwach:** `7535739185` „Joe“ @Postkostn · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 26.07. · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 1 zahlend · steht auch bei Konto 428 (mittel)
- **Nur zeitlich:** `6950613535` „.“ @Sefasx · Main drin, Scalp drin · kein Namensbezug, aber Scalp-Beitritt 6 Min. nach Kontoanlage

### 392 · Andreas Ternus

- **E-Mail:** andreas.ternus@yahoo.de · Zahlungsausfall · Zeile 80 · Konto angelegt 08.07.
- **Unwahrscheinlich:** `7349590986` „Andreas“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 6 weitere Konten ohne Telegram-ID, davon 4 zahlend · steht auch bei Konto 374 (unwahrscheinlich)
- **Gehört eher zu einem anderen Konto:** `6303337590` „Andreas D.M.“ (kein Benutzername), früher/anderswo „Andreas“ · Main drin, Scalp drin · nur Vorname; Initial im Profil (D, M) passt nicht zum Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · ⚠️ passt mindestens so gut zu Konto 103 Andreas Dellarosa (zahlt), 147 Andreas Della Mora (zahlt), 228 Andreas Maetzke (zahlt) · steht auch bei Konto 374 (gehört eher zu einem anderen Konto)
- **Sonst kein möglicher Treffer.**

### 420 · Marco Schenk

- **E-Mail:** crypto@trading-invest.ch · Zahlungsausfall · Zeile 81 · Konto angelegt 20.07.
- **Mittel:** `8288319595` „Marco“ @SirHawkman · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; Scalp-Beitritt 1 Min. nach Kontoanlage · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 1 zahlend
- **Unwahrscheinlich:** `5295807326` „Marco“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 1 zahlend
- **Unwahrscheinlich:** `5575615964` „MK“ @MarcoHuenxe · Main drin, Scalp drin · Vorname im Benutzernamen, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 1 zahlend

### 43 · Luca Krauss

- **E-Mail:** luckrauss94@gmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 82 · Konto angelegt 28.06.
- **In der Datenbank steht die Telegram-ID `1903829242`** (@chuchichaeschtliii). Telegram kennt sie in keiner der beiden Gruppen (Sofort-Kick am 02.09.). Gesucht wurde hier nur ein möglicher zweiter Account.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 61 · Robert Piskorski

- **E-Mail:** piskorski@freenet.de · selbst gekündigt, Laufzeit abgelaufen · Zeile 83 · Konto angelegt 28.06.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 114 · Fa Sauer

- **E-Mail:** herr-sauer@hotmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 84 · Konto angelegt 28.06.
- **Gehört eher zu einem anderen Konto:** `928072007` „Dr. Hartmut Sauer“ @docs1812, früher/anderswo „Dr. Hartmut“ · Main drin, Scalp drin · Nachname im Anzeigenamen · Scalp-Beitritt 04.07. · hat dem Support geschrieben · ⚠️ passt mindestens so gut zu Konto 234 Dr. Hartmut Sauer (zahlt)
- **Sonst kein möglicher Treffer.**

### 216 · Max Ingrisch

- **E-Mail:** maxwer6789@web.de · selbst gekündigt, Laufzeit abgelaufen · Zeile 85 · Konto angelegt 29.06.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 226 · Christian Vitacca

- **E-Mail:** c.vitacca25@gmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 86 · Konto angelegt 29.06.
- **Schwach:** `1792613447` „Chris 🇪🇦💃🕺“ @SeniorChrisx, früher/anderswo „Chris“ · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 9 weitere Konten ohne Telegram-ID, davon 6 zahlend
- **Schwach:** `7943857006` „Chris“ @Chrisz444 · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 9 weitere Konten ohne Telegram-ID, davon 6 zahlend
- **Schwach:** `8931668827` „Christian“ @Urlaubsfischer · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · hat dem Support geschrieben · denselben Vornamen: 6 weitere Konten ohne Telegram-ID, davon 5 zahlend
- **Gehört eher zu einem anderen Konto:** `2046836880` „Chris“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 09.07. · ⚠️ passt mindestens so gut zu Konto 396 Chris Lorenz (zahlt)

### 287 · Julian Ellmaier

- **E-Mail:** trading@medientyp.de · selbst gekündigt, Laufzeit abgelaufen · Zeile 87 · Konto angelegt 01.07.
- **Schwach:** `6900140174` „Julian“ @Juliank207 · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 20.07. · denselben Vornamen: 1 weiteres Konto ohne Telegram-ID, zahlend

### 297 · Thomas Nenning

- **E-Mail:** tnenning@googlemail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 88 · Konto angelegt 01.07.
- **Schwach:** `1436744780` „Tommy“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 4 weitere Konten ohne Telegram-ID, davon 4 zahlend · steht auch bei Konto 96 (schwach), 423 (unwahrscheinlich)
- **Schwach:** `5643438645` „Thomas“ @Fasttommy · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 2 zahlend · steht auch bei Konto 96 (schwach)
- **Gehört eher zu einem anderen Konto:** `702056303` „Thomas S.“ @Thomas_Ghosthunter, früher/anderswo „Thomas“ · Main drin, Scalp drin · nur Vorname; Initial im Profil (S) passt nicht zum Nachnamen · Scalp-Beitritt 04.07. · ⚠️ passt mindestens so gut zu Konto 46 Thomas Strejcek (zahlt) · steht auch bei Konto 96 (gehört eher zu einem anderen Konto)

### 306 · Belmin Dizdarevic

- **E-Mail:** belmindiz02@gmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 89 · Konto angelegt 01.07.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

### 342 · Inna Frank

- **E-Mail:** inna.janot@googlemail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 90 · Konto angelegt 02.07.
- **Gehört eher zu einem anderen Konto:** `1373665285` „Frank T“ @Franktpr, früher/anderswo „Frank“ · Main drin, Scalp drin · Nachname steht im Profil an erster Stelle, dort wohl als Vorname; Nachname im Benutzernamen · Scalp-Beitritt 04.07. · ⚠️ passt mindestens so gut zu Konto 284 Frank Töpfer (zahlt)
- **Sonst kein möglicher Treffer.**

### 346 · Rene Hofer

- **E-Mail:** info@hofer.ae · selbst gekündigt, Laufzeit abgelaufen · Zeile 91 · Konto angelegt 03.07.
- **Schwach:** `8480477328` „Rene“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 04.07. · denselben Vornamen: 3 weitere Konten ohne Telegram-ID, davon 1 zahlend
- **Schwach:** `6424805164` „rene“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 13.07. · ⚠️ passt mindestens so gut zu Konto 402 Rene Placzko (nicht aktiv)

### 372 · Alexander Trumpes

- **E-Mail:** alexander.trumpes@gmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 92 · Konto angelegt 05.07.
- **Mittel:** `7829482865` „Alexander“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; Scalp-Beitritt 6 Min. nach Kontoanlage · denselben Vornamen: 5 weitere Konten ohne Telegram-ID, davon 4 zahlend
- **Schwach:** `1421996071` „alex“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 06.07. · hat dem Support geschrieben · denselben Vornamen: 6 weitere Konten ohne Telegram-ID, davon 5 zahlend
- **Unwahrscheinlich:** `1068538047` „Alex“ @AlexoKRU · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 6 weitere Konten ohne Telegram-ID, davon 5 zahlend
- **Gehört eher zu einem anderen Konto:** `8069157822` „Alex S.“ @tomwlk96, früher/anderswo „Alex“ · Main drin, Scalp drin · nur Vorname; Initial im Profil (S) passt nicht zum Nachnamen · Scalp-Beitritt 15.07. · ⚠️ passt mindestens so gut zu Konto 247 Alexander Stumpf (zahlt)

### 374 · Andreas Komuth

- **E-Mail:** andreas334@hotmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 93 · Konto angelegt 06.07.
- **Unwahrscheinlich:** `7349590986` „Andreas“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 6 weitere Konten ohne Telegram-ID, davon 4 zahlend · steht auch bei Konto 392 (unwahrscheinlich)
- **Gehört eher zu einem anderen Konto:** `6303337590` „Andreas D.M.“ (kein Benutzername), früher/anderswo „Andreas“ · Main drin, Scalp drin · nur Vorname; Initial im Profil (D, M) passt nicht zum Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · ⚠️ passt mindestens so gut zu Konto 103 Andreas Dellarosa (zahlt), 147 Andreas Della Mora (zahlt), 228 Andreas Maetzke (zahlt) · steht auch bei Konto 392 (gehört eher zu einem anderen Konto)
- **Sonst kein möglicher Treffer.**

### 387 · Kevin Adams

- **E-Mail:** kevinadams792@gmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 94 · Konto angelegt 06.07.
- **Schwach:** `6876283759` „Kev“ @Kev311092 · Main drin, Scalp raus · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 07.07. · denselben Vornamen: 1 weiteres Konto ohne Telegram-ID, nicht zahlend

### 419 · Johann Schnoor

- **E-Mail:** johannschnoor@gmx.net · selbst gekündigt, Laufzeit abgelaufen · Zeile 95 · Konto angelegt 20.07.
- **Unwahrscheinlich:** `8619617813` „Hans“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · kein anderes Konto ohne Telegram-ID trägt diesen Vornamen
- **Sonst kein möglicher Treffer.**

### 423 · Tom Leon Alegre

- **E-Mail:** tom.leon@soleni.de · selbst gekündigt, Laufzeit abgelaufen · Zeile 96 · Konto angelegt 21.07.
- **Unwahrscheinlich:** `1436744780` „Tommy“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 04.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 4 weitere Konten ohne Telegram-ID, davon 4 zahlend · steht auch bei Konto 96 (schwach), 297 (schwach)
- **Sonst kein möglicher Treffer.**

### 425 · Tobias Walter

- **E-Mail:** tobiaswalter87@gmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 97 · Konto angelegt 24.07.
- **Schwach:** `1932390935` „Tobi“ (kein Benutzername) · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen · Scalp-Beitritt 01.08. · über einen Einladungslink ohne offenes Konto beigetreten · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 2 zahlend
- **Unwahrscheinlich:** `8183241308` „Tobias“ @SteffiGraf523 · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; war aber schon am 05.07. in Scalp, vor der Kontoanlage · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 2 zahlend

### 428 · Josef Zierhofer

- **E-Mail:** josef.zierhofer@hotmail.com · selbst gekündigt, Laufzeit abgelaufen · Zeile 98 · Konto angelegt 26.07.
- **Mittel:** `7535739185` „Joe“ @Postkostn · Main drin, Scalp drin · nur Vorname, Profil zeigt keinen Nachnamen; Scalp-Beitritt 3 Min. nach Kontoanlage · denselben Vornamen: 2 weitere Konten ohne Telegram-ID, davon 1 zahlend · steht auch bei Konto 380 (schwach)

### 282 · Hakan Secerli

- **E-Mail:** hakansecerli@web.de · selbst gekündigt, Laufzeit abgelaufen · Zeile 99 · Konto angelegt 01.07.
- **Kein möglicher Treffer.** Kein sichtbares, nicht zugeordnetes Mitglied trägt Vornamen, Nachnamen oder Mail-Namen im Profil.

## Nebenbefunde

- **„Dr. Hartmut Sauer“ (`928072007`, @docs1812) nicht entfernen.** Er gehört zu Konto 234 (Dr. Hartmut Sauer, zahlt). Dem Support hat er selbst die Mail-Adresse von Konto 234 genannt. Für „Fa Sauer“ (114) gibt es damit keinen Kandidaten.
- **Martin Quinke (Konto 383) steht nicht auf dieser Liste, wird aber der nächste Fall:** bei Ablefy am 07.11. gekündigt, bezahlt bis 06.12., keine Entzugs-Zeile, keine Telegram-ID. Möglicher Account: `265501241` „Martin“ @martinus1904, früher @quinkem, Scalp-Beitritt 20 Minuten nach der Kontoanlage, sitzt in Main und Scalp.
- **Usemann (96):** Die beiden Accounts aus der Notiz vom 02.12. (`5643438645` @Fasttommy, `1436744780` „Tommy“) bleiben schwache Treffer, es gibt weitere zahlende Kunden namens Thomas ohne Telegram-ID.
- **Krauss (43):** Die ID aus der Datenbank findet Telegram in keiner der beiden Gruppen, ein zweiter Account ist nicht erkennbar. Für ihn ist nichts zu tun, solange kein neuer Hinweis kommt.
