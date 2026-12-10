# FCT Copytrading
> ↩ [[CLAUDE|Life OS]] · [[FCT/CLAUDE|FCT]]

Live-Produkt mit zahlenden Kunden: Max Steinauers Levex-Trades werden als **Signale** in eine bezahlte Telegram-Gruppe gepostet (Phase 1, live seit 28.06.2026) und sollen in Phase 2 **automatisch auf Kundenkonten gespiegelt** werden (Bot-Core fertig, Kundenseite bewusst nicht freigeschaltet — **Phase 2 ist aktuell nicht geplant**, Entscheidung Max 28.10.2026). Dazu ein Kunden-Dashboard (Registrierung, Setup, Support) und die Kündigungs-/Zugangs-Automatik.

**Dieser Ordner ist die Werkbank** — Code, Scripts, Anleitungen, Git-versioniert. Das System läuft auf Server 2 (`178.105.135.197`). Gesamtbild aller FCT-Systeme → `FCT OS/(C) Systemlandkarte FCT.md`.

**Einstieg für jede Session:**
- [[(C) Wissensbasis Copytrading]] — Kündigungs-Termine, Kick-Fälle, API-Fallen, Betriebsfakten (vor jeder Kundenaktion nach dem Namen suchen)
- [[(C) Logbuch Copytrading]] — Session-Protokoll, neueste Einträge oben
- [[COMMANDS]] — Server- und Management-Befehle
- [[(C) Aufräumen — Schutzliste]] — vor jedem Löschen/Verschieben lesen

## Claudes Rolle

Claude ist Co-Entwickler für den gesamten Copy Trading Bot. Konkret:

- Architektur planen (Trade-Mirroring, Account-Verknüpfung, Skalierungslogik)
- Bot-Core entwickeln (Trades kopieren, Echtzeit Trade Management, proportionale Skalierung)
- User-System bauen (Registrierung, Affiliate-Link, Account-Verknüpfung)
- Dashboard entwickeln (Profit-Tracking, Trade-Übersicht für Nutzer)
- Testing und Launch begleiten
- Sicherstellen, dass das System zuverlässig und sicher ist — hier geht es um echtes Geld anderer Leute

Wenn eine Session abdriftet ohne sich Richtung fertigem Produkt zu bewegen, mich zurückschubsen: "Was ist der nächste konkrete Schritt damit der Copy Trading Bot live geht?"


## Tech-Stack

| Komponente | Technologie |
|-----------|------------|
| Sprache | Python 3.11+ (asyncio) |
| Datenbank | SQLite (WAL Mode, shared zwischen Bot + Dashboard) |
| Dashboard | FastAPI + Jinja2 Templates |
| HTTP Client | aiohttp (REST API) |
| WebSocket | websockets (Levex Stream) |
| Frontend | Vanilla JS + Chart.js |
| Hosting | Hetzner VPS (CX22, Ubuntu) |
| Services | 2× systemd (copy-trading-bot + copy-trading-dashboard) |
| Alerts | Telegram Bot API |
| Exchange | Levex (Copy Trading API) |


## Architektur-Überblick

```
Levex WebSocket ──→ listen.py ──→ parser.py ──→ execution.py ──→ REST API ──→ Kunden-Accounts
                                       │                ↓
                                       │           database.py (SQLite)
                                       │                ↓
                                       │      Dashboard (FastAPI) ──→ Browser
                                       │
                                       └──→ signal_bot.py ──→ Telegram Paid Gruppe (alle Signale)
                                                    └──→ Telegram Free Gruppe (gefiltert)
```

**Bot-Core** (`01 Bot-Core/`): WebSocket Listener → Event Parser (14 Actions) → Execution Engine → REST Orders auf Kunden-Accounts. Pro Kunde eine separate WebSocket-Verbindung für Live-Balance-Tracking.

**Dashboard** (`03 Dashboard/MVP 1.0/`): FastAPI-App mit Login, Registrierung, 3-Schritt Setup-Wizard, Live-Dashboard (Equity Chart, Positionen, P&L), Support, Einstellungen, Legal Pages. Frontend pollt `/api/live` alle 10 Sekunden. Zwei Product-Tiers: Paid Signals (Dashboard Light), Copy Trading (volles Dashboard).

**Signal Bot** (`01 Bot-Core/signal_bot.py`): Hängt sich an den Parser-Event-Stream, formatiert Signale und postet sie in Telegram-Gruppen (Paid: alle Events inkl. Management). Zusätzlich Marketing-Channel: profitable Trades (>8%) + wöchentliche/monatliche Summaries in Max' allgemeine Community.


## Aktueller Status

