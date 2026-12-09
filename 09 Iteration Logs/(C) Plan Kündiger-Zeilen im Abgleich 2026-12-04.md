# (C) Plan: Ablefy-Kündiger bekommen von selbst eine Entzugs-Zeile
> ↩ [[CLAUDE|FCT Copytrading]] · gehört zu [[09 Iteration Logs/(C) Nichtzahler-Check 2026-12-04|(C) Nichtzahler-Check 2026-12-04]] · Plan vom 04.12.2026, 18:45 UTC · **Stand 09.12.2026: scharf seit 13:02 UTC (Ja von Max W.), erster Lauf Do 10.12., 08:45 UTC**

Auftrag Max W. (04.12.): „Wer nur bei Ablefy kündigt, bekommt heute nie eine Zeile. Leg mir bis Montag einen Plan vor, wie der neue Abgleich für solche Kündiger von selbst eine Zeile zum Laufzeitende anlegt und mir das meldet. Noch nichts bauen.“

## ✅ Scharf seit 09.12.2026, 13:02 UTC

Ja von Max W. (09.12., nach dem Probelauf): „Ja, beides: Zeilen für Teller und Hamacher über den Job (Einladungslink widerrufen), und der Kündiger-Schritt geht scharf. Danach zurücklesen. Den ersten Lauf morgen um 12:45 Uhr sehen wir uns zusammen an.“

- **Installiert auf Server 2** (`/home/botuser/scripts/`, root, 644, 13:01 UTC): `check_nichtzahler.py` **v5** (md5 `f8e892e5…`), `nichtzahler_abgleich.py` (`044d88e5…`), `test_nichtzahler_abgleich.py` (`93034b63…`). `revoke_access_daily.py` ist unverändert (`f2128942…`). Repo und Server sind bei allen Dateien gleich.
- **Dienst:** `/etc/systemd/system/nichtzahler-abgleich.service` mit `ExecStart … nichtzahler_abgleich.py --apply --stichtag 2026-12-05 --kuendiger` (md5 `8c3f530a…`, gleich der Datei im Repo), `systemctl daemon-reload` um 13:02 UTC. Der Timer ist unverändert (`fb3354de…`) und eingeschaltet, nächster Lauf Do 10.12., 08:45 UTC. Beim Neuladen ist kein Lauf gestartet.
- **Geprüft vor dem Schalter:** Testskript im Zwischenordner und am Zielort je 167/167. Probe mit `--kuendiger` ohne `--apply` im Zwischenordner (13:01 UTC) und am Zielort (13:02 UTC): KUENDIGER NEU 0, dieselben sechs Konten mit anderer offener Zeile wie im Probelauf vom Vormittag, fünf Schutzkonten ohne Zeile. Der Zahlungsausfall-Teil ist unverändert (NEU 0, ALTBESTAND 9). Der Ablauf-Job lädt den neuen Check (geprüft), sein Probelauf zeigt „Nichts faellig“.
- **Sicherung `/root/backup-kuendiger-schritt-20261209/`:** `copy_trading_vor_kuendiger_schritt_1300.db`, Ordner `alt/` (die vier Skripte und die zwei Unit-Dateien vor dem Tausch), Ordner `neu/` (die installierten Dateien). Im selben Ordner `copy_trading_vor_teller_hamacher_1258.db` (vor den Zeilen 105 und 106).
- **Zurück:** nur den Kündiger-Schritt abschalten: `--kuendiger` aus `ExecStart` nehmen, `systemctl daemon-reload`. Ganz zurück auf den Stand vom 07.12.: die Dateien aus `alt/` zurückkopieren, nur auf Max' Wort.
- **Erster Lauf:** Do 10.12., 08:45 UTC (12:45 Uhr Dubai). Kein gemeinsames Ansehen und keine geplante Aufgabe (Max W., 09.12.: „Ich sehe die Meldung im Kurz-Check.“). Der Abgleich schickt nur bei einer Änderung eine Nachricht und bei einem Abbruch eine Fehlermeldung; ohne Änderung steht nur im Log „Keine Aenderung, keine DM.“

