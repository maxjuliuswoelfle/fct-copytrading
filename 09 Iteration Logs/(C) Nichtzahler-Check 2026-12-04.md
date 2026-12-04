# (C) Nichtzahler-Check 2026-12-04
> ↩ [[CLAUDE|FCT Copytrading]] · [[(C) Logbuch Copytrading|Logbuch]] · Vorgänger: [[09 Iteration Logs/(C) Nichtzahler-Check 2026-09-11|Check vom 11.09.]]

**Reiner Lese-Lauf. Niemand wurde entfernt, gesperrt oder angeschrieben.** Stand 04.12.2026, 15:42 UTC, verglichen mit der Sicherung vom 02.12. 13:27 UTC (`/root/backup-nichtzahler-20261202/`). Auftrag: Notion „Copytrading: Reste aus dem Nichtzahler-Check vom 02.12. abarbeiten". Entscheidung von Max W. zu Schritt 2 und 3 offen.

## Umsetzung am 04.12. (nach Freigabe Max W., 16:14 bis 16:22 UTC)

Der Rest dieser Datei ist der Stand **vor** dem Entzug. Umgesetzt wurde:

- **19 Konten (20 Telegram-Accounts) über den Ablauf-Job aus Main + Scalp entfernt,** ohne Sperre, Zeilen 49–68. Gegengeprüft: 20 von 20 `left` in beiden Gruppen.
- **Namensregel von Max W.** (nur entfernen, wenn Vor- und Nachname passen oder der Nachname in der Gruppe einmalig ist): Pedevilla, Ebner, Jagiello erfüllen den ersten Teil, Chinouda den zweiten (einmalig unter 356 sichtbaren von 374 Mitgliedern, nur ein Kunde dieses Namens). Keiner der vier musste auf die Liste „von Hand".
- **31 Konten ohne Telegram-ID in der DB gesperrt,** Zeilen 69–99 `needs_manual`. Ihre Einladungslinks und die von Usemann und Sardi sind widerrufen (33 von 33).
- **Rosin:** Zeile 47 geschlossen. **Kremser:** nichts.
- **Close:** alle 50 „Inaktiv", Entzug 04.12.2026, direkt in Close geprüft.
- **Sicherung:** `/root/backup-nichtzahler-20261204/`.
- **Liste „von Hand" (33):** die 31 aus Punkt 2 im „Vorschlag für Schritt 2" plus Usemann und Sardi. Sie können weiter in den Gruppen sitzen.
- **Noch offen:** die Wartenden ab 08.12. erneut prüfen (inzwischen zehn, siehe unten); Automatik scharf erst nach Ja am 07.12.

## Bau der Automatik am 04.12. (Trockentest, nicht scharf)

Gebaut nach dem Plan weiter unten, auf dem Server ist nichts installiert. Einzelheiten: Logbuch 2026-12-04 (3), Regeln und Einführungsschritte in der Wissensbasis.

- **Dateien (`07 System/`):** `(C) check_nichtzahler.py` v4, `(C) nichtzahler_abgleich.py`, `(C) revoke_access_daily.py` (drei Änderungen), `(C) nichtzahler-abgleich.service` + `.timer`, `(C) test_nichtzahler_abgleich.py`.
- **Abweichungen vom Plan:** (1) Dritte Schwäche im Check behoben: Ablefys Kündigungs-GRANT hebt eine Zahlungspause nicht mehr auf. (2) SEPA: Eine laufende Lastschrift deckt nur, solange danach nichts kam. (3) Der Job prüft Zahlungsausfall-Zeilen über den Check statt über `had_regrant()`. (4) Namens-Treffer unter anderer Mail halten eine Zeile an (`aborted_namenstreffer`) statt sie nur zu melden.
- **Test:** Testskript 105 von 105, lokal und auf Server 2. Auf echten Daten nur lesend: alte Logik gegen v4 mit 2 erklärten Abweichungen (Sauer 114, Ebner 174), alter gegen neuer Job im Probelauf identisch, Abgleich-Probe trifft die Wartenden mit den erwarteten Terminen.
- **Zehnter Wartender:** Marcel Seidel (305), pausiert seit 02.12., Frist endet 09.12., keine Telegram-ID. Fehlt in der Tabelle „noch in der Frist" unten, weil die mit 3 Tagen Kulanz gerechnet ist.
- **Berichtigung zur Tabelle unten:** Sauer (114) steht unter „selbst gekündigt, bezahlt bis 28.10.". Richtig: bezahlt bis 28.09., pausiert am 29.09., gekündigt am 03.10. Ebner (174): pausiert am 29.09., nicht am 02.10. Am Entzug ändert das nichts.