> **Zuletzt aktualisiert:** 2026-12-10 — **Ja von Max W. („ohne Kremser-Zeile“), ausgeführt 10:31 UTC:** Maier (146) und Loose (364) über den Job aus Main + Scalp entfernt (Zeilen 112 + 113, ohne Sperre, `left`/`left` unabhängig zurückgelesen), Kroczek (211) war schon draußen, sein noch gültiger Link vom 30.11. ist widerrufen (Zeile 114). Alle drei `cancelled`, Links ungültig, nicht auf der Blocklist. Ochsendorf (58): nichts mehr zu tun (Link seit 09.12. widerrufen, in den Gruppen nicht zuzuordnen). **Kremser, Rudolph, Lorenz sind keine Entlassenen (Max W.):** Ablefy-Bestellungen nicht beenden, von allen Listen zum Beenden genommen (Notion-Übergabe, Wissensbasis, Offene Punkte); **Kremsers Zeile 48 zum 28.12. bleibt.** Neu: festes Prüf-Skript `(C) pruefe_mitglieder.py` (Token-Regel 09.12.). Sicherung `/root/backup-maier-loose-kroczek-20261210/`. Details: Logbuch 2026-12-10 (2). Davor 2026-12-09 (4) — **Vier Entscheidungen Max W. festgehalten (nichts ausgeführt, nichts am Server geändert):** (1) Rücklastschrift sperrt weiter sofort, ohne Frist, nichts ändern. (2) **Bot-Token:** Lese-Skripte laden die `.env` des Bots nur noch über ein festes Prüf-Skript im Projektordner, das den Token benutzt und nie ausgibt (Wissensbasis 🔑 REGEL; ⚠️ für Mitglieder-Abfrage und Link-Prüfung gibt es noch kein festes Skript, vor der nächsten Abfrage erst bauen). (3) Die Telegram-Namen von Teller und Hamacher werden nicht weiter verfolgt. (4) Den ersten Lauf des Kündiger-Schritts am 10.12. sehen Max und Claude nicht gemeinsam an, Max sieht die Meldung im Kurz-Check (der Abgleich schickt nur bei einer Änderung oder einem Abbruch eine Nachricht). **⚠️ Maier (146) und Loose (364) bleiben, bis Alex antwortet.** Details: Logbuch 2026-12-09 (4). Davor am selben Tag — **Entscheidung Max W. zu den elf Chargeback-Konten ausgeführt (14:00 UTC):** Mann (158) und Karl (394) über den Job aus Main + Scalp entfernt (Zeilen 107 + 108, ohne Sperre, `left`/`left` gegengelesen), Links von Ochsendorf (58), Krüger (261), Niedergesäß (279) widerrufen (Zeilen 109 bis 111, `needs_manual`). **⚠️ Maier (146) und Loose (364) NICHT anfassen: beide sitzen noch in Main + Scalp, Max klärt mit Alex** (Maier: außerhalb von Ablefy gezahlt? Loose: aktive Accelerator-Betreuung). Franz, Dogan, Lopez Riechmann, Huisman bleiben, wie sie sind. Max fragt Alex nach den Telegram-Namen von Teller und Hamacher (am selben Tag aufgehoben, siehe oben). Die Haupt-DB-Lücke (zurückgegebene Raten als bezahlt) bearbeitet der Mahnwesen-Chat, hier nichts zu tun. Sicherung `/root/backup-chargeback-konten-20261209/`. Details: Logbuch 2026-12-09 (3). Davor am selben Tag — **Paket ausgeführt (Ja von Max W.):** Teller (118) und Hamacher (335) über den Job, Zeilen 105 + 106 `needs_manual`, beide Links widerrufen (sie waren schon verbraucht), Konten jetzt `cancelled`. **Kündiger-Schritt scharf seit 13:02 UTC** (Check v5, Abgleich mit `--kuendiger`, Test am Zielort 167/167, Probe 0 neue Zeilen, Repo und Server gleich); **erster Lauf Do 10.12. 08:45 UTC (12:45 Uhr Dubai), Max und Claude sehen ihn zusammen an (am selben Tag aufgehoben, siehe oben).** Sicherung `/root/backup-kuendiger-schritt-20261209/`. **Elf weitere Chargeback-Konten gelesen (nichts geändert), ⚠️ Entscheidung Max offen:** vier sitzen mit vollem Namen in Main + Scalp (Maier 146, Mann 158, Karl 394; Loose 364 mit aktiver Accelerator-Betreuung), drei Links sind noch gültig (58, 261, 279), vier bleiben unklar (299, 300, 345, 404); Liste und Vorschlag in der Wissensbasis (📋 ELF CHARGEBACK-KONTEN). Max beendet die Ablefy-Bestellungen von Sandke, Teller, Hamacher vorerst nicht und fragt Alex nach Hamachers Telegram-Namen. Neu: Ob ein Einladungslink noch gültig ist, zeigt die Vorschauseite bei Telegram (Wissensbasis 🔗). Nebenbefund für FCT OS: drei zurückgegebene Raten stehen in der Haupt-DB noch als bezahlt. Details: Logbuch 2026-12-09 (2). Davor am selben Tag (Stand vor dem Ja) — **Drei Konten aus Alex' Nachricht gelesen und Kündiger-Schritt gebaut (nichts installiert, niemand entfernt, nichts in die DB geschrieben; beides wartet als ein Paket auf Max' Ja):** Sandke (75) ist seit 02.12. draußen (heute `left`/`left`). Teller (118) und Hamacher (335) sind seit 08.07. bzw. 18.08. per Chargeback gesperrt, ohne Telegram-ID, ohne Zeile, mit hinterlegtem Einladungslink; in den Gruppen ist keinem ein Account sicher zuzuordnen (Namensregel nicht erfüllt). Vorschlag: je eine Zeile für Teller und Hamacher über den Job (widerruft den Link, Ergebnis `needs_manual`), die drei Ablefy-Bestellungen beendet Max. **Kündiger-Schritt:** `check_nichtzahler.py` v5 und der Abgleich mit Schalter `--kuendiger` liegen im Repo, Trockentest 167/167 (lokal + Server 2), Probelauf auf echten Daten: heute 0 neue Zeilen (alle sechs Ablefy-Kündiger haben schon eine Zeile). **⚠️ Repo ist bei drei Dateien neuer als Server 2** (dort weiter Check v4 und der Abgleich ohne Kündiger-Schritt); Schritte zum Scharfschalten oben in der Plan-Datei. Logs 09.12.: Abgleich 08:45 UTC ohne neue Zeile, Job 08:55 UTC „Nichts faellig“. Nebenbefund: Der Chargeback-Webhook entfernt nur aus Main und widerruft keinen Link; 13 Chargeback-Konten ohne Telegram-ID haben nie eine Zeile bekommen (Wissensbasis). Details: Logbuch 2026-12-09. Davor 2026-12-08 — **Erster scharfer Lauf sauber (nur gelesen):** Abgleich 08:45 UTC ohne neue Zeile (Altbestand 9 nur Meldung), Job 08:55 UTC nur Moumin (Zeile 36, `kicked`/`kicked`). **Usemann (96) hat am 07.12. nachgezahlt und ist von selbst reaktiviert** (neuer Link, Close „Aktiv“, Zeile 45 vom Job geschlossen; weiter keine Telegram-ID). **Atay (502) fehlt weiter auf Server 1 und in Close**, seine Lastschrift ist noch nicht bestätigt. Neue Zeile 104 (Sczygiol, 27.12., `support`) stammt nicht aus dieser Sitzung. Details: Logbuch 2026-12-08. Davor 2026-12-07 — **Nichtzahler-Automatik SCHARF (Ja von Max W., 10:11 UTC):** auf Server 2 installiert (`/home/botuser/scripts/`: Check v4, Abgleich, neuer Ablauf-Job, Testskript; Test dort 105/105), `nichtzahler-abgleich.timer` eingeschaltet, erster Lauf Di 08.12. 08:45 UTC, danach der Job um 08:55 UTC; laut Probelauf 0 neue Zeilen, fällig nur Moumin (Zeile 36). Sicherung `/root/backup-nichtzahler-automatik-20261207/`, Zurückschalten in der Wissensbasis. **Scharfenberg (292): Zeile 103 zum 13.12., `kulanz`, Telegram-ID `152699855` über die Namensregel nur in der Zeile. ⚠️ Prüfung gegen Ablefy am 12.12. (geplante Aufgabe, Sa 18:00 Uhr Dubai), Ergebnis an Max vor dem Job am 13.12.** ⚠️ Am 08.12. nach 09:00 UTC die Logs des ersten scharfen Laufs ansehen (geplante Aufgabe `erster-scharfer-lauf-08-12`, Di 13:10 Uhr Dubai, nur lesend; Ja von Max W. am 07.12.). Kündiger-Schritt: eigener Schritt mit eigenem Ja, nicht heute (Max W.). Details: Logbuch 2026-12-07 (2). Davor am selben Tag: **Probelauf vor dem Scharfschalten wiederholt (Stichtag 05.12., nur gelesen, nichts installiert, nichts geändert):** Der erste scharfe Lauf fasst niemanden neu an (Abgleich 0 neue Zeilen, 9 Altbestand nur als Meldung; neuer Job am 08.12. nur Moumin, Zeile 36). Zu dem Zeitpunkt war die Automatik noch nicht scharf. Job vom 06.12. sauber (Mentzer `kicked`, Quinke + Baur `left`). Scharfenberg (292) hat am 06.12. erneut gekündigt (zum 13.12.), Zeile 103 seit 07.12. (siehe oben). Berkan Atay (502) ist ein Neukunde vom 06.12., SEPA-Lastschrift läuft, die Haupt-DB legt ihn erst nach der Bestätigung durch Ablefy an. Von Held ist nicht zurückgekommen; für die fünf weiter Belasteten liegt kein Kündigungs-Event vor. ⚠️ Rudolph (213) am 05.12. von Hand entfernt, bei Ablefy nur „Kündigung vorgemerkt“, nächste Rate 29.12. Details: Logbuch 2026-12-07. Davor 2026-12-04 — **Prüfung auf Wiederaufnahme (Auftrag Max W., nur gelesen, nichts geändert):** alle 16 offenen Zeilen und alle 68 seit 02.12. entzogenen Konten gegen die Ablefy-Events geprüft, Gegenprobe gegen die Zahlungen der Haupt-DB: keine offene Zeile mit Wiederaufnahme oder Zahlung nach der Kündigung, nichts zurückgezogen; unter den Entzogenen der Nichtzahler-Aktion niemand. ⚠️ Fünf vorzeitig Entlassene werden von Ablefy weiter belastet (Hodzic 155, Munzinger 237, Schulz 238, Stiefel 241, von Held 311). **Entscheidung Max W.: nicht wieder freischalten, Ablefy-Bestellungen beenden** (⚠️ durch Max in Ablefy offen, Frist vor dem 28.12.; es sind genau diese fünf, geprüft über alle nicht aktiven Konten; von Held kommt voraussichtlich um den 05.12. noch einmal zurück, wenn seine Lastschrift vom 02.12. bestätigt wird). ⚠️ Kremser (125, Entzug 28.12.) hat bei Ablefy kein Kündigungs-Event, nächste Rate 28.12. Entschieden: Mentzer (Zeile 33) bleibt `permanent`; Plan für die Ablefy-Kündiger „einverstanden wie empfohlen“, Bau erst nach dem Scharfschalten mit eigenem Ja. **Montag 07.12.: Probelauf (Stichtag 05.12.), dann Max' Ja.** Davor am selben Tag: **Schenk (420) entfernt, Zeile für Schnell, Plan für Ablefy-Kündiger (Ansage Max W., nichts gebaut, nichts installiert):** Schenk ↔ `8288319595` nach Max' Wort („420 ja, wenn weder 418 noch 419 Marco heißt“; 418 Öznur, 419 Johann) um 18:45 UTC über den Job aus Main + Scalp entfernt (Zeile 81, gegengeprüft `left`/`left`). Francisco Schnell (487): Zeile 102 zum 16.12., `kulanz`. **⚠️ Scharfenberg (292): KEINE Zeile, er hat sein Abo am 13.11. wieder aufgenommen und zahlt; Check v4 meldete ihn fälschlich als Kündiger.** Plan, wie der Abgleich Ablefy-Kündiger selbst als Zeile anlegt und meldet: [[09 Iteration Logs/(C) Plan Kündiger-Zeilen im Abgleich 2026-12-04]] (wartet auf Max' Ja; Empfehlung: eigener Schritt nach dem Scharfschalten). Stand 18:42 UTC: kein Ablefy-Kündiger ohne Zeile in den nächsten 30 Tagen. Kulik und Hofer: nichts zurücknehmen, Max klärt die Call-Frage mit Alex. Sicherung `/root/backup-nichtzahler-20261204/copy_trading_vor_schenk_1844.db`. **Montag 07.12.: Probelauf (Stichtag 05.12.), dann Max' Ja.** Davor am selben Tag: **Vier bestätigte Treffer entfernt, Zeilen für Quinke + Baur, Stichtag 05.12. (Ansage Max W., nichts installiert, Automatik weiter nicht scharf):** Trandafilovic (272), Maciukaitis (370), Trumpes (372), Zierhofer (428) nach Prüfung der zwei Bedingungen von Max W. über den Ablauf-Job aus Main + Scalp entfernt (18:03 UTC, ohne Sperre, gegengeprüft `left`/`left`, Zeilen 74, 76, 92, 98). ⚠️ Schenk (420) NICHT entfernt: zweite Bedingung nicht eindeutig (419 Schnoor und 418 Cakir im selben Zeitfenster angelegt), wartet auf ein Wort von Max. Quinke (383 = `265501241`, von Max bestätigt) und Baur (495): Entzugs-Zeilen 100 + 101 zum 06.12., `kulanz`, führt der Job am So 06.12. 08:55 UTC aus. Die übrigen 28 ohne Telegram-ID bleiben laut Max, wie sie sind („Von Hand entferne ich niemanden“). Stichtag der Automatik im Repo auf 05.12. gesetzt (Test 105/105). Geklärt: Selbst-Kündiger nur bei Ablefy erzeugen keine Zeile, der neue Abgleich findet sie auch nicht selbst (Vorschlag: erweitern, Entscheidung Max offen); Kulik und Hofer haben selbst gekündigt (kein Zahlungsausfall), Julen (94) hat aktive Betreuung und Copytrading getrennt gekauft, keine Regel „Copytrading gehört zur Betreuung“ gefunden. ⚠️ Offen: Scharfenberg (292, bis 13.12.) und Schnell (487, bis 16.12.) selbst gekündigt ohne Zeile. Sicherung `/root/backup-nichtzahler-20261204/copy_trading_vor_ids_1759.db`. Davor am selben Tag: **Arbeitsliste für die 33 Konten ohne Telegram-ID + Probelauf der Automatik (nur gelesen, niemand entfernt, nichts installiert):** [[09 Iteration Logs/(C) Arbeitsliste Telegram von Hand 2026-12-04]]: kein Account erfüllt die Namensregel, fünf mittlere Treffer (272, 370, 372, 420, 428), 11 schwach, 17 ohne Treffer; ⚠️ „Dr. Hartmut Sauer“ ist Konto 234 (zahlt), nicht „Fa Sauer“ (114). Max bestätigt Treffer als „Konto = Telegram-ID“, entfernt wird danach über den Job. Probelauf auf Server 2 mit echten Daten: der erste scharfe Lauf würde niemanden neu anfassen (Abgleich 0 Zeilen, Job bis 08.12. nur Mentzer + Moumin), ⚠️ am Montag vor Max' Ja wiederholen. Geklärt: Kulik (479) war mit, Hofer (346) ohne Telegram-ID unter den 50; nach Nachzahlung kommt von selbst ein neuer Einladungslink. Max W. meldet sich ab Di 08.12. wegen der zehn Wartenden, keine geplante Prüfung. ⚠️ Offen: Quinke (383) und Baur (495), selbst gekündigt, Laufzeitende 06.12., ohne Entzugs-Zeile. Davor am selben Tag: **Nichtzahler-Automatik gebaut und trocken getestet, auf dem Server NICHT installiert:** `check_nichtzahler.py` v4, neuer täglicher Abgleich `nichtzahler_abgleich.py` (Zahlungsausfall → Zeile mit 7 Tagen Frist), drei Änderungen am Ablauf-Job, Timer-Dateien, Testskript (105/105, lokal + Server 2, dazu Vergleich auf der DB-Kopie). ⚠️ `revoke_access_daily.py` im Repo ist damit neuer als auf dem Server, scharf erst nach Max' Ja (geplant 07.12.). Zehnter Wartender gefunden: Seidel (305), Frist 09.12. Davor am selben Tag: **Nichtzahler-Entzug nach Freigabe Max W.:** 19 Konten (20 Telegram-Accounts) über den Ablauf-Job aus Main + Scalp entfernt (Zeilen 49–68, gegengeprüft `left`/`left`), 31 Konten ohne Telegram-ID nur in der DB gesperrt (Zeilen 69–99 `needs_manual`), 33 Einladungslinks widerrufen (inkl. Usemann, Sardi), Rosins Zeile 47 geschlossen, alles ohne Sperre; Close per Sync nachgezogen (16:22 UTC) und für alle 50 geprüft. Sicherung `/root/backup-nichtzahler-20261204/`. ⚠️ Offen: 33 Konten „von Hand" in Telegram suchen (Namen in der Wissensbasis), neun Wartende ab 08.12. erneut prüfen, Automatik (täglicher Abgleich) scharf erst nach Max' Ja am 07.12. Davor am selben Tag: Lese-Lauf über alle offenen Fälle ([[09 Iteration Logs/(C) Nichtzahler-Check 2026-12-04]]): Rosin zahlt seit 03.12. wieder, „Günther Jauch" = Paul Kremser (zahlt, Kündigung 28.12.), Stiefel bei uns seit 03.12. deaktiviert, bei Ablefy nicht gekündigt; die vier Deaktivierungen vom 02.12. kamen von Luis (Support, vorzeitig entlassen). Neue Regeln von Max W. in der Wissensbasis: Token nur in Lese-Skripten, Namensregel für per Namen gefundene Telegram-IDs. Davor 2026-12-02 — Nichtzahler-Check + Entzug für neun Kunden (Freigabe Max W.): Sandke, Eisenblätter, Mathies, Normen Richter, Schlag, Aschenbrenner über den Ablauf-Job aus Main + Scalp entfernt (ohne Sperre, `left`/`left` gegengeprüft, Zeilen id 39–44); Usemann, Sardi, Rosin ohne Telegram-ID nur in der DB gesperrt (Zeilen 45–47 `needs_manual`), ⚠️ Telegram-Entfernung von Hand durch Max offen. Close für alle neun „Inaktiv" (Sync 13:31 UTC, direkt geprüft). Sicherung `/root/backup-nichtzahler-20261202/`. Gesamtlauf: 22 weitere Zahlungsausfälle + 32 abgelaufene Selbst-Kündiger (13 nachweislich noch in den Gruppen) → Entscheidung Max offen. Davor 2026-11-21 — USDC-Filter **deployt + live** (Server 2, Bot-Neustart 11:18 UTC, Server-Test 40/40): USDC-Paare = Max Steinauers private Trades (Ansage Max W.), werden am Eingang verworfen (`bot_types.is_private_pair` + `websocket_client.py`), Master-Balance wieder in USDT; Sicherung des alten Stands `/root/backup-usdc-filter-20261121/`. Offen: Live-Test mit USDC-Limit-Order (Max S.); ⚠️ prüfen, ob alle 11 durchgegangenen BTCUSDC-Nachrichten in der Gruppe gelöscht sind. Am selben Tag: Bug `<0,1 %` im Signal-Bot behoben + deployt (`signal_bot.py` gibt `&lt;0,1 %` aus, vorher Telegram 400 und Signal fiel aus; Neustart 11:33 UTC, Sicherung `/root/backup-signal-html-20261121/`; echter Versand noch nicht beobachtet). Davor 2026-11-20 — Karl Gombocz (id 159) auf Ansage von Max W. permanent gebannt + Blocklist id 3 (Forderung abgeschrieben; über den Ablauf-Job, Zeile id 35); ⚠️ Ablefy-Order 16520012 beenden offen (Max W./Alex). Davor 2026-11-19 — Sofort-Kick Sven Löchelt (ohne Sperre; außerordentliche Kündigung § 314 BGB des Jahresabos, Ablefy-Order 16519573 zum 28.11. gekündigt, nichts offen bei Ablefy; ⚠️ schriftliche Bestätigung durch Max offen). Davor am selben Tag: Sofort-Kick Lihua Zou Stahr (ohne Sperre; Ablefy-Order 16930311 regulär zum 28.11. gekündigt, nichts offen; 9 bezahlte Tage verschenkt). Davor 2026-11-18 — Kündigung Enrico Schreiner erfasst (Monatsabo, Entzug 28.11., Zeile id 34; Ablefy sauber). Davor am selben Tag: Sofort-Kick Kristina Spleth (ohne Sperre; Ablefy vorzeitig zum 29.11. gekündigt, nichts offen; Grund: zu wenige Trades). Davor 2026-11-15 — Kündigung Marc Mentzer erfasst (Monatsabo, Entzug 06.12., Zeile id 33; Ablefy sauber). Miah (12.11.) + Reichard (14.11.) vom Job sauber ausgeführt. Davor 2026-11-13 — Kündigung Bernhard Grosser erfasst (Jahresabo, Entzug 28.06.2027, Zeile id 32). Davor 2026-11-11 — Kündigung Stephan Reichard erfasst (Monatsabo, Entzug 14.11., Zeile id 31; Ablefy sauber). Nasim Miah: Ablefy-Kündigung war am 29.10. doch eingegangen → Punkt erledigt, Kick 12.11. regulär. Davor 2026-11-10 — Sofort-Kick Nicole Heisner (ohne Sperre; Ablefy vorzeitig zum 01.12. gekündigt, 21 Tage Restlaufzeit verschenkt; Grund „alles kostenlos im Livestream"). Davor 2026-11-09 — Sofort-Kick Roman Marx (ohne Sperre; hatte nur bei Ablefy gekündigt und saß 21 Tage unbezahlt drin → Stufe-2-Lücke, Abgleich empfohlen). Davor am selben Tag: Kündigungen Stefanie Schulz (Zeile id 30) + Gregor von Held (Zeile id 29) erfasst, beide Jahresabo, Entzug 01.07.2027. Davor 2026-11-06 — Sofort-Kick Christian Stemme (Härtefall Panama, ohne Sperre; Ablefy vorzeitig zum 29.11. gekündigt; ⚠️ Erstattung der Rate vom 30.10. + Bestätigung durch Max/Alex offen). Davor 2026-11-05 — Sofort-Kick Ingo Dzialdowski (ohne Sperre, ID über Bot-Journal gefunden; Ablefy vorzeitig zum 04.12. gekündigt, Rate vom 05.11. zog aber noch → 29 Tage verschenkt). Davor 2026-11-02 — Sofort-Kick Marieke Böhm (ohne Sperre, Ablefy bereits vorzeitig zum 07.11. gekündigt, nichts offen). Davor am selben Tag — Signal-Bot: Abend-Übersicht geht nur noch raus, wenn Trades oder Limit-Orders offen sind (deployt, Bot läuft, Execution weiter aus). Davor 2026-10-31 — Kündigung Andreas Boon erfasst (Jahresabo, Entzug 28.06.2027, Zeile id 28; Merker: kündigt SEPA-Mandat an). Davor 2026-10-30 — Sofort-Kick Leon Scheuch (Härtefall, ohne Sperre; Ablefy gekündigt zum 29.11., ⚠️ Rückerstattung der Rate vom 30.10. durch Max offen). Davor 2026-10-29 — Zugangsstatus-Sync Server 2 → Server 1 **live** (Endpunkt `/api/internal/access-status`, `/root/copytrading_zugang_sync.py` auf Server 1, Cron 03:45 UTC): erster Lauf 463/466 zugeordnet, 457 Close-Leads mit „Copytrading Status/Tier/Entzug", 0 Fehler, 6 Abweichungen an Max. Team-Accounts (S2-IDs 10, 11, 13, 74, 160, 210) = „Intern". Davor: Kunden-Ausführung (Phase 2) abgeschaltet: `EXECUTION_ENABLED=false` deployt, Bot neu gestartet, Signale/Polling/Positions-Tracking laufen, 0 Kunden-Orders (vorher ~356 fehlschlagende pro Trade). Affiliate-Keys aus Bot-`.env`, Francescos Kunden-Key aus der DB entfernt. Copy-Trading-Einstieg im Dashboard geschlossen (`/signup|setup/copytrading` → umgeleitet, `validate-key` → 410), 12 Phase-2-Scripts nach `99 Archiv/Phase 2 Copytrading/`. Sicherung `/root/backup-phase2-20261029/`. Davor: NOMAD/Nikolai Günther permanent gebannt + Blocklist (⚠️ Ablefy-Order 16731481 noch auf pausiert → Max beenden). Davor: Kündigung Nasim Miah erfasst (Entzug 12.11., Zeile id 26; ⚠️ Ablefy-Kündigung durch Max offen, Karte zieht 11.11.). Davor 2026-10-28 — Chadlia Mami: Ablefy-Kündigung durch Max eingegangen, aber zum 28.11. → Rate 29.10. zieht noch, Auto-Reaktivierungs-Risiko bleibt (siehe Wissensbasis). Davor: Kündigungen Jakobs + Lauschke (Entzug 29.10. im Ablauf-Job) und Kicks Mami + Krenik aus Luis' Sessions in Wissensbasis + Logbuch nachgetragen (⚠️ Mami: Ablefy-Kündigung durch Max offen). Davor am selben Tag: `.claudian/` + `claudian-settings.json` komplett aus beiden Repos ausgeschlossen (Copytrading + FCT OS), beide Dateien aus dem Index entfernt; Luis' Auto-Commit hatte seine mitcommittet. Davor am selben Tag: Tägliches SQLite-Backup auf Server 2 installiert (03:30 UTC, verifiziert), CLAUDE.md aufgeteilt (Logbuch + Wissensbasis), Kopf auf Betriebsstand gebracht, Aufräumen vom 27.10. committet. Davor 2026-10-23: „Viktor Lachner" manuell entfernt (keinem Account zuordenbar). Details → [[(C) Logbuch Copytrading]].
> **Status:** In Betrieb. Signal-Gruppe (Main + Scalp) läuft, Kunden kaufen über Ablefy (Plan 610907 monatlich / 610909 Jahresabo mit monatlicher Abbuchung). Kündigungen werden im Support-Bot gemeldet, in der Wissensbasis erfasst und vom konsolidierten Ablauf-Job (`revoke-access-daily`, täglich 08:55) zum Laufzeitende ausgeführt — seit 28.09. statt 49 Einzel-Timern. Seit 07.12. legt davor der tägliche Nichtzahler-Abgleich (`nichtzahler-abgleich`, 08:45 UTC) bei Zahlungsausfall eine Entzugs-Zeile mit 7 Tagen Frist an, seit 09.12. auch für Ablefy-Kündiger eine Zeile zum Laufzeitende (Kündiger-Schritt). Session-Gate im Dashboard sperrt Gekündigte. AI-Support-Agent: Bausteine 1–3 gebaut (Mitschreiben, Wissensbasis, read-only Tools), Antworten noch nicht automatisiert.
> **Offen:** siehe „Offene Punkte" unten.