## Stand 09.12.2026 vor dem Ja: gebaut, getestet, Probelauf gezeigt (damals nicht installiert)

Auftrag Max W. (09.12.): „so weit vorbereiten, dass er nach meinem Ja live gehen kann. Bauen, trocken testen, Probelauf auf echten Daten zeigen (wer bekäme eine Zeile, zu wann). Auf dem Server nichts installieren.“

**Was im Repo lag (zu dem Zeitpunkt nicht auf dem Server, dort lief noch Check v4 und der Abgleich ohne Kündiger-Schritt):**
- `(C) check_nichtzahler.py` **v5** (md5 `f8e892e5…`): erkennt die Wiederaufnahme nach einer Kündigung und liefert je Konto „Kündigung gilt“, Kündigungstag, Laufzeitende, „wieder aufgenommen am“.
- `(C) nichtzahler_abgleich.py` (md5 `044d88e5…`): Kündiger-Schritt hinter dem Schalter `--kuendiger`. Ohne den Schalter schreibt der Abgleich genau wie bisher, der Kündiger-Teil steht dann nur im Bericht.
- `(C) test_nichtzahler_abgleich.py` (md5 `93034b63…`): 167 Prüfungen (vorher 105).
- `(C) revoke_access_daily.py`: unverändert (md5 `f2128942…`, gleich dem Stand auf dem Server).

**Trockentest:** 167/167 lokal (Python 3.13) und 167/167 auf Server 2 (Python 3.12, in einem Wegwerf-Ordner, der danach wieder entfernt wurde; als Ablauf-Job lief dabei genau die Fassung, die auf dem Server installiert ist).

**Probelauf auf den echten Daten (09.12., 10:21 UTC, nur gelesen, nichts geschrieben, keine Nachricht):**
- **Wer bekäme heute eine Zeile: niemand.** Alle sechs Kunden mit gültiger Ablefy-Kündigung haben schon eine Zeile, jeweils zum selben Tag wie das Laufzeitende bei Ablefy:

| Konto | Gekündigt | Laufzeitende Ablefy | Vorhandene Zeile |
|---|---|---|---|
| 292 Enrico Scharfenberg | 06.12. | 13.12.2026 | 103 (`max`), 13.12. |
| 487 Francisco Schnell | 04.12. | 16.12.2026 | 102 (`max`), 16.12. |
| 500 Tim Sczygiol | 08.12. | 27.12.2026 | 104 (`support`), 27.12. |
| 179 Andreas Boon | 06.12. | 28.12.2026 | 28 (`support`), 28.12. |
| 244 Frank Dischereit | 01.12. | 30.12.2026 | 37 (`support`), 30.12. |
| 132 Martin Nimsky | 20.10. | 28.06.2027 | 18 (`support`), 28.06.2027 |