## Kurzfassung

- **Rosin** hat am 03.12. gezahlt und ist automatisch wieder freigeschaltet. Nichts zu entfernen.
- **„Günther Jauch"** ist Paul Kremser (zahlt, Kündigung zum 28.12. läuft). Nicht Rosin.
- **Usemann, Sardi:** gesperrt in DB und Close, keine Zahlung. Ob sie noch in den Gruppen sitzen, ist nicht feststellbar (keine Telegram-ID, kein belegbarer Kandidat).
- **22 Zahlungsausfälle vom 02.12.:** keiner hat gezahlt. 16 sind über die 7 Tage, 6 noch in der Frist (bis 06.12.). Dazu 3 neue in der Frist.
- **32 Selbst-Kündiger vom 02.12.:** keiner hat gezahlt, alle 13 sitzen weiter drin. Dazu 2 neue.
- **Stiefel:** bei uns seit 03.12. 12:02 UTC deaktiviert und aus beiden Gruppen raus. „Aktiv" ist nur noch der Kauf in der Haupt-DB, weil Ablefy nicht gekündigt hat.
- **Die vier Konten vom 02.12.** hat Luis deaktiviert (Support-Fälle „vorzeitig entlassen").

## 1a) Usemann, Sardi, Rosin, „Günther Jauch"

| Person | Zahlungsstand | Copytrading-DB | Close | Main / Scalp | Vorschlag |
|---|---|---|---|---|---|
| Thomas Usemann (id 96) | 3/12 Raten, letzte 29.08., pausiert seit 29.09., 233,31 € fällig, Mahnstufe 3 | `cancelled`, inaktiv seit 02.12. | Inaktiv, Entzug 02.12. | unbekannt, keine ID | **von Hand** (Max sucht ihn in der Mitgliederliste) |
| Elias Sardi (id 259) | 3/12 Raten, letzte 31.08., pausiert seit 01.10., 233,31 € fällig, Mahnstufe 3 | `cancelled`, inaktiv seit 02.12. | Inaktiv, Entzug 02.12. | unbekannt, keine ID | **von Hand** |
| Paul Rosin (id 54) | 6/12 Raten. Am **03.12. 15:06 UTC** 150,37 € gezahlt (Raten 28.10. + 28.11.), nichts fällig, nächste Rate 28.12. Accelerator-Rate vom 27.11. (300 €) weiter offen | `paid`, aktiv (Auto-Reaktivierung 03.12. 15:06:41) | Aktiv | drin in beiden, neuer Account „Пашок", ID 8282933669 (automatisch erfasst 15:15 UTC) | **nichts entfernen.** Nur Job-Zeile 47 (`needs_manual`) schließen |
| „Günther Jauch" (TG 7094721610) | = **Paul Kremser** (id 125), zahlt (letzte Rate 02.12.) | `paid`, aktiv, Kündigung zum 28.12. (Zeile 48) | Aktiv, Entzug 28.12. | drin in beiden | **nichts tun**, der Job entfernt ihn am 28.12. |

- **Beleg Kremser:** Er schrieb am 03.12. 08:35 UTC von genau dieser Telegram-ID seine Mail `kremserpaul03@gmail.com` an den Support-Bot. Luis hat die Kündigung bearbeitet.
- **Rosin, Zahltag:** laut Ablefy-Event der 03.12., nicht der 04.12.
- **Rosin, Rest-Unsicherheit:** Er kam mit einem Account neu herein, der vorher nicht drin war. Ob ein alter Account von ihm noch in den Gruppen sitzt, lässt sich nicht prüfen. Da er zahlt, ist das egal.
- **Usemann-Kandidaten (nicht belegt, niemand auf Verdacht):** vier „Thomas"-Beitritte vom 04.07. ohne Konto, alle noch in beiden Gruppen: „Thomas" @Fasttommy (5643438645), „Tommy" (1436744780), „Thomas S." @Thomas_Ghosthunter (702056303), „Thomas Nethe" (8299186269). Keiner heißt Usemann. Für Sardi gibt es keinen Kandidaten.
- Solange die beiden nicht gefunden sind, können sie mitlesen. Ihre alten Einladungslinks sind nicht widerrufen (waren Einmal-Links).

## 1b) Die 22 Zahlungsausfälle und die 32 Selbst-Kündiger

**Seit dem 02.12. hat keiner der 54 gezahlt.** Der Nachlauf auf der Sicherung ergibt dieselben Zahlen wie am 02.12. (31 Zahlungsausfälle, 32 + 5 Sonderfälle), die Methode ist also deckungsgleich.

### Zahlungsausfall, über die 7-Tage-Frist (16)

| id | Name | Abo | Zahlart | Raten bezahlt | letzte Zahlung | pausiert seit | Tage | Telegram | Vorschlag |
|---|---|---|---|---|---|---|---|---|---|
| 135 | Delil Dogan | Monat | Karte | 1 | 28.06. | 29.07. | 128 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 139 | Jens Kuhlmann | Monat | Karte | 1 | 28.06. | 29.07. | 128 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 153 | Alex Pedevilla | Monat | Karte | 1 | 28.06. | 29.07. | 128 | Main + Scalp drin (ID 8501639831 per Namensabgleich, eindeutig) | **entziehen** (über den Job, ohne Sperre) |
| 225 | Eldin Sultanovic | Monat | Karte | 1 | 29.06. | 30.07. | 127 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 370 | Albertas Maciukaitis | Jahr (mtl.) | Karte | 1 | 05.07. | 06.08. | 120 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 371 | Benjamin Vollbehr | Jahr (mtl.) | Karte | 1 | 05.07. | 06.08. | 120 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 379 | Sascha Lutz | Monat | Karte | 1 | 06.07. | 07.08. | 119 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 380 | Josef Knechtges | Monat | Karte | 1 | 06.07. | 07.08. | 119 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 165 | Nico Kapferer | Monat | Karte | 2 | 29.07. | 29.08. | 97 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 329 | Santo Castagnaro | Monat | Karte | 2 | 02.08. | 02.09. | 93 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 467 | Danijel Vasic | Monat | Karte | 1 | 29.08. | 30.09. | 65 | Main drin, Scalp raus | **entziehen** (über den Job, ohne Sperre) |
| 272 | Dejan Trandafilovic | Monat | Karte | 3 | 31.08. | 01.10. | 64 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 174 | Robin Ebner | Monat | Karte | 3 | 29.07. | 02.10. | 63 | Main + Scalp drin (ID 8967643871 per Namensabgleich, eindeutig) | **entziehen** (über den Job, ohne Sperre) |
| 392 | Andreas Ternus | Jahr (mtl.) | Karte | 3 | 09.09. | 09.10. | 56 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 196 | Antonius Merk | Jahr (Launch) | SEPA | 4 | 05.10. | 13.11. | 21 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 420 | Marco Schenk | Jahr (mtl.) | Karte | 2 | 29.10. | 21.11. | 13 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |

- Ebner: Ablefy hat am 02.10. pausiert und am selben Tag beendet, bezahlt war bis 28.09.
- Merk: SEPA, Lastschrift am 13.11. fehlgeschlagen.

### Zahlungsausfall, noch in der Frist (9)

| id | Name | Abo | Raten bezahlt | pausiert seit | Tag | Frist endet | Telegram | Vorschlag |
|---|---|---|---|---|---|---|---|---|
| 84 | Martin Lechleitner | Jahr (Launch) | 5 | 29.11. | 5 | 06.12. | keine ID | **warten** |
| 94 | Ronald Julen | Jahr (Launch) | 5 | 29.11. | 5 | 06.12. | keine ID | **warten** |
| 99 | Leroy-Sascha Guse | Jahr (Launch) | 5 | 29.11. | 5 | 06.12. | keine ID | **warten** |
| 115 | Tom Claß | Jahr (Launch) | 4 | 29.11. | 5 | 06.12. | keine ID | **warten** |
| 166 | Stefan Richter | Jahr (Launch) | 5 | 29.11. | 5 | 06.12. | keine ID | **warten** |
| 185 | Sven Wikgolm | Jahr (Launch) | 5 | 29.11. | 5 | 06.12. | Main + Scalp drin (ID 7437929094 per Namensabgleich, eindeutig) | **warten** |
| 207 | Benjamin Radtke | Monat | 5 | 30.11. | 4 | 07.12. | keine ID | **warten** · neu seit 02.12. |
| 230 | Aleksandra Mitrovic | Jahr (Launch) | 5 | 30.11. | 4 | 07.12. | keine ID | **warten** · neu seit 02.12. |
| 255 | Edgar Sturm | Jahr (Launch) | 5 | 01.12. | 3 | 08.12. | Main + Scalp drin (ID 8225271014 per Namensabgleich, eindeutig) | **warten** · neu seit 02.12. |

### Selbst gekündigt, Laufzeit abgelaufen, nie entfernt (34)

| id | Name | Abo | gekündigt am | bezahlt bis | Tage drüber | Telegram | Vorschlag |
|---|---|---|---|---|---|---|---|
| 463 | Lisa Marie Unterthurner | Monat | 23.09. | 26.09. | 69 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 461 | Wolfgang Menzel | Monat | 28.09. | 30.09. | 65 | Main drin, Scalp raus | **entziehen** (über den Job, ohne Sperre) |
| 470 | Arnit Ademi | Monat | 24.09. | 01.10. | 64 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 439 | Volker Guhr | Monat | 18.09. | 02.10. | 63 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 475 | Manuela Burkart | Monat | 26.09. | 03.10. | 62 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 441 | Andreas Baumgartner | Monat | 30.09. | 06.10. | 59 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 369 | Piotr Jagiello | Monat | 28.09. | 08.10. | 57 | Main + Scalp drin (ID 7976101910 + 8687888003 per Namensabgleich, eindeutig, zwei Accounts) | **entziehen** (über den Job, ohne Sperre) |
| 445 | Heinz Bader | Monat | 15.09. | 12.10. | 53 | Main drin, Scalp raus | **entziehen** (über den Job, ohne Sperre) |
| 484 | Denijal Gredelj | Monat | 06.10. | 13.10. | 52 | Main drin, Scalp raus | **entziehen** (über den Job, ohne Sperre) |
| 460 | Dennis Nisius | Monat | 18.10. | 25.10. | 40 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 351 | Nicola Chinouda | Monat | 28.09. | 28.10. | 37 | Main + Scalp drin (ID 1546075534 per Namensabgleich, sehr wahrscheinlich) | **entziehen** (über den Job, ohne Sperre) |
| 489 | Christoph Heel | Monat | 03.10. | 30.10. | 35 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 479 | Kai Kulik | Jahr (mtl.) | 02.11. | 05.11. | 29 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 491 | Sebastian Schupp | Monat | 14.10. | 05.11. | 29 | Main drin, Scalp raus | **entziehen** (über den Job, ohne Sperre) |
| 490 | David Kutschereiter | Monat | 21.11. | 28.11. | 6 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) |
| 494 | Gabriel Nyeste | Monat | 23.11. | 30.11. | 4 | Main drin, Scalp drin | **entziehen** (über den Job, ohne Sperre) · neu seit 02.12. |
| 428 | Josef Zierhofer | Monat | 21.09. | 26.09. | 69 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 297 | Thomas Nenning | Monat | 20.09. | 01.10. | 64 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 342 | Inna Frank | Monat | 25.09. | 02.10. | 63 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 346 | Rene Hofer | Jahr (mtl.) | 01.10. | 03.10. | 62 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 287 | Julian Ellmaier | Monat | 05.10. | 06.10. | 59 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 374 | Andreas Komuth | Monat | 07.09. | 06.10. | 59 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 423 | Tom Leon Alegre | Monat | 15.10. | 21.10. | 44 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 425 | Tobias Walter | Monat | 01.10. | 24.10. | 41 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 43 | Luca Krauss | Jahr (Launch) | 02.10. | 28.10. | 37 | ID bekannt, nicht in den Gruppen | **entziehen** (nur DB + Close, in Telegram nicht drin) |
| 114 | „Fa Sauer“ (herr-sauer@…) | Jahr (Launch) | 03.10. | 28.10. | 37 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 306 | Belmin Dizdarevic | Monat | 22.10. | 01.11. | 33 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 226 | Christian Vitacca | Monat | 22.10. | 05.11. | 29 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 372 | Alexander Trumpes | Monat | 29.10. | 05.11. | 29 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 387 | Kevin Adams | Monat | 02.11. | 09.11. | 25 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 419 | Johann Schnoor | Monat | 27.10. | 20.11. | 14 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 61 | Robert Piskorski | Monat | 25.11. | 28.11. | 6 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 216 | Max Ingrisch | Monat | 22.11. | 29.11. | 5 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar |
| 282 | Hakan Secerli | Monat | 13.11. | 01.12. | 3 | keine ID | **entziehen** (DB + Close) · Telegram **von Hand**, falls auffindbar · neu seit 02.12. |

