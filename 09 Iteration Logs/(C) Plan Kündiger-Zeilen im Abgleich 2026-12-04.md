# (C) Plan: Ablefy-Kündiger bekommen von selbst eine Entzugs-Zeile
> ↩ [[CLAUDE|FCT Copytrading]] · gehört zu [[09 Iteration Logs/(C) Nichtzahler-Check 2026-12-04|(C) Nichtzahler-Check 2026-12-04]] · Stand 04.12.2026, 18:45 UTC

Auftrag Max W. (04.12.): „Wer nur bei Ablefy kündigt, bekommt heute nie eine Zeile. Leg mir bis Montag einen Plan vor, wie der neue Abgleich für solche Kündiger von selbst eine Zeile zum Laufzeitende anlegt und mir das meldet. Noch nichts bauen.“

**Gebaut ist nichts.** Antwort Max W. (04.12., spät): „einverstanden wie empfohlen. Am Montag geht die Automatik scharf, wie sie getestet ist, der Kündiger-Schritt kommt danach mit eigenem Ja.“ Der Bau wartet also auf dieses eigene Ja. **Stand 07.12.:** Die Automatik ist seit 10:11 UTC scharf (ohne Kündiger-Schritt). Max W. am 07.12.: „Der Kündiger-Schritt kommt danach als eigener Schritt mit eigenem Ja, nicht heute.“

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