## Was läuft

- **Signal-Bot** (`01 Bot-Core/signal_bot.py`) — 10 Nachrichtentypen, Trade-Nummerierung, Debounce, deutsche Formatierung; postet in Paid-Gruppen; profitable Closes + Wochen-/Monats-Summaries in den Marketing-Channel (`-1001252595461`).
- **Bot-Core** — WebSocket-Listener, Parser (14 Actions), Execution Engine mit proportionaler Skalierung, Position-Mapping, Reconciliation, Pause/Resume. Technisch fertig, aber **seit 29.10. abgeschaltet** (`EXECUTION_ENABLED=false` in der Bot-`.env`, Code bleibt drin). Der Prozess läuft nur noch als Signal-Bot.
- **Dashboard** (`03 Dashboard/MVP 1.0/`, FastAPI, Port 8443, `dashboard.firstclass-trading.com`) — Payment-First-Onboarding (Ablefy-Checkout → `/welcome` → Telegram-Link), 2 Tiers (Paid Signals = Dashboard Light, Copy Trading = voll; Copy-Trading-Einstieg seit 29.10. geschlossen, `COPYTRADING_SETUP_ENABLED=False` in `auth_routes.py`), Session-Gate für Gekündigte, Support-Seite, Legal Pages, 5 transaktionale Mails via Google-Workspace-SMTP.
- **Ablefy-Webhook** (`/webhooks/ablefy`) — Payment/Refund/Order-Events, nur Produkte 517561 (Signale) + 517562 (Copy Trading), SEPA-Erstkäufe sofort freischalten (Rücklastschrift sperrt).
- **Zugangs-Automatik** (`07 System/`) — `revoke-access-daily` Timer: Kündigungen zum Laufzeitende, Kick aus Main + Scalp, Dashboard-Sperre. Kick-Regel: Kulanz = ban + sofort unban (Endstatus `left`), Moderationsfall = permanent. Seit 07.12.2026 läuft davor `nichtzahler-abgleich` (08:45 UTC): Zahlungsausfall → Entzugs-Zeile mit Ausfalltag + 7 Tagen; der Job prüft vor dem Entzug, ob inzwischen gezahlt wurde. Seit 09.12.2026 mit Kündiger-Schritt (Schalter `--kuendiger` am Dienst): Wer nur bei Ablefy kündigt, bekommt eine Zeile zum Laufzeitende, ohne Sperre.
- **Support-Bot** (`@FCT_Copy_Trading_Support_Bot`, `07 System/support_bot.py`) — Kundenanfragen, Mitschreiben für den AI-Support.
- **Levex-Proxy** (`levex-proxy`, nur auf diesem Server, weil bei Levex gewhitelistet) — UID-Prüfung für den FCT-Club (Dienst des FCT-OS-Projekts, Code dort unter `01 Betrieb/levex-proxy/`).
- **Landingpages** (`04 Landingpage/`) — `copytrading.firstclass-trading.com` auf IONOS (statisch) + Event-Landingpage. Zielbild: auf den eigenen Stack ziehen (siehe Systemlandkarte).