- Krauss (43): In der DB steht eine Telegram-ID, Telegram kennt sie in keiner der beiden Gruppen.
- Sauer (114): Unter demselben Nachnamen zahlt Dr. Hartmut Sauer (id 234, andere Mail). Möglich, dass 114 dessen altes, gekündigtes Zweitkonto ist. Die DB-Sperre von 114 berührt 234 nicht.
- Jagiello (369): zwei Telegram-Accounts mit seinem vollen Namen, beide in beiden Gruppen. Beide würden entfernt.

### Nicht anfassen

Max' eigenes Konto (30), Ina Herrmann (31) und Rico Andres (49, Team/Lifetime), Felix Roth (77) und Norbert Block (201, Jahresabo bis Juli 2027, Ablefy bucht seit der Kündigung nicht mehr ab), Max Steinauer (10), Alexander Orthober (11).

### Grenze der Aussage

„Keine ID" heißt nicht „nicht drin". Der Bot kennt 440 Telegram-IDs aus Beitritten, 310 davon gehören zu keinem Konto, 298 davon sitzen in Main. 323 Konten haben keine Telegram-ID. Zuordnen lässt sich nur, wer in Telegram mit Klarnamen auftritt. Wer nie der Scalp-Gruppe beigetreten ist, taucht im Journal gar nicht auf.