- Keine Zeile für die fünf Schutzkonten (30, 31, 49, 77, 201) und für sechs Konten, bei denen eine Bestellung gekündigt ist und eine zweite weiterläuft (47, 55, 112, 252, 280, 293).
- **Gegenprobe mit der Sicherung vom 04.12., 17:59 UTC** (vor den von Hand angelegten Zeilen): Der Schritt hätte genau drei Zeilen angelegt, Quinke (383) und Baur (495) zum 06.12., Schnell (487) zum 16.12. Scharfenberg (292) hätte keine bekommen, weil er am 13.11. wieder aufgenommen hatte. Das sind genau die Zeilen, die am 04.12. von Hand entstanden sind.
- **Alter Check gegen neuen Check, alle 470 Konten:** kein Unterschied in Gruppe, Laufzeitende, Ausfalltag oder Begründung. Eine Wiederaufnahme nach Kündigung kennt der neue Check bei zwei Bestellungen: 16543830 (Scharfenberg, 13.11., danach am 06.12. erneut gekündigt) und 16427616 (Max' eigenes Konto, 15.06.).

**Wo der Bau vom Plan abweicht:**
1. **Wiederaufnahme** ist jedes Event derselben Bestellung nach der Kündigung mit dem Status `active_subscription`, nicht nur „Abo läuft wieder“ (`order.subscription.paying`). Auf den echten Daten ist das dasselbe (dieselben zwei Bestellungen unter 207 gekündigten). Der Unterschied greift nur, wenn Ablefy einmal ein Event nicht schickt; dann entscheidet der Schritt für den Kunden.
2. **Zusätzliche Meldung „Zeile offen, Abo läuft wieder“:** Hat ein Kunde eine offene Zeile aus Support oder von Max und nimmt das Abo wieder auf, zieht der Schritt die fremde Zeile nicht zurück, er meldet es (im Bericht immer, in der Sammel-Nachricht am ersten Tag).
3. **Jede Kündigung wird nur einmal behandelt:** Ist eine Zeile zu dieser Kündigung schon geschlossen worden (vom Job oder von Hand), legt der Schritt keine neue an.
4. **Namens-Treffer** (dieselbe Person mit zweitem, zahlendem Konto) bekommen keine offene Zeile, nur einen Vermerk und eine Meldung „bitte prüfen“.
5. **Schalter `--kuendiger`:** Der Schritt ist am Dienst einzeln ein- und ausschaltbar.
6. Eine der 105 alten Prüfungen ist umformuliert („Zahlung nach Kündigung zählt“ prüft jetzt die Wiederaufnahme), der geprüfte Fall ist derselbe.

**Was bleibt, wie es ist:** Bestehende Zeilen aus Support oder von Max fasst der Schritt nicht an. Jahresabos ohne Kündigungs-Event bei Ablefy sieht er weiter nicht (zurzeit acht offene Support-Zeilen ohne Ablefy-Event: Kremser 48, Brunzel 19 bis 21, Grosser 32, Adams 11, Köhler 38, Aschenbrenner 7).

**„Kündigung vorgemerkt“ sieht der Schritt nicht:** Ablefy kennt seit Dezember das Event `order.subscription.scheduled_cancellation` (Bestellung bleibt `active_subscription`). Der Schritt reagiert erst auf das eigentliche Kündigungs-Event. Bisher gibt es genau einen solchen Fall (Rudolph, 213, Bestellung 16524388, seit 05.12. von Hand entfernt), kein aktives Konto ist betroffen (Stand 09.12.).

**Restlücke:** Der Ablauf-Job selbst erkennt eine Wiederaufnahme nur, wenn sie ein späteres Laufzeitende bringt. Bei Zeilen des Kündiger-Schritts zieht deshalb der Abgleich zehn Minuten vorher (08:45 UTC) die Zeile zurück. Nimmt jemand am Entzugstag zwischen 08:45 und 08:55 UTC wieder auf, ohne dass sich das Laufzeitende ändert, entfernt ihn der Job trotzdem. Bei Zeilen aus anderer Quelle (Scharfenberg, Zeile 103) kommt nur die Meldung; die Prüfung am 12.12. bleibt deshalb nötig.

**Scharfschalten nach Max' Ja (✅ ausgeführt am 09.12.2026, 13:00 bis 13:02 UTC; die Schritte zum Nachlesen):**
1. Sicherung nach `/root/backup-kuendiger-schritt-<Datum>/`: Datenbank, die drei Skripte aus `/home/botuser/scripts/`, die Dienst-Datei.
2. `check_nichtzahler.py`, `nichtzahler_abgleich.py`, `test_nichtzahler_abgleich.py` nach `/home/botuser/scripts/` kopieren, Test am Zielort (167/167).
3. Probe ohne Schreiben am Zielort (`nichtzahler_abgleich.py --stichtag 2026-12-05 --kuendiger`, ohne `--apply`); jede Zeile, die neu entstünde, vorher an Max.
4. In `/etc/systemd/system/nichtzahler-abgleich.service` an `ExecStart` den Schalter `--kuendiger` anhängen, `systemctl daemon-reload`. Die Dienst-Datei im Repo erst dann anpassen, damit Repo und Server gleich bleiben.
5. Am nächsten Tag nach 09:00 UTC die Logs lesen (entfällt für den 10.12.: Max W. sieht die Meldung im Kurz-Check, Entscheidung 09.12.).

**Zurück:** `--kuendiger` aus `ExecStart` nehmen und `systemctl daemon-reload`; der Abgleich läuft dann wie seit dem 07.12. Check v5 kann liegen bleiben (für den Zahlungsausfall-Teil rechnet er auf allen 470 Konten gleich wie v4). Offene Zeilen der Quelle `ablefy_kuendigung` blieben dann stehen und müssten einzeln angesehen werden.

---

## Der Plan vom 04.12. (unverändert)

**Stand 04.12.: Gebaut war nichts.** Antwort Max W. (04.12., spät): „einverstanden wie empfohlen. Am Montag geht die Automatik scharf, wie sie getestet ist, der Kündiger-Schritt kommt danach mit eigenem Ja.“ Der Bau wartet also auf dieses eigene Ja. **Stand 07.12.:** Die Automatik ist seit 10:11 UTC scharf (ohne Kündiger-Schritt). Max W. am 07.12.: „Der Kündiger-Schritt kommt danach als eigener Schritt mit eigenem Ja, nicht heute.“

## Das Problem in einem Satz

Kündigt ein Kunde nur bei Ablefy, protokolliert unser Webhook das Event bloß. Nach dem Laufzeitende schickt Ablefy nichts mehr, also entfernt ihn niemand. Zeilen entstehen bisher nur über eine Meldung im Support-Bot oder eine Ansage von dir.

## Was sich ändert

Der tägliche Abgleich (08:45 UTC) bekommt einen dritten Schritt „Kündiger“. Er legt die Zeile an, der Ablauf-Job (08:55 UTC) führt sie am Laufzeitende aus, wie jede andere Zeile. Webhook und Ablauf-Job bleiben, wie sie sind.

| Frage | Regel |
|---|---|
| Wer bekommt eine Zeile? | Aktives, bezahltes Konto, dessen laufende Bestellung bei Ablefy gekündigt ist, und die Kündigung gilt noch. |
| Wann gilt eine Kündigung noch? | Wenn nach dem Kündigungs-Event kein Event „Abo läuft wieder“ (`order.subscription.paying`) für dieselbe Bestellung kam. |
| Wann wird entfernt? | Am Tag des Laufzeitendes laut Ablefy (Enddatum aus dem Kündigungs-Event), frühestens am Tag nach der Meldung an dich. |
| Wie? | Ohne Sperre (`kulanz`), neue Quelle `ablefy_kuendigung`. |
| Was, wenn er vorher wieder zahlt? | Der Abgleich zieht die Zeile zurück und meldet es dir. Zusätzlich bricht der Job ab, wenn ein späterer Zugang von Ablefy vorliegt. |

**Keine Zeile bekommt:**
- wer schon eine offene Zeile hat, egal aus welcher Quelle. Eine Support-Kündigung wird nicht verdoppelt.
- ein Schutzkonto (Intern, Lifetime, die fünf Konten der Liste `NOTES`).
- wer zusätzlich eine Zahlungspause hat. Dann läuft die Zahlungsausfall-Regel mit 7 Tagen Frist.
- wer unter einer anderen Mail gleichen Namens weiterzahlt. Der Fall wird dir zum Prüfen gemeldet.
- wer eine zweite, laufende Bestellung hat (zum Beispiel Wechsel vom Monats- auf das Jahresabo).

## Die Meldung an dich

Sie kommt in der Sammel-Nachricht des Abgleichs, nur wenn sich etwas geändert hat:

- **Neue Kündigung bei Ablefy:** Name, Konto, gekündigt am, Entzug am, Telegram-ID ja oder nein.
- **Kündigung zurückgenommen:** Name, Konto, „Abo läuft wieder seit …“, Zeile zurückgezogen.
- **Bitte prüfen:** Kündiger, der unter anderer Mail weiterzahlt.

Close zeigt das Entzugsdatum am nächsten Morgen von selbst (Nacht-Sync). Steht „Telegram-ID nein“ in der Meldung, sperrt der Job am Laufzeitende nur Dashboard und Close und widerruft den Link.

## Warum die Regel „gilt noch“ nötig ist: der Fall Scharfenberg

Enrico Scharfenberg (292) hat am 25.10. gekündigt, zum 01.11. Am 13.11. hat er das Abo wieder aufgenommen und gezahlt, Ablefy führt es seitdem als aktiv, nächste Rate 13.12. Der Lese-Check (v4) meldete ihn trotzdem als „gekündigt, bezahlt bis 13.12.“. **Das war falsch, er ist ein zahlender Kunde.** Er hat deshalb keine Zeile bekommen.

Geprüft über alle 675 Bestellungen: 194 sind gekündigt, keine zweimal. Nur bei zwei kam nach der Kündigung noch eine Zahlung, beide Male zusammen mit „Abo läuft wieder“ (Scharfenberg und dein eigenes Konto). Die Regel trennt die Fälle also sauber.

## Was am Code geändert wird

1. **`(C) check_nichtzahler.py` (v4 → v5):** Der Check merkt sich je Bestellung, ob nach der Kündigung „Abo läuft wieder“ kam. Dann gilt die Bestellung nicht mehr als gekündigt. Neue Felder für den Abgleich: „Kündigung gilt“ und „wieder aufgenommen am“. Erwartete Wirkung auf die echten Daten: höchstens zwei Konten (292 und dein eigenes). Ob das stimmt, zeigt der Vorher-Nachher-Test.
2. **`(C) nichtzahler_abgleich.py`:** neuer Schritt in der Planung, im Schreiben, im Bericht und in der Sammel-Nachricht. Offene Zeilen der neuen Quelle werden zurückgezogen, wenn die Kündigung nicht mehr gilt.
3. **`(C) revoke_access_daily.py`:** keine Änderung.
4. **`(C) test_nichtzahler_abgleich.py`:** neue Testfälle, siehe unten. Die 105 bestehenden müssen weiter bestehen.

## Test, bevor irgendetwas scharf wird

**Trockentest mit erfundenen Konten (wie bisher, nichts Echtes):**
- Kündigung → genau eine Zeile zum Laufzeitende, zweiter Lauf legt keine zweite an.
- Vorhandene Support-Zeile → keine zweite Zeile.
- Schutzkonto → keine Zeile.
- Wiederaufnahme vor dem Ende → Zeile zurückgezogen, Meldung.
- Muster Scharfenberg (Kündigung, später wieder aufgenommen) → keine Zeile.
- Kündigung, deren Ende schon vorbei ist → Zeile für morgen, nicht für heute.
- Kündigung plus Zahlungspause → nur die Zahlungsausfall-Zeile.
- Am Laufzeitende entfernt der Job, mit und ohne Telegram-ID. Kommt vorher eine neue Zahlung, bricht er ab.
- Text der Sammel-Nachricht.

**Vorher-Nachher mit echten Daten (nur lesend):**
- Gegen die Sicherung von heute 17:59 UTC, also vor den von Hand angelegten Zeilen: Der Abgleich muss genau Quinke, Baur und Schnell finden und Scharfenberg nicht.
- Gegen die heutige Datenbank: 0 neue Zeilen.
- Alter Check gegen neuen Check über alle Konten: Unterschied nur bei 292 und deinem eigenen Konto.

## Was der Abgleich auch danach nicht sieht

- **Jahresabo mit Monatsraten (Plan 610909):** Ablefy schickt bei einer Kündigung nicht immer ein Event. Neun offene Zeilen (acht Konten) stammen aus Support-Meldungen, zu denen bei Ablefy kein Kündigungs-Event vorliegt, darunter die Jahresabos mit Monatsraten. Für diese Kunden bleibt es bei Support-Bot und Ansage.
- **Kündigung am letzten Tag:** Wer erst nach 08:45 UTC am letzten Tag kündigt, wird am Folgetag erkannt und am Tag darauf entfernt, also einen Tag später als üblich.
- **Wiederaufnahme nach dem Entzug:** läuft wie heute über die automatische Reaktivierung (neuer Link per Mail, Nachricht an dich).

## Offene Entscheidung dazu

Support-Kündigungen stehen seit September als `permanent` in der Tabelle (Dauerbann, der bei neuer Zahlung von selbst aufgehoben wird). Deine Ansage vom 04.12. lautet „wie bei allen Selbst-Kündigern: ohne Sperre“. Mein Vorschlag: neue Ablefy-Zeilen als `kulanz`, die bestehenden Support-Zeilen nicht anfassen. Am Sonntag 06.12. läuft Mentzer (Zeile 33) deshalb als `permanent`, Quinke und Baur als `kulanz`. Wenn du das einheitlich willst, sag es, dann stelle ich die offenen Support-Zeilen um.

**Entschieden (Max W., 04.12.): „Mentzer: so lassen.“** Die bestehenden Support-Zeilen bleiben `permanent`, neue Ablefy-Zeilen werden `kulanz`.

## Reihenfolge, Empfehlung

1. **Montag 07.12.:** Probelauf, dein Ja, die Automatik geht scharf, so wie sie getestet ist (105/105). Der Kündiger-Schritt ist nicht dabei. Grund: Er ändert den Check, und der soll nicht am Tag des Scharfschaltens neu sein.
2. **Danach, eigener Schritt:** Bau und Trockentest des Kündiger-Schritts, Vorher-Nachher mit echten Daten, Probelauf, dein Ja.
3. **Bis dahin** zeige ich dir beim Probelauf am Montag jede neue Ablefy-Kündigung ohne Zeile. Das Lese-Skript dafür gibt es schon.

## Antwort auf deine Frage: weitere Kündiger in den nächsten 30 Tagen

**Nein, außer den vier gibt es keinen weiteren ohne Zeile.** Stand 04.12., 18:42 UTC, alle 270 aktiven Konten:

| Konto | Laufzeitende | Zeile |
|---|---|---|
| Marc Mentzer (373) | 06.12. | 33, Support-Kündigung |
| Martin Quinke (383) | 06.12. | 100, heute angelegt |
| Andreas Baur (495) | 06.12. | 101, heute angelegt |
| Ediz Moumin (493) | 08.12. | 36, Support-Kündigung |
| Francisco Schnell (487) | 16.12. | 102, heute angelegt |
| Paul Kremser (125) | 28.12. | 48, Support-Kündigung, bei Ablefy kein Kündigungs-Event |
| Frank Dischereit (244) | 30.12. | 37, Support-Kündigung |

- Scharfenberg (292) steht nicht in der Tabelle, weil er kein Kündiger mehr ist.
- Später als 30 Tage: ein Konto mit Kündigung bei Ablefy (Nimsky, 28.06.2027), es hat eine Zeile. Keines ohne Zeile.
- Fünf Schutzkonten haben eine alte Ablefy-Kündigung aus dem Sommer und bewusst keine Zeile (30, 31, 49, 77, 201).