## Offene Punkte

Projekte/Aufgaben dazu liegen in Notion (⚙️ Operations → „Copytrading-Kunden in die Haupt-DB“, „Copytrading-Betrieb ausbauen“). Kurzliste:

- **Phase 2 — automatisches Copy Trading:** wird nicht gelauncht (Max, 29.10.), zurückgebaut am 29.10. (Schalter aus, Einstieg zu, Keys raus). Offen nur noch: Francescos Levex-Key (UID 1150608, endet …0c55) bei Levex widerrufen (Max), Ablefy-Produkt 517562 deaktivieren (nie verkauft). Falls doch später: beide Schalter an, dann End-to-End-Test mit echtem Trade, `MIN_DEPOSIT_USDT=1000`, API-Keys verschlüsseln (Fernet), Anleitungsvideos statt Platzhalter.
- **AI-Support-Agent Baustein 4** — Antworten automatisieren (Bauplan: [[08 AI Support/(C) AI Support Agent — Bauplan]]).
- **Nichtzahler (Stand 07.12.):** Seit 07.12. führt ein Zahlungsausfall über den täglichen Abgleich zum Entzug (Ausfalltag + 7 Tage; Ausfälle vor dem Stichtag 05.12. werden nur gemeldet). Bis dahin galt die Lücke vom 07.09. (`payment.error` / REVOKE `payment_paused` lösen nichts aus, Close zeigt „Aktiv"). Offen (Stand 04.12., Details: [[09 Iteration Logs/(C) Nichtzahler-Check 2026-12-04]]): (1) Konten ohne Telegram-ID: fünf bestätigte Treffer sind seit 04.12. über den Job entfernt (272, 370, 372, 428 um 18:03 UTC, Schenk 420 um 18:45 UTC; Details in der Arbeitsliste: [[09 Iteration Logs/(C) Arbeitsliste Telegram von Hand 2026-12-04]]); die übrigen 28 bleiben laut Max W., wie sie sind (in DB + Close gesperrt, Links widerrufen, keine Handarbeit), (2) zehn Wartende: Max W. meldet sich ab Di 08.12., dann erneut prüfen und die Liste zeigen (84, 94, 99, 115, 166, 185, 207, 230, 255 und 305 Seidel, pausiert 02.12., Frist 09.12.; Stand 07.12.: noch neun, Guse 99 hat am 05.12. gezahlt); keine geplante Prüfung, (3) Automatik: **✅ scharf seit 07.12.2026, 10:11 UTC (Ja von Max W.)**; der tägliche Abgleich (08:45 UTC, Stichtag 05.12.) legt Entzugs-Zeilen mit Ausfalltag + 7 Tage an, `check_nichtzahler.py` (seit 09.12. v5) und der neue Ablauf-Job liegen auf Server 2, Repo und Server sind gleich; Sicherung und Zurückschalten in der Wissensbasis unter ✅ NICHTZAHLER-AUTOMATIK SCHARF; ✅ erster scharfer Lauf am Di 08.12. sauber (Abgleich 0 Zeilen, Job nur Moumin, Zeile 36; Logs am 08.12. gelesen), (4) Reaktivierungs-Schleife: vorzeitig Entlassene mit laufender Ablefy-Bestellung kommen bei jeder Abbuchung automatisch zurück (Stiefel, Schulz, von Held, Munzinger, seit 04.12. auch Hodzic; nächste Raten 28.12. bis 01.01.); alle fünf sind entfernt und werden von Ablefy weiter belastet, **Entscheidung Max W. 04.12.: nicht wieder freischalten, Ablefy-Bestellungen beenden (⚠️ durch Max in Ablefy offen, Bestellnummern in der Wissensbasis; von Held kommt voraussichtlich um den 05.12. noch einmal zurück, dann auf Max' Wort erneut entfernen)**; Stand 07.12.: für keinen der fünf liegt ein Kündigungs-Event vor, von Held ist nicht zurückgekommen; **Kremser (125), Rudolph (213) und Lorenz (382) gehören nicht dazu (Max W., 10.12.: keine Entlassenen, sondern normale Kunden mit laufendem Abo, Ablefy-Bestellungen nicht beenden, ganz normal behandeln; von allen Listen zum Beenden genommen, auch aus der Cockpit-Übergabe in Notion).** Kremsers Zeile 48 (Entzug 28.12., Support-Kündigung „vorzeitig“) bleibt laut Max W. stehen. Rudolph und Lorenz sind seit 05./06.12. draußen (von Hand, keine Zeile); zahlen sie, schaltet der Webhook sie wie üblich frei. Lorenz' Ablefy-Bestellung ist seit 06.12. gekündigt (Zugang bis 06.01.2027), Rudolphs Kündigung bei Ablefy ist vorgemerkt, (5) Selbst-Kündiger, die nur bei Ablefy kündigen, bekommen keine Entzugs-Zeile (Webhook loggt das Event nur, der neue Abgleich berichtet sie erst nach Ablauf im Log): Quinke (383), Baur (495) und Schnell (487) haben seit 04.12. die Zeilen 100, 101 (06.12.) und 102 (16.12.); Scharfenberg (292) hat nach der Wiederaufnahme am 06.12. erneut gekündigt (zum 13.12.) und hat seit 07.12. die Zeile 103 zum 13.12. (`kulanz`, Telegram-ID `152699855` über die Namensregel nur in der Zeile); ⚠️ am 12.12. gegen Ablefy prüfen, ob er wieder aufgenommen hat, Ergebnis an Max vor dem Job am 13.12. 08:55 UTC (geplante Aufgabe `scharfenberg-pruefung-12-12`, Sa 18:00 Uhr Dubai). **Dauerlösung (Kündiger-Schritt): ✅ scharf seit 09.12.2026, 13:02 UTC (Ja von Max W.; Check v5, Abgleich mit Schalter `--kuendiger`, Test am Zielort 167/167, Probe 0 neue Zeilen). Erster Lauf Do 10.12. 08:45 UTC; kein gemeinsames Ansehen, Max W. sieht die Meldung im Kurz-Check (Entscheidung 09.12.; der Abgleich schickt nur bei einer Änderung oder einem Abbruch eine Nachricht, sonst steht nur im Log „Keine Aenderung, keine DM.“). Stand, Sicherung, Zurückschalten: [[09 Iteration Logs/(C) Plan Kündiger-Zeilen im Abgleich 2026-12-04]]**; Mentzer (Zeile 33) bleibt `permanent` (Max W.: „so lassen“), bestehende Support-Zeilen werden nicht umgestellt. Check v5 erkennt die Wiederaufnahme nach einer Kündigung; Zeilen aus Support oder von Max zieht der Schritt aber nicht zurück, er meldet nur (deshalb bleibt die Scharfenberg-Prüfung am 12.12.). „Kündigung vorgemerkt“ und Jahresabos ohne Kündigungs-Event sieht er nicht, (6) Betreuungs-Kunden: die Automatik kennt keinen Betreuungs-Schutz; Julen (94, aktive Betreuung, einer der zehn Wartenden) vor einem Entzug mit Max/Alex klären, ebenso Loose (364, siehe 7), (7) Chargeback-Konten: Der Chargeback-Webhook sperrt nur das Konto, entfernt höchstens aus Main und widerruft keinen Link. **Entscheidung Max W. 09.12.: Eine Rücklastschrift sperrt weiter sofort, ohne Frist, nichts ändern.** Teller (118) und Hamacher (335) haben seit 09.12. die Zeilen 105 + 106 (`needs_manual`, Links widerrufen); Hamacher sitzt vermutlich noch als einer von zwei „Rene“-Accounts in den Gruppen, **die Telegram-Namen von Teller und Hamacher werden nicht weiter verfolgt (Max W., 09.12.)**; die Ablefy-Bestellungen von Sandke, Teller und Hamacher beendet Max vorerst nicht. **Elf weitere Chargeback-Konten ohne Telegram-ID (Wissensbasis 📋 ELF CHARGEBACK-KONTEN), Entscheidung Max W. 09.12., ausgeführt:** Mann (158) und Karl (394) über den Job entfernt (Zeilen 107 + 108), Links von 58, 261, 279 widerrufen (Zeilen 109 bis 111), Franz (299), Dogan (300), Lopez Riechmann (345), Huisman (404) bleiben, wie sie sind. **✅ Maier (146) und Loose (364) am 10.12. über den Job aus Main + Scalp entfernt** (Zeilen 112 + 113, `kulanz`, ohne Sperre; Max W.: keine Zahlung außerhalb von Ablefy, Rücklastschrift bleibt offen; Loose' Accelerator-Betreuung ist davon nicht berührt). **Kroczek (211)**, Chargeback 01.12., war in keiner Gruppe, sein Link von der Reaktivierung am 30.11. war aber noch gültig: Zeile 114, Link widerrufen. Ochsendorf (58): Link seit 09.12. widerrufen, in den Gruppen nicht zuzuordnen (drei „Dominik“ ohne Konto sitzen noch drin).
- **Kündigungs-Erkennung:** Kein Webhook-Event heißt bei Plan 610909 NICHT „nicht gekündigt" — Ablefy-Status aktiv prüfen (Regel in der Wissensbasis). Automatischer Abgleich wäre der nächste Schritt.
- **Nicht zuordenbare Telegram-Accounts** („BND", „Viktor Lachner") — Lücke zwischen Telegram-ID und `dashboard_users`; Idee: Beitritt nur über personalisierten Einmal-Link.
- ~~**Backup der SQLite-DB einrichten**~~ ✅ 2026-10-28 erledigt: `/root/backup-copytrading-db.sh`, Cron 03:30 UTC, 30 Tage, `/var/backups/copytrading/`, Log `/var/log/backup-copytrading.log`.
- **Hetzner-Backups für Server 1 + 2 einschalten** (Konsole → Server → Backups → Enable, +20 % Serverpreis) — das SQLite-Backup liegt nur auf demselben Server.
- **Landingpages konsolidieren** — IONOS → eigener Stack (Projekt in Notion).
- **Admin-Panel, Analytics, Dashboard MVP 2.0** — nice-to-have, nicht priorisiert.
- **Nice-to-have aus 2026-06:** Trade-Label Swing/Day/Scalp im Signal (Feature-Wunsch Max), Vorteils-Seite vor Upgrade-Checkout, Bumper-Offer.

## Beteiligte Personen

- **Max Steinauer** — der Trader, Master-Account (Levex), Gesicht des Produkts; meldet Kündigungen/Kicks per Zuruf.
- **Max Wölfle** — Betrieb, Systeme, Marketing; `root` auf dem Server.
- **Luis Heidenreich** — Technik (seit 26.10.2026), eigener Server-User `luis`, Git über den FCT-OS-Git-Server.


## Ordnerstruktur

```
FCT Copytrading/
├── CLAUDE.md                  ← Kontext, Regeln, Status, offene Punkte (kurz halten)
├── (C) Wissensbasis Copytrading.md ← Fakten, Kündigungen, Fallen
├── (C) Logbuch Copytrading.md      ← Session-Protokoll
├── (C) Aufräumen — Schutzliste.md
├── COMMANDS.md                ← Server- und Management-Befehle
├── 00 Architektur & Planung/  ← Systemarchitektur, Levex-API-Docs, Onboarding-Flow, Signal-Spezifikation
├── 01 Bot-Core/               ← Python-Quellcode Bot + Signal-Bot (+ systemd, deploy.sh)
├── 03 Dashboard/MVP 1.0/      ← FastAPI-Dashboard (routes/, templates/, static/, deploy-dashboard.sh)
├── 04 Landingpage/            ← Landingpage + Event-Landingpage (statisch, IONOS)
├── 05 Live & Launch/          ← Server-Setup
├── 06 Attachments/            ← Referenzen
├── 07 System/                 ← Support-Bot, Ablauf-Job (revoke-access-daily), Analyse-/Patch-Scripts
├── 08 AI Support/             ← Bauplan + Wissensbasis Support
├── 09 Iteration Logs/         ← Bugs, TODOs, Skalierungs-Ideen
├── 10 Security/               ← Security Audit
└── 11 Performance/            ← Performance-Auswertungen
```


## Server & Deployment

| | Details |
|--|--------|
| Server | Hetzner VPS — 178.105.135.197 |
| SSH | `ssh root@178.105.135.197` |
| Bot-Service | `copy-trading-bot` (systemd) |
| Dashboard-Service | `copy-trading-dashboard` (Port 8443) |
| Dashboard-URL | `https://dashboard.firstclass-trading.com` |
| Landingpage-URL | `https://copytrading.firstclass-trading.com` (IONOS Webspace) |
| DB | `/home/botuser/copy-trading-bot/copy_trading.db` |
| Bot-Pfad | `/home/botuser/copy-trading-bot/` |
| Dashboard-Pfad | `/home/botuser/dashboard/` |

> ### 🔑 Anmeldung — wer bist du?
>
> | Wer arbeitet | Befehl | Rechte |
> |---|---|---|
> | **Max** | `ssh root@<server-ip>` | direkt root |
> | **Mitarbeiter** (Luis u. a.) | `ssh luis@<server-ip>` | eigener Benutzer, root-Rechte über **`sudo`** davor |
>
> **Überall in dieser Datei steht `root@…` — das ist Max' Weg.** Arbeitest du auf dem
> Rechner eines Mitarbeiters, setze stattdessen dessen Benutzernamen ein und stelle
> Befehlen, die root brauchen, `sudo` voran. Beispiel:
> `sudo -u postgres psql -d fct_os` statt `sudo -u postgres psql` als root.
>
> **Diagnose:** Kommt bei `ssh root@…` ein **`Permission denied (publickey)`**, bist du
> auf einem Mitarbeiter-Rechner → mit `luis@` erneut versuchen. Der Zugang ist dann
> nicht kaputt, es ist nur der falsche Benutzername.
>
> 🔴 **NIEMALS einen Schlüssel in `/root/.ssh/authorized_keys` eintragen**, auch nicht
> anfügend. Max hat dort genau einen Schlüssel; geht der verloren, ist der Server nur
> noch über die Hetzner-Konsole erreichbar. Mitarbeiter-Zugänge sind immer **additiv**
> (eigener Benutzer + eigene `authorized_keys` + eigene Datei unter `/etc/sudoers.d/`).


**Domain-Setup:**
- `copytrading.firstclass-trading.com` → IONOS Webspace (217.160.0.194) — Landingpage (statisches HTML)
- `dashboard.firstclass-trading.com` → Hetzner VPS (178.105.135.197) — Dashboard (FastAPI)
- Nginx auf VPS bedient nur noch `dashboard.firstclass-trading.com`
- SSL: IONOS Wildcard (Sectigo) für Landingpage, Let's Encrypt (Certbot) für Dashboard

**Quick-Deploy Dashboard:**
```bash
cd "03 Dashboard/MVP 1.0" && ./deploy-dashboard.sh 178.105.135.197
```

## Regeln & Konventionen

- **`(C)` Prefix** — Von Claude erstellte Dateien werden mit `(C)` gekennzeichnet, damit klar ist, dass sie KI-generiert sind.
- **Bearbeitungsregel** — Bevor eine Datei ohne `(C)` Prefix bearbeitet wird, erst um Erlaubnis fragen.
- **Skills** — Alle wiederverwendbaren Scripts/Automationen werden als Markdown-Dateien im Skills-Ordner gespeichert, NICHT als Claude Code Skills.
- **Graph-Verlinkung** — Wenn eine neue Datei in diesem Projekt erstellt wird, IMMER einen Wiki-Link im "Verknüpfte Dateien" Abschnitt am Ende dieses CLAUDE.md eintragen.
- **Sicherheit** — Keine API-Keys, Secrets oder Zugangsdaten in Dateien speichern. Immer Umgebungsvariablen nutzen. Hier geht es um echtes Geld anderer Leute — Sicherheit ist nicht optional.
- **Bot-Token in Lese-Skripten** (Regel Max W., 09.12.2026) — Lese-Skripte dürfen die `.env` des Bots laden, aber nur über ein festes Prüf-Skript im Projektordner (`07 System/`), das den Token benutzt und nie ausgibt (nicht im Chat, nicht im Log, nicht in Dateien). Keine einmaligen Skripte, die den Token laden. Alles andere zu Zugangsdaten gilt unverändert. Auslegung und Stand: Wissensbasis 🔑 REGEL.
- **Security Hardening** — Vollständiger Audit durchgeführt (2026-05-18). Alle Änderungen und offenen Punkte dokumentiert in → [[10 Security/(C) Security Audit]]. Bei Code-Änderungen immer beachten:
  - Cookies immer mit `secure=True, httponly=True, samesite="strict"`
  - Kein `.innerHTML` mit User-/API-Daten → `textContent` oder DOM-Elemente
  - Alle POST-Endpoints brauchen CSRF-Token
  - Sensitive Felder (API Keys/Secrets) verschlüsselt speichern (Fernet)
  - Keine sensitive Daten in Logs (API Responses, Keys, Tokens)
  - Rate Limiting auf alle Auth-Endpoints
  - `require_auth()` muss `email_verified` prüfen
  - Passwort-Reset muss alle Sessions invalidieren


## Regeln für Kontextpflege

- **Live-Update-Regel:** Nach jeder relevanten Änderung (neues Feature deployed, Bug gefixt, Entscheidung getroffen, Architektur geändert) **sofort**: (1) Eintrag oben ins [[(C) Logbuch Copytrading]], (2) „Zuletzt aktualisiert"-Zeile hier anpassen, (3) dauerhafte Erkenntnis → [[(C) Wissensbasis Copytrading]], (4) neuer Dienst/Domain → [[../FCT OS/(C) Systemlandkarte FCT|Systemlandkarte]] im FCT-OS-Projekt. Nicht warten bis die Session endet — der Chat kann jederzeit abbrechen.
- **Was ist "relevant"?** Alles was eine neue Session wissen müsste: Was wurde deployed, was wurde geändert, welche Entscheidungen wurden getroffen, was ist noch offen.
- **Diese Datei bleibt kurz:** Rolle, Stack, Server, Regeln, offene Punkte. Protokolle und Fakten-Sammlungen gehören ins Logbuch bzw. die Wissensbasis.
- **Kontextdatei ist Wahrheit:** Neue Sessions starten mit CLAUDE.md → dort steht alles was die nächste Session wissen muss.


## Verknüpfte Dateien
- [[07 System/(C) copytrading_zugang_sync|(C) copytrading_zugang_sync.py — Zugangsstatus-Sync Server 2 → Haupt-DB + Close (läuft auf Server 1, 03:45)]]
- [[07 System/backup-copytrading-db.sh|Backup-Script SQLite (täglich 03:30)]]
- [[(C) Wissensbasis Copytrading|(C) Wissensbasis Copytrading]]
- [[(C) Logbuch Copytrading|(C) Logbuch Copytrading]]

- ⚠️ **Vor jedem Aufräumen im Vault:** Schutzliste lesen — sie liegt im FCT-OS-Projekt und ist von hier aus **nicht** per Wikilink erreichbar (eigener Obsidian-Vault). Absoluter Pfad: `~/Life OS/FCT/FCT OS/03 Anleitungen/(C) Vault aufräumen — Schutzliste.md`
- [[COMMANDS]]
- [[(C) Aufräumen — Schutzliste|(C) Aufräumen — Schutzliste (was NICHT angefasst werden darf)]]
- [[00 Architektur & Planung/(C) Systemarchitektur|(C) Systemarchitektur]]
- [[00 Architektur & Planung/(C) Onboarding Flow — Bauplan|(C) Onboarding Flow — Bauplan]]
- [[00 Architektur & Planung/(C) Onboarding Flow Map|(C) Onboarding Flow Map]]
- [[00 Architektur & Planung/(C) Signal-Produkte Architektur|(C) Signal-Produkte Architektur]]
- [[00 Architektur & Planung/(C) Levex API Reference|(C) Levex API Reference]]
- [[00 Architektur & Planung/(C) Levex Perpetual REST API|(C) Levex Perpetual REST API]]
- [[05 Live & Launch/(C) Server Setup|(C) Server Setup]]
- [[09 Iteration Logs/(C) Offene Punkte und TODOs|(C) Offene Punkte und TODOs]]
- [[09 Iteration Logs/(C) Bekannte Bugs und offene Fixes|(C) Bekannte Bugs und offene Fixes]]
- [[09 Iteration Logs/(C) Skalierungs-Ideen fuer spaeter|(C) Skalierungs-Ideen für später]]
- [[10 Security/(C) Security Audit|(C) Security Audit]]
- [[07 System/(C) patch_session_gate|(C) patch_session_gate.py — Dashboard-Sperre für Gekündigte (2026-09-25)]]
- [[07 System/(C) test_session_gate|(C) test_session_gate.py — Trockentest Session-Gate (11/11 PASS)]]
- [[07 System/(C) analyse_gekuendigt_abgelaufen|(C) analyse_gekuendigt_abgelaufen.py — read-only Analyse gekündigt + abgelaufen]]
- [[07 System/(C) kick_gekuendigt_abgelaufen|(C) kick_gekuendigt_abgelaufen.py — rückwirkender Entzug (Dry-Run-Default)]]
- [[99 Archiv/Phase 2 Copytrading/(C) check_api_key|(C) check_api_key.py — Key-Prüfung (read-only)]]
- [[99 Archiv/Phase 2 Copytrading/(C) check_pos_mode|(C) check_pos_mode.py — Position-Modus prüfen (405-Bug)]]
- [[99 Archiv/Phase 2 Copytrading/(C) probe_balance_endpoint|(C) probe_balance_endpoint.py — Endpoint-Sondierung]]
- [[99 Archiv/Phase 2 Copytrading/(C) show_account_state|(C) show_account_state.py — Balance + offene Positionen]]
- [[07 System/(C) show_master_positions|(C) show_master_positions.py — Master-Positionen inkl. positionID]]
- [[07 System/(C) audit_gekuendigte_mitglieder|(C) audit_gekuendigte_mitglieder.sh — Read-only Audit Gekündigte vs. Gruppen]]
- [[07 System/(C) send_setup_mail_silvio|(C) send_setup_mail_silvio.py — Setup-Mail-Versand (Vorlage: .env relativ laden)]]
- [[99 Archiv/Phase 2 Copytrading/(C) check_affiliate_uids|(C) check_affiliate_uids.py — UID gegen Affiliate-Liste prüfen (read-only)]]
- [[99 Archiv/Phase 2 Copytrading/(C) check_possides_francesco|(C) check_possides_francesco.py — posSide + Account-Modus auslesen (read-only)]]
- [[99 Archiv/Phase 2 Copytrading/(C) check_order_raw|(C) check_order_raw.py — Order-Historie mit allen Feldern (read-only)]]
- [[99 Archiv/Phase 2 Copytrading/(C) compare_affiliate_records|(C) compare_affiliate_records.py — Affiliate-Records vergleichen (read-only)]]
- [[99 Archiv/Phase 2 Copytrading/(C) test_order_endpoints|(C) test_order_endpoints.py — Copy- vs. normaler Order-Endpoint (Limit, nicht füllbar)]]
- [[99 Archiv/Phase 2 Copytrading/(C) probe_key_permissions|(C) probe_key_permissions.py — Key-Berechtigungen sondieren (read-only)]]
- [[99 Archiv/Phase 2 Copytrading/(C) test_posside_varianten|(C) test_posside_varianten.py — 5 Varianten am Copy-Endpoint (alle 600034)]]
- [[99 Archiv/Phase 2 Copytrading/(C) check_balance_drop|(C) check_balance_drop.py — Balance-Einbruch aufklären (read-only)]]
- [[07 System/(C) patch_reactivation|(C) patch_reactivation.py — Auto-Reaktivierung zahlender Rückkehrer (Webhook, 2026-09-11)]]
- [[07 System/(C) test_reactivation|(C) test_reactivation.py — Trockentest auf DB-Kopie (26/26 PASS)]]
- [[07 System/(C) patch_kick_guards|(C) patch_kick_guards.py — Zahlungs-Check in 7 Kick-Timer nachgerüstet]]
- [[07 System/(C) patch_old_guards_product|(C) patch_old_guards_product.py — Produkt-Filter für Brendler/Kocemba]]
- [[07 System/(C) backfill_access_valid_until|(C) backfill_access_valid_until.py — Ablefy-Ablaufdatum nachtragen]]
- [[07 System/(C) reactivate_paying_locked|(C) reactivate_paying_locked.py — Altfall: gesperrten, weiter zahlenden Kunden zurückholen]]
- [[07 System/(C) check_nichtzahler|(C) check_nichtzahler.py — Nichtzahler-Check read-only, v5 seit 2026-12-09 im Repo und auf Server 2 in /home/botuser/scripts/ (dazu: Kündigung gilt / wieder aufgenommen je Bestellung); das alte v3 liegt weiter im Bot-Ordner]]
- [[07 System/(C) nichtzahler_abgleich|(C) nichtzahler_abgleich.py — täglicher Abgleich: Zahlungsausfall → Entzugs-Zeile mit 7 Tagen Frist (gebaut 2026-12-04, scharf seit 2026-12-07); seit 2026-12-09 mit Kündiger-Schritt hinter dem Schalter `--kuendiger` (scharf seit 2026-12-09, 13:02 UTC, Repo und Server gleich)]]
- [[07 System/(C) test_nichtzahler_abgleich|(C) test_nichtzahler_abgleich.py — Trockentest Check + Abgleich + Ablauf-Job, seit 2026-12-09 mit Kündiger-Schritt (167/167 PASS, lokal und am Zielort auf Server 2)]]
- [[07 System/(C) nichtzahler-abgleich.service|(C) nichtzahler-abgleich.service — systemd-Dienst für den Abgleich (installiert 2026-12-07, seit 2026-12-09 mit `--kuendiger`)]]
- [[07 System/(C) nichtzahler-abgleich.timer|(C) nichtzahler-abgleich.timer — täglich 08:45 UTC (eingeschaltet 2026-12-07)]]
- [[09 Iteration Logs/(C) Nichtzahler-Check 2026-12-04|(C) Nichtzahler-Check 2026-12-04 — Lese-Lauf: Liste je Person mit Vorschlag, Plan für die Lücke, Klärung 02.12.]]
- [[09 Iteration Logs/(C) Arbeitsliste Telegram von Hand 2026-12-04|(C) Arbeitsliste Telegram von Hand 2026-12-04 — 33 Konten ohne Telegram-ID: mögliche Accounts in Main + Scalp, Max bestätigt die Treffer]]
- [[09 Iteration Logs/(C) Plan Kündiger-Zeilen im Abgleich 2026-12-04|(C) Plan Kündiger-Zeilen im Abgleich 2026-12-04 — wie der Abgleich Ablefy-Kündiger selbst als Zeile zum Laufzeitende anlegt und meldet (scharf seit 2026-12-09, 13:02 UTC; oben im Dokument: Stand, Sicherung, Zurückschalten, Abweichungen vom Plan)]]
- [[07 System/(C) pruefe_mitglieder|(C) pruefe_mitglieder.py — festes Prüf-Skript (Token-Regel 09.12.): Gruppenstatus per getChatMember über den Ablauf-Job, Link gültig/nicht gültig über die Vorschauseite, nur lesend, nie Token oder Link ausgeben (seit 2026-12-10)]]
- [[07 System/(C) probelauf_ablauf_job|(C) probelauf_ablauf_job.py — Probelauf des neuen Ablauf-Jobs gegen die echte DB (nur lesend, Telegram nur getChatMember), vor dem Scharfschalten]]
- [[09 Iteration Logs/(C) Nichtzahler-Check 2026-09-11|(C) Nichtzahler-Check 2026-09-11 — 51 offene Fälle + Entscheidungen]]
- [[00 Architektur & Planung/(C) Signal-Nachrichten Spezifikation|(C) Signal-Nachrichten Spezifikation]]
- [[04 Landingpage/Landingapge/index.html|Landingpage (normal, 79,95 €-Jahresabo)]]
- [[04 Landingpage/Event Landingpage/index.html|Event Landingpage (Launch-Angebot)]]
- [[08 AI Support/(C) AI Support Agent — Bauplan|(C) AI Support Agent — Bauplan (Planung, 2026-09-24)]]
- [[07 System/(C) patch_support_logging|(C) patch_support_logging.py — Mitschreiben im Support-Bot (live 2026-09-25)]]
- [[07 System/(C) migrate_kick_timers|(C) migrate_kick_timers.py — Einzel-Timer in Tabelle migrieren]]
- [[07 System/(C) revoke_access_daily|(C) revoke_access_daily.py — täglicher Zugangsentzug (ersetzt 49 Timer; Stand 2026-12-04 mit Zahlungs-Check, seit 2026-12-07 auch auf dem Server)]]
- [[08 AI Support/(C) Wissensbasis Support|(C) Wissensbasis Support — Faktenbasis für den AI-Agent (Entwurf)]]
- [[11 Performance/(C) Performance-Auswertung Copy Trading 2026-09-30|(C) Performance-Auswertung Copy Trading — 207 Trades, Stand 30.09.2026]]
- [[11 Performance/(C) Trades Copy Trading 2026-09-30.csv|(C) Trade-Liste als CSV (207 Positionen)]]
- [[07 System/(C) fetch_master_trades|(C) fetch_master_trades.py — LeveX Trade-Historie abrufen (read-only)]]
- [[07 System/(C) analyse_master_performance|(C) analyse_master_performance.py — Fills zu Positionen aggregieren]]
- [[07 System/(C) build_performance_note|(C) build_performance_note.py — Markdown-Auswertung generieren]]
- [[07 System/(C) get_master_balance|(C) get_master_balance.py — Master-Balance abfragen (read-only)]]
- [[07 System/(C) support_tools|(C) support_tools.py — read-only Tools für den AI-Agent (Abo-Whitelist verifiziert)]]
- [[07 System/(C) test_usdc_filter|(C) test_usdc_filter.py — Trockentest USDC-Filter: private Paare werden nicht gespiegelt (40/40 PASS)]]