## 1c) Andreas Stiefel (Ablefy-Bestellung 16528473)

Nur Stand, nichts geändert.

- **Konto:** id 241, `harry19851985@gmail.com`. In Close heißt der Lead „Harry weinford", in der Haupt-DB „Max Mustermann", bei Ablefy zahlt „Andreas Stiefel". Telegram „🏴‍☠️ 5 ounce Ruffy" @Ruffy_D_Luffy, ID 5262385422.
- **Abo:** Launch-Jahresabo, SEPA, 6/12 Raten bezahlt, letzte am 03.12. (fällig 30.11.). Bei Ablefy gibt es kein Kündigungs-Event, nächste Rate 29.12.
- **Bei uns:** Copytrading-DB `cancelled`, inaktiv seit **03.12. 12:02 UTC**. Telegram Main und Scalp `left`. Close „Inaktiv", Entzug 03.12. Auf „aktiv" steht nur der Kauf in der Haupt-DB (`ablauf_status aktiv`, Rate 7 offen), weil Ablefy nicht gekündigt hat.
- **Verlauf:** Kündigung zum 29.06.2027 (Zeile 6) → Sofort-Kick durch Luis am 27.11. → SEPA-Rate am 30.11. löst die Auto-Reaktivierung aus (neuer Link per Mail) → Luis deaktiviert um 08:00 UTC erneut → Zahlungseingang am 03.12. 11:17 UTC reaktiviert wieder → Luis deaktiviert um 12:02 UTC erneut.
- **Risiko:** Zieht Ablefy am 29./30.12. noch einmal, wird er wieder automatisch freigeschaltet und bekommt einen neuen Einladungslink.

## Vorschlag für Schritt 2 (nach Freigabe, wie am 02.12.)

Alle ohne Sperre (`kulanz`), Sicherung vorher, Close per Sync nachziehen.

1. **Über den Job aus Main + Scalp entfernen (19 Konten, 20 Telegram-Accounts):** Vasic 467, Pedevilla 153, Ebner 174 (Zahlungsausfall) · Unterthurner 463, Menzel 461, Ademi 470, Guhr 439, Burkart 475, Baumgartner 441, Bader 445, Gredelj 484, Nisius 460, Heel 489, Kulik 479, Schupp 491, Kutschereiter 490, Nyeste 494, Jagiello 369 (zwei Accounts), Chinouda 351 (Selbst-Kündiger).
2. **Nur DB + Close sperren, Telegram offen (31 Konten):** 13 Zahlungsausfälle ohne ID (135, 139, 165, 196, 225, 272, 329, 370, 371, 379, 380, 392, 420) und 18 Selbst-Kündiger ohne ID (43, 61, 114, 216, 226, 287, 297, 306, 342, 346, 372, 374, 387, 419, 423, 425, 428, 282).
3. **Warten (9):** 84, 94, 99, 115, 166, 185, 207, 230, 255. Frist endet 06.12. bis 08.12.
4. **Aufräumen:** Job-Zeile 47 (Rosin) schließen, damit ihn niemand von Hand entfernt.

Bei Pedevilla, Ebner, Jagiello und Chinouda stammt die ID aus dem Namensabgleich (voller Name bzw. seltener Nachname, kein Namensvetter unter den Konten). Chinouda ist die schwächste Zuordnung: Der Telegram-Account heißt nur „Chinouda".

## Plan für die Lücke (Schritt 3, gebaut wird nach Freigabe)

**Empfehlung: ein täglicher Abgleich legt die Entzugs-Zeilen an, der Webhook bleibt unangetastet.** Grund: Die Abgleich-Logik ist dreimal gegen echte Daten geprüft (11.09., 02.12., heute), sie fängt auch verlorene Events und Zahlungsfehler ohne REVOKE (Fall Gombocz), und am Zahlungsweg des Dashboards ändert sich nichts.

**Teil A, `check_nichtzahler.py` v4 (die zwei Schwächen):**
1. Vorauswahl ohne den Filter auf `access_valid_until`. Geprüft werden alle aktiven Konten außer Lifetime/Intern.
2. Eine Zahlung nach einer Kündigung zählt: bezahlt bis zur nächsten Rate (Fehlalarm Scharfenberg entfällt).
3. Logik als importierbare Funktionen, Ausgabe zusätzlich als JSON, Spalte „pausiert seit / Tage".

Beides ist im Lese-Skript dieses Laufs schon umgesetzt und gegen die Sicherung vom 02.12. geprüft.

**Teil B, neuer Abgleich `nichtzahler_abgleich.py` (Server 2, täglich 08:45 UTC, zehn Minuten vor dem Ablauf-Job, Dry-Run als Standard):**
1. Für jedes aktive Konto mit Ablefy-Pause oder Zahlungsfehler ohne spätere Zahlung und ohne offene Zeile: Zeile in `scheduled_access_revocations` mit `mode kulanz`, `source zahlungsausfall`, `revoke_at` = Pausentag + 7 Tage.
2. Zahlt der Kunde in der Frist, wird die Zeile zurückgezogen (`aborted_paid`).
3. DM an Max bei jeder neuen Zeile („pausiert seit …, Entzug am …"). Close zeigt das Entzugsdatum über den bestehenden Sync.
4. Stichtag beim Einführen: nur Pausen ab dem Starttag. Der Altbestand läuft über Schritt 2, nicht automatisch.

**Teil C, drei kleine Änderungen am Ablauf-Job `revoke_access_daily.py`:**
1. Vor dem Entfernen prüfen, ob seit dem Anlegen der Zeile eine Zahlung kam. Dann abbrechen statt entfernen.
2. Ohne Telegram-ID trotzdem DB sperren und Einladungslink widerrufen, Zeile auf `needs_manual`. Heute passiert in dem Fall gar nichts.
3. Offene `needs_manual`-Zeilen schließen, wenn der Kunde reaktiviert wurde (Fall Rosin).

**Test und Einführung:** Trockentest auf einer DB-Kopie (Pause, Zahlung in der Frist, Pause ohne ID, SEPA, Kündigung mit späterer Zahlung, Doppel-Bestellung), Dry-Run auf dem Server, Sicherung, dann Timer an. Aufwand rund 2 bis 3 Stunden.

**Nicht im Plan, eigene Entscheidung:** Selbst-Kündiger ohne Support-Meldung könnte derselbe Abgleich mit einer zweiten Regel erfassen (Zeile zum Ablefy-Enddatum).

## Schritt 4: Wer hat am 02.12. die vier Konten deaktiviert?

**Luis**, über seinen Server-Zugang (`luis`, per `sudo`), als Bearbeitung von Support-Anfragen auf vorzeitige Entlassung.

| Konto | Deaktiviert (UTC) | Was war |
|---|---|---|
| Gregor von Held (311) | 02.12. 07:54 | Sofort-Kick schon am 30.11. 09:18. SEPA-Rate am 02.12. 06:43 löste die Auto-Reaktivierung aus, Luis deaktivierte erneut |
| Lukas Brändli (74) | 02.12. 08:28 | Support-Anfrage vom 01.12., Antwort „entlassen" 08:27. Erstattung 499,90 € am 04.12. |
| Fabian Abegglen (281) | 02.12. 09:09 | Support-Anfrage vom 01.12., Antwort „entlassen" 09:10. Erstattung 499,90 € am 04.12. |
| Nicole Munzinger (237) | 02.12. 08:00, erneut 03.12. 12:03 | Antwort „entlassen" 08:03. Ablefy buchte am 03.12. ab, Auto-Reaktivierung, Luis deaktivierte erneut |

**Belege:** SSH-Anmeldungen von `luis` am 02.12. zwischen 07 und 10 Uhr UTC (keine root-Anmeldung vor 13 Uhr). sudo-Protokoll mit Bann/Entbann-Aufrufen für die Telegram-IDs von Munzinger, Brändli und Abegglen sowie `sqlite3 copy_trading.db`. Support-Bot-Antworten mit Absender „Luis FCT" zu den genannten Zeiten.

## Nebenbefunde

1. **Reaktivierungs-Schleife bei vorzeitig Entlassenen.** Solange Ablefy nicht gekündigt ist, löst jede weitere Abbuchung die Auto-Reaktivierung aus: Konto aktiv, Entbannung, neuer Einladungslink per Mail. Seit 30.11. sechsmal passiert: Stiefel (2×), Schulz (2×), von Held, Munzinger. Luis hat jedes Mal von Hand wieder deaktiviert. Nächste Termine: Raten Ende Dezember.
2. **Dieselbe Schleife bei Chargebacks.** Krüger (261) wurde am 04.12. 06:54 UTC reaktiviert und 15 Sekunden später per Chargeback wieder gesperrt. Der neue Einladungslink ging trotzdem raus und ist nicht widerrufen.
3. **Nicht dokumentierte Eingriffe seit 20.11.** (weder Logbuch noch Wissensbasis, nichts auf dem Git-Server): Sofort-Kicks Schulz (20.11.), Leibinger (25.11.), Stiefel (27.11.), von Held (30.11.), Jäkel (01.12.), Munzinger, Brändli, Abegglen (02.12.), Hodzic (04.12.) sowie die Job-Zeilen 36 bis 38 und 48. Die Sofort-Kicks liefen über eigene Telegram-Aufrufe statt über den Ablauf-Job.
4. **Brändli (74)** steht in der CLAUDE.md als Team-Konto („Intern"), war aber zahlender Kunde mit Erstattung. Nicht geprüft, was stimmt.
