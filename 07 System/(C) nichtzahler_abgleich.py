#!/usr/bin/env python3
"""(C) nichtzahler_abgleich.py — taeglicher Abgleich: Zahlungsausfall -> Entzugs-Zeile mit 7 Tagen Frist,
seit 2026-12-09 dazu der Kuendiger-Schritt: Kuendigung bei Ablefy -> Entzugs-Zeile zum Laufzeitende.

Schliesst die Luecke vom 07.09.2026: ein Zahlungsausfall bei Ablefy (payment.error, Pause/REVOKE)
loeste bei uns nichts aus, der Kunde blieb in den Gruppen. Dieser Abgleich entfernt niemanden selbst.
Er legt nur Zeilen in scheduled_access_revocations an, die der Ablauf-Job (revoke_access_daily.py,
08:55 UTC) am Faelligkeitstag abarbeitet. Der Webhook des Dashboards bleibt unangetastet.

  (ohne Flag)   PROBE: zeigt, was passieren wuerde. Datenbank nur lesend, kein Telegram, kein Token.
  --apply       schreibt Zeilen und schickt Max eine Sammel-DM (nur wenn sich etwas geaendert hat)
  --kuendiger   schaltet den Kuendiger-Schritt ein. Ohne den Schalter wird er nur im Bericht gezeigt,
                geschrieben und gemeldet wird dann nichts davon (der Zahlungsausfall-Teil laeuft wie bisher).

Aufruf:  cd /home/botuser/scripts && python3 nichtzahler_abgleich.py --stichtag 2026-12-05 [--kuendiger] [--apply]
  --stichtag JJJJ-MM-TT   Pflicht. Nur Ausfaelle AB diesem Tag laufen automatisch. Alles davor ist
                          Altbestand: wird gemeldet, aber nicht angefasst (Entscheidung Max W.).
  --now ISO, --db PFAD    nur in der Probe (Stichzeit simulieren, Sicherung pruefen)
  --json                  Plan maschinenlesbar ausgeben (nur in der Probe)

Regeln (Freigabe Max W. 04.12.2026):
  1. Ausloeser: aktives, bezahltes Konto, das laut check_nichtzahler.py (v4, OHNE Kulanztage) in
     Gruppe A (Ablefy hat pausiert) oder C (Zahlung fehlgeschlagen, kein Entzug durch Ablefy) steht.
  2. Zeile: mode kulanz (ohne Sperre), source zahlungsausfall, revoke_at = Ausfalltag + 7 Tage,
     fruehestens morgen. Close zeigt das Datum ueber den bestehenden Zugangs-Sync.
  3. Zahlt der Kunde in der Frist, wird die Zeile zurueckgezogen (aborted_paid). Zahlt jemand mit
     demselben Namen unter anderer E-Mail, wird sie angehalten (aborted_namenstreffer) und gemeldet.
  4. Keine Zeile fuer: Schutzkonten (Intern, Lifetime, Liste NOTES im Check), Namens-Treffer unter
     anderer E-Mail, Konten mit offener Zahlungsausfall-Zeile, Konten mit einer anderen offenen
     Zeile, die frueher faellig ist, und den Altbestand vor dem Stichtag.
  5. Selbst-Kuendiger (B), nie bezahlt ohne Entzug (E) und unklare Faelle (F) stehen nur im Bericht.

Kuendiger-Schritt (Plan vom 04.12.2026, Schalter --kuendiger, braucht check_nichtzahler.py v5):
  6. Ausloeser: aktives, bezahltes Konto, dessen Bestellung bei Ablefy gekuendigt ist, und die
     Kuendigung gilt noch (danach kam kein Event mit dem Status 'active_subscription').
  7. Zeile: mode kulanz (ohne Sperre), source ablefy_kuendigung, revoke_at = Laufzeitende laut Ablefy,
     fruehestens morgen. valid_until = dieses Ende bzw. das spaeteste bekannte Zugangsende, damit
     der Job nur bei einem NEUEN Zugang von Ablefy abbricht (had_regrant).
  8. Laeuft das Abo wieder oder gibt es eine zweite laufende Bestellung, wird die Zeile zurueckgezogen
     (aborted_regrant) und gemeldet. Bei einer Zahlungspause bleibt sie stehen, dazu greift Regel 1.
  9. Keine Zeile fuer: Konten mit irgendeiner offenen Zeile, Schutzkonten, Konten ohne Status 'paid',
     und Kuendigungen, zu denen es schon einmal eine Zeile gab (jede Kuendigung nur einmal).
     Zahlt jemand mit demselben Namen unter anderer E-Mail, entsteht nur ein Vermerk
     (Zeile mit Status aborted_namenstreffer, die der Job nie ausfuehrt) und eine Meldung.
 10. Nur Meldung: offene Zeile aus anderer Quelle (Support, Max), obwohl das Abo laut Ablefy wieder laeuft.
"""
import argparse
import json
import os
import sqlite3
import sys
from datetime import date, datetime, timedelta, timezone

FRIST_TAGE = 7
QUELLE = "zahlungsausfall"
QUELLE_KUENDIGUNG = "ablefy_kuendigung"
FRISCH_STUNDEN = 25      # "seit dem letzten Lauf" fuer Meldungen ohne eigene Zeile
LOG = os.environ.get("CT_ABGLEICH_LOG") or "nichtzahler_abgleich.log"
HIER = os.path.dirname(os.path.abspath(__file__))


def log(msg):
    line = f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} {msg}"
    print(line)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def lade_check():
    """check_nichtzahler (v5) laden. Eine aeltere Fassung liefe beim Import los -> gar nicht erst importieren."""
    with open(os.path.join(HIER, "check_nichtzahler.py"), encoding="utf-8") as f:
        quelltext = f.read()
    if "def pruefe_alle(" not in quelltext:
        raise ImportError("check_nichtzahler.py neben diesem Script ist aelter als v4")
    if "def kuendigung(" not in quelltext:
        raise ImportError("check_nichtzahler.py neben diesem Script ist aelter als v5 (Kuendiger-Schritt)")
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    import check_nichtzahler
    return check_nichtzahler


def lade_job():
    """Ablauf-Job laden (nur fuer die DM ueber seine tg()-Funktion). Die alte Fassung liefe beim Import los."""
    with open(os.path.join(HIER, "revoke_access_daily.py"), encoding="utf-8") as f:
        if 'if __name__ == "__main__":' not in f.read():
            raise ImportError("revoke_access_daily.py ist die alte Fassung ohne Import-Schutz")
    if HIER not in sys.path:
        sys.path.insert(0, HIER)
    import revoke_access_daily
    return revoke_access_daily


def standard_db():
    return os.path.join(os.environ.get("CT_BOTDIR") or os.path.join("..", "copy-trading-bot"), "copy_trading.db")


def de(d):
    return d.strftime("%d.%m.%Y") if d else "-"


def grund(r):
    zahl = f"{r['n_pay']} Zahlung(en), letzte am {de(r['last_pay'])}" if r["n_pay"] else "nie erfolgreich bezahlt"
    if r["cat"] == "A":
        kern = f"Ablefy pausiert seit {de(r['ausfall'])} ({r['pause_state']})"
    else:
        kern = f"Zahlung fehlgeschlagen am {de(r['ausfall'])}, kein Entzug durch Ablefy"
    return (f"Zahlungsausfall: {kern}, {zahl}, bezahlt bis {de(r['paid_until'])}. Automatischer Abgleich, "
            f"Frist {FRIST_TAGE} Tage, ohne Sperre; bei Nachzahlung Auto-Reaktivierung.")


def zugangsende(r):
    """valid_until fuer die Zeile: ehrlich "bezahlt bis", NICHT Ablefys Zugangsende.

    Ablefy vergibt bei einer Kuendigung ein Zugangsende, das ueber den bezahlten Zeitraum
    hinausgehen kann. Der Job prueft Zahlungsausfall-Zeilen deshalb ueber den Zahlungs-Check
    und nicht ueber had_regrant().
    """
    d = r["paid_until"] or r["end"] or r["ausfall"]
    return d.strftime("%Y-%m-%dT%H:%M:%SZ") if d else ""


def z_iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ") if d else ""


def grund_kuendigung(r):
    return (f"Kuendigung bei Ablefy am {de(r['kuend_am'])} (Order {r['kuend_oid']}), Laufzeitende laut Ablefy "
            f"{de(r['kuend_ende'])}. Automatischer Abgleich (Kuendiger-Schritt), ohne Sperre; laeuft das Abo "
            f"vorher wieder, wird die Zeile zurueckgezogen.")


def plane_kuendiger(con, now, recs, nach_id, offene, plan, chk):
    """Kuendiger-Schritt, nur lesen. Fuellt die k_-Listen im Plan."""
    morgen = (now + timedelta(days=1)).date()
    alle = [tuple(z) for z in con.execute(
        "SELECT id, dashboard_user_id, COALESCE(status,''), COALESCE(source,''), COALESCE(created_at,'') "
        "FROM scheduled_access_revocations ORDER BY id")]
    angelegt = {z[0]: chk.ts(z[4]) for z in alle}

    # 1) Offene Kuendiger-Zeilen: gilt die Kuendigung noch?
    for rid, duid, email, name, revoke_at, source in offene:
        if source != QUELLE_KUENDIGUNG:
            continue
        r = nach_id.get(duid)
        eintrag = {"zeile": rid, "id": duid, "name": name or (r["name"] if r else "?"), "email": email,
                   "revoke_at": revoke_at}
        if r is None:
            plan["k_laeuft"].append({**eintrag, "hinweis": "Konto nicht gefunden, der Job prueft selbst"})
        elif r["kuend"] and r["alt"]:
            plan["k_rueckzug"].append({**eintrag, "status": "aborted_namenstreffer",
                                       "result": "Namens-Treffer, bitte pruefen: " + r["alt"], "info": r["alt"]})
        elif r["kuend"]:
            plan["k_laeuft"].append({**eintrag, "hinweis": f"gekuendigt am {de(r['kuend_am'])}, Laufzeitende "
                                                           f"laut Ablefy {de(r['kuend_ende'])}"})
        elif r["kuend_hinweis"].startswith("Zahlungspause"):
            plan["k_laeuft"].append({**eintrag, "hinweis": r["kuend_hinweis"] + " (Zeile bleibt stehen)"})
        else:
            if r["kuend_hinweis"]:
                info = r["kuend_hinweis"]
            elif r["resumed"]:
                info = f"Abo laeuft wieder seit {de(r['resumed'])}"
            else:
                info = "bei Ablefy liegt keine gueltige Kuendigung mehr vor"
            plan["k_rueckzug"].append({**eintrag, "status": "aborted_regrant",
                                       "result": "Kuendigung gilt nicht mehr: " + info, "info": info})

    # 2) Nur Meldung: offene Zeile aus anderer Quelle, aber das Abo laeuft laut Ablefy wieder
    for rid, duid, email, name, revoke_at, source in offene:
        if source in (QUELLE, QUELLE_KUENDIGUNG):
            continue
        r = nach_id.get(duid)
        if r is None or r["active"] != 1 or r["cat"] != "OK" or r["kuend"] or not r["resumed"]:
            continue
        seit = angelegt.get(rid)
        if seit and r["resumed"] > seit:
            plan["k_andere_wieder"].append({
                "zeile": rid, "id": duid, "name": name or r["name"], "revoke_at": revoke_at, "quelle": source,
                "resumed": r["resumed"], "frisch": now - r["resumed"] <= timedelta(hours=FRISCH_STUNDEN)})

    # 3) Neue Kuendigungen
    for r in recs:
        if r["active"] != 1 or not r["kuend"]:
            continue
        if r["pstat"] != "paid":
            plan["k_status"].append(r)
            continue
        if r["schutz"]:
            plan["k_schutz"].append(r)
            continue
        vorhandene = [z for z in offene if z[1] == r["id"] or (z[2] and z[2].lower() == r["email"].lower())]
        if any(z[5] == QUELLE_KUENDIGUNG for z in vorhandene):
            continue                                            # steht schon unter 1)
        if vorhandene:
            z = min(vorhandene, key=lambda x: x[4] or "9999")
            plan["k_hat_zeile"].append({"rec": r, "zeile": z[0], "revoke_at": z[4], "quelle": z[5]})
            continue
        frueher = [z for z in alle if z[1] == r["id"] and z[2] != "pending"
                   and angelegt.get(z[0]) and angelegt[z[0]] >= r["kuend_am"]]
        if frueher:
            plan["k_erledigt"].append({"rec": r, "zeile": frueher[-1][0], "status": frueher[-1][2],
                                       "quelle": frueher[-1][3]})
            continue
        ende = r["kuend_ende"]
        geplant = max(ende.date() if ende else morgen, morgen).isoformat()
        gueltig = max([d for d in (ende, r["grant_max"]) if d], default=None)
        eintrag = {
            "id": r["id"], "customer_id": r["customer_id"], "email": r["email"], "name": r["name"],
            "revoke_at": geplant, "valid_until": z_iso(gueltig), "link": r["link"] or None,
            "tg": int(r["tg"]) if r["tg"].isdigit() else None, "reason": grund_kuendigung(r),
            "kuend_am": r["kuend_am"].date().isoformat(), "ende": ende.date().isoformat() if ende else "",
            "abgelaufen": bool(ende and ende.date() < now.date()), "zeile": None}
        if r["alt"]:
            plan["k_treffer"].append({**eintrag, "status": "aborted_namenstreffer", "info": r["alt"],
                                      "result": "Namens-Treffer, bitte pruefen: " + r["alt"]})
        else:
            plan["k_neu"].append({**eintrag, "status": "pending", "result": None})


def plane(con, now, stichtag, chk):
    """Nur lesen: was waere zu tun? -> dict mit Listen."""
    recs = chk.pruefe_alle(con, now, kulanz_tage=0, nur_aktive=False)
    nach_id = {r["id"]: r for r in recs}
    offene = [tuple(z) for z in con.execute(
        "SELECT id, dashboard_user_id, COALESCE(email,''), COALESCE(name,''), COALESCE(revoke_at,''), "
        "COALESCE(source,'') FROM scheduled_access_revocations WHERE status='pending' ORDER BY id")]
    plan = {"neu": [], "rueckzug": [], "laeuft": [], "altbestand": [], "namenstreffer": [], "schutz": [],
            "frueher": [], "nicht_bezahlt_status": [], "nur_bericht": {"B": [], "E": [], "F": []},
            "k_neu": [], "k_treffer": [], "k_rueckzug": [], "k_laeuft": [], "k_hat_zeile": [], "k_erledigt": [],
            "k_schutz": [], "k_status": [], "k_andere_wieder": []}

    # 1) Offene Zahlungsausfall-Zeilen: hat der Kunde inzwischen gezahlt?
    for rid, duid, email, name, revoke_at, source in offene:
        if source != QUELLE:
            continue
        r = nach_id.get(duid)
        eintrag = {"zeile": rid, "id": duid, "name": name or (r["name"] if r else "?"), "email": email,
                   "revoke_at": revoke_at}
        if r is None:
            plan["laeuft"].append({**eintrag, "hinweis": "Konto nicht gefunden, der Job setzt die Zeile aus"})
        elif r["cat"] == "OK":
            plan["rueckzug"].append({**eintrag, "status": "aborted_paid",
                                     "result": "Zahlung eingegangen: " + r["warum"], "info": r["warum"]})
        elif r["alt"]:
            plan["rueckzug"].append({**eintrag, "status": "aborted_namenstreffer",
                                     "result": "Namens-Treffer, bitte pruefen: " + r["alt"], "info": r["alt"]})
        else:
            plan["laeuft"].append({**eintrag, "hinweis": r["warum"]})

    # 2) Neue Ausfaelle
    morgen = (now + timedelta(days=1)).date()
    for r in recs:
        if r["active"] != 1 or r["cat"] == "OK":
            continue
        if r["cat"] not in ("A", "C") or r["ausfall"] is None:
            plan["nur_bericht"].setdefault(r["cat"], []).append(r)
            continue
        if r["pstat"] != "paid":
            plan["nicht_bezahlt_status"].append(r)
            continue
        if r["schutz"]:
            plan["schutz"].append(r)
            continue
        if r["alt"]:
            plan["namenstreffer"].append(r)
            continue
        ausfall = r["ausfall"].date()
        if ausfall < stichtag:
            plan["altbestand"].append(r)
            continue
        vorhandene = [z for z in offene if z[1] == r["id"] or (z[2] and z[2].lower() == r["email"].lower())]
        if any(z[5] == QUELLE for z in vorhandene):
            continue                                            # steht schon unter 1)
        geplant = max(ausfall + timedelta(days=FRIST_TAGE), morgen).isoformat()
        frueher = [z for z in vorhandene if z[4] and z[4][:10] <= geplant]
        if frueher:
            plan["frueher"].append({"rec": r, "zeile": frueher[0][0], "revoke_at": frueher[0][4], "quelle": frueher[0][5]})
            continue
        plan["neu"].append({
            "id": r["id"], "customer_id": r["customer_id"], "email": r["email"], "name": r["name"],
            "revoke_at": geplant, "valid_until": zugangsende(r), "link": r["link"] or None,
            "tg": int(r["tg"]) if r["tg"].isdigit() else None, "reason": grund(r),
            "ausfall": ausfall.isoformat(), "cat": r["cat"], "zeile": None})

    plane_kuendiger(con, now, recs, nach_id, offene, plan, chk)
    return plan


def schreibe(con, plan, now, kuendiger=False):
    """Plan in die Tabelle schreiben (eine Transaktion). Der Kuendiger-Teil nur mit kuendiger=True."""
    jetzt = now.isoformat(timespec="seconds")
    with con:
        for n in plan["neu"]:
            # Doppel-Schutz, falls seit dem Planen schon eine Zeile entstanden ist
            if con.execute("SELECT 1 FROM scheduled_access_revocations WHERE status='pending' AND source=? "
                           "AND dashboard_user_id=?", (QUELLE, n["id"])).fetchone():
                n["zeile"] = -1
                continue
            cur = con.execute(
                "INSERT INTO scheduled_access_revocations (dashboard_user_id, customer_id, email, name, revoke_at, "
                "valid_until, invite_link, telegram_user_id, mode, source, reason, status, created_at) "
                "VALUES (?,?,?,?,?,?,?,?, 'kulanz', ?, ?, 'pending', ?)",
                (n["id"], n["customer_id"], n["email"], n["name"], n["revoke_at"], n["valid_until"], n["link"],
                 n["tg"], QUELLE, n["reason"], jetzt))
            n["zeile"] = cur.lastrowid
        for z in plan["rueckzug"]:
            z["geschrieben"] = con.execute(
                "UPDATE scheduled_access_revocations SET status=?, executed_at=?, result=? "
                "WHERE id=? AND status='pending'", (z["status"], jetzt, z["result"], z["zeile"])).rowcount
        if kuendiger:
            for n in plan["k_neu"] + plan["k_treffer"]:
                # Doppel-Schutz: inzwischen irgendeine offene Zeile oder schon eine Zeile dieser Quelle seit dem Planen
                if con.execute("SELECT 1 FROM scheduled_access_revocations WHERE dashboard_user_id=? AND "
                               "(status='pending' OR (source=? AND created_at>=?))",
                               (n["id"], QUELLE_KUENDIGUNG, jetzt)).fetchone():
                    n["zeile"] = -1
                    continue
                vermerk = n["status"] != "pending"
                cur = con.execute(
                    "INSERT INTO scheduled_access_revocations (dashboard_user_id, customer_id, email, name, revoke_at, "
                    "valid_until, invite_link, telegram_user_id, mode, source, reason, status, created_at, "
                    "executed_at, result) VALUES (?,?,?,?,?,?,?,?, 'kulanz', ?, ?, ?, ?, ?, ?)",
                    (n["id"], n["customer_id"], n["email"], n["name"], n["revoke_at"], n["valid_until"], n["link"],
                     n["tg"], QUELLE_KUENDIGUNG, n["reason"], n["status"], jetzt, jetzt if vermerk else None,
                     n["result"]))
                n["zeile"] = cur.lastrowid
            for z in plan["k_rueckzug"]:
                z["geschrieben"] = con.execute(
                    "UPDATE scheduled_access_revocations SET status=?, executed_at=?, result=? "
                    "WHERE id=? AND status='pending'", (z["status"], jetzt, z["result"], z["zeile"])).rowcount
    plan["neu"] = [n for n in plan["neu"] if n["zeile"] != -1]
    plan["k_neu"] = [n for n in plan["k_neu"] if n["zeile"] != -1]
    plan["k_treffer"] = [n for n in plan["k_treffer"] if n["zeile"] != -1]


def tag(s):
    """'2026-12-12' -> '12.12.'"""
    return f"{s[8:10]}.{s[5:7]}." if s and len(s) >= 10 else (s or "-")


def bericht_kuendiger(plan, an):
    """Berichtszeilen des Kuendiger-Schritts."""
    z = ["--- Kuendiger-Schritt (" + ("EIN" if an else "AUS: nur Bericht, nichts geschrieben, keine Meldung") + ") ---"]
    z.append(f"KUENDIGER NEU ({len(plan['k_neu'])}): Zeile zum Laufzeitende")
    for n in plan["k_neu"]:
        z.append(f"  id {n['id']:>3} {n['name'][:28]:28} gekuendigt am {tag(n['kuend_am'])}, Laufzeitende {tag(n['ende'])} "
                 f"-> Entzug am {tag(n['revoke_at'])} | Telegram-ID {'ja' if n['tg'] else 'NEIN (nur DB + Link)'}"
                 + (" | Ende schon vorbei" if n["abgelaufen"] else ""))
    z.append(f"KUENDIGER NAMENS-TREFFER ({len(plan['k_treffer'])}): nur Vermerk, bitte pruefen")
    for n in plan["k_treffer"]:
        z.append(f"  id {n['id']:>3} {n['name'][:28]:28} gekuendigt am {tag(n['kuend_am'])}, Laufzeitende {tag(n['ende'])} "
                 f"| {n['info']}")
    z.append(f"KUENDIGUNG ZURUECKGENOMMEN ({len(plan['k_rueckzug'])}): Zeile zurueckgezogen")
    for r in plan["k_rueckzug"]:
        z.append(f"  Zeile {r['zeile']} id {r['id']} {r['name'][:28]:28} -> {r['status']} | {r['info']}")
    z.append(f"KUENDIGER-ZEILEN OFFEN ({len(plan['k_laeuft'])})")
    for r in plan["k_laeuft"]:
        z.append(f"  Zeile {r['zeile']} id {r['id']} {r['name'][:28]:28} Entzug am {tag(r['revoke_at'])} | {r['hinweis']}")
    z.append(f"KUENDIGER MIT ANDERER OFFENER ZEILE ({len(plan['k_hat_zeile'])}): keine zweite Zeile")
    for f in sorted(plan["k_hat_zeile"], key=lambda x: x["revoke_at"] or ""):
        ende = f["rec"]["kuend_ende"]
        abw = "" if (ende and f["revoke_at"][:10] == ende.date().isoformat()) else f" | Ablefy-Ende {de(ende)} weicht ab"
        z.append(f"  id {f['rec']['id']:>3} {f['rec']['name'][:28]:28} Zeile {f['zeile']} ({f['quelle']}) am "
                 f"{tag(f['revoke_at'])}{abw}")
    z.append(f"KUENDIGUNG SCHON EINMAL BEHANDELT ({len(plan['k_erledigt'])}): keine neue Zeile")
    for f in plan["k_erledigt"]:
        z.append(f"  id {f['rec']['id']:>3} {f['rec']['name'][:28]:28} Zeile {f['zeile']} ({f['quelle']}, {f['status']}), "
                 f"Laufzeitende {de(f['rec']['kuend_ende'])}")
    z.append(f"KUENDIGER SCHUTZKONTEN ({len(plan['k_schutz'])}): keine Zeile"
             + (" (" + ", ".join(str(r["id"]) for r in plan["k_schutz"]) + ")" if plan["k_schutz"] else ""))
    z.append(f"KUENDIGER OHNE STATUS 'paid' ({len(plan['k_status'])}): keine Zeile"
             + (" (" + ", ".join(f"{r['id']} {r['pstat']}" for r in plan["k_status"]) + ")" if plan["k_status"] else ""))
    z.append(f"ZEILE OFFEN, ABO LAEUFT WIEDER ({len(plan['k_andere_wieder'])}): andere Quelle, nur Meldung")
    for f in plan["k_andere_wieder"]:
        z.append(f"  Zeile {f['zeile']} ({f['quelle']}) id {f['id']} {f['name'][:28]:28} Entzug am {tag(f['revoke_at'])} "
                 f"| Abo laeuft wieder seit {de(f['resumed'])}")
    return z


def bericht(plan, now, stichtag, modus, kuendiger=False):
    z = [f"=== Nichtzahler-Abgleich {modus} — Stand {now:%Y-%m-%d %H:%M} UTC, Stichtag {stichtag.isoformat()}, "
         f"Frist {FRIST_TAGE} Tage ==="]
    z.append(f"NEU ({len(plan['neu'])}): Zeile mit Frist")
    for n in plan["neu"]:
        z.append(f"  id {n['id']:>3} {n['name'][:28]:28} Ausfall {tag(n['ausfall'])} -> Entzug am {tag(n['revoke_at'])} "
                 f"| Telegram-ID {'ja' if n['tg'] else 'NEIN (nur DB + Link, dann von Hand)'} | Gruppe {n['cat']}")
    z.append(f"ZURUECKGEZOGEN ({len(plan['rueckzug'])}): gezahlt oder Namens-Treffer")
    for r in plan["rueckzug"]:
        z.append(f"  Zeile {r['zeile']} id {r['id']} {r['name'][:28]:28} -> {r['status']} | {r['info']}")
    z.append(f"IN DER FRIST ({len(plan['laeuft'])}): offene Zahlungsausfall-Zeilen")
    for r in plan["laeuft"]:
        z.append(f"  Zeile {r['zeile']} id {r['id']} {r['name'][:28]:28} Entzug am {tag(r['revoke_at'])} | {r['hinweis']}")
    z.append(f"ALTBESTAND ({len(plan['altbestand'])}): Ausfall vor dem Stichtag, nur Meldung")
    for r in sorted(plan["altbestand"], key=lambda x: x["ausfall"]):
        z.append(f"  id {r['id']:>3} {r['name'][:28]:28} Ausfall {de(r['ausfall'])} ({(now - r['ausfall']).days} T) "
                 f"| Telegram-ID {'ja' if r['tg'] else 'nein'} | {r['warum']}")
    z.append(f"NAMENS-TREFFER ({len(plan['namenstreffer'])}): keine Zeile, bitte pruefen")
    for r in plan["namenstreffer"]:
        z.append(f"  id {r['id']:>3} {r['name'][:28]:28} {r['warum']} | {r['alt']}")
    z.append(f"SCHUTZKONTEN ({len(plan['schutz'])}): keine Zeile")
    for r in plan["schutz"]:
        z.append(f"  id {r['id']:>3} {r['name'][:28]:28} {r['schutz']}")
    z.append(f"ANDERE ZEILE FRUEHER FAELLIG ({len(plan['frueher'])}): keine zweite Zeile")
    for f in plan["frueher"]:
        z.append(f"  id {f['rec']['id']:>3} {f['rec']['name'][:28]:28} Zeile {f['zeile']} ({f['quelle']}) am {tag(f['revoke_at'])}")
    z.append(f"AKTIV OHNE STATUS 'paid' ({len(plan['nicht_bezahlt_status'])}): keine Zeile")
    for r in plan["nicht_bezahlt_status"]:
        z.append(f"  id {r['id']:>3} {r['name'][:28]:28} Status {r['pstat']} | {r['warum']}")
    nb = plan["nur_bericht"]
    z.append("NUR BERICHT (keine Automatik): " + " | ".join(
        f"{k}={len(v)} ({', '.join(str(r['id']) for r in v) or '-'})" for k, v in sorted(nb.items())))
    return z + bericht_kuendiger(plan, kuendiger)


def dm_text(plan, now, kuendiger=False):
    """Sammel-DM. Leer, wenn sich nichts geaendert hat. Der Kuendiger-Teil nur mit kuendiger=True."""
    gezahlt = [r for r in plan["rueckzug"] if r["status"] == "aborted_paid" and r.get("geschrieben")]
    treffer = [r for r in plan["rueckzug"] if r["status"] == "aborted_namenstreffer" and r.get("geschrieben")]
    k_neu = plan["k_neu"] if kuendiger else []
    k_weg = [r for r in plan["k_rueckzug"] if r["status"] == "aborted_regrant" and r.get("geschrieben")] if kuendiger else []
    k_pruefen = ([n for n in plan["k_treffer"]]
                 + [r for r in plan["k_rueckzug"] if r["status"] == "aborted_namenstreffer" and r.get("geschrieben")]
                 ) if kuendiger else []
    k_wieder = [f for f in plan["k_andere_wieder"] if f["frisch"]] if kuendiger else []
    if not (plan["neu"] or gezahlt or treffer or k_neu or k_weg or k_pruefen or k_wieder):
        return ""
    t = [f"Nichtzahler-Abgleich {now:%d.%m.%Y}"]
    if plan["neu"]:
        t.append(f"\nNeu, Entzug nach {FRIST_TAGE} Tagen Frist:")
        for n in plan["neu"]:
            t.append(f"• {n['name']} (id {n['id']}): Zahlungsausfall seit {tag(n['ausfall'])}, Entzug am "
                     f"{tag(n['revoke_at'])}" + ("" if n["tg"] else ", keine Telegram-ID"))
    if gezahlt:
        t.append("\nZurückgezogen, hat gezahlt:")
        for r in gezahlt:
            t.append(f"• {r['name']} (id {r['id']}): {r['info']}")
    if treffer:
        t.append("\nAngehalten, bitte prüfen (zahlt evtl. unter anderer Mail):")
        for r in treffer:
            t.append(f"• {r['name']} (id {r['id']}): {r['info']}")
    if k_neu:
        t.append("\nNeue Kündigung bei Ablefy, Entzug zum Laufzeitende:")
        for n in k_neu:
            t.append(f"• {n['name']} (id {n['id']}): gekündigt am {tag(n['kuend_am'])}, Entzug am {tag(n['revoke_at'])}"
                     + (" (Laufzeit war schon vorbei)" if n["abgelaufen"] else "")
                     + (", Telegram-ID ja" if n["tg"] else ", keine Telegram-ID"))
    if k_weg:
        t.append("\nKündigung zurückgenommen, Zeile zurückgezogen:")
        for r in k_weg:
            t.append(f"• {r['name']} (id {r['id']}): {r['info']}")
    if k_pruefen or k_wieder:
        t.append("\nBitte prüfen:")
        for r in k_pruefen:
            t.append(f"• {r['name']} (id {r['id']}): hat bei Ablefy gekündigt, {r['info']}. Keine Entzugs-Zeile.")
        for f in k_wieder:
            t.append(f"• {f['name']} (id {f['id']}): Zeile {f['zeile']} ({f['quelle']}) steht zum {tag(f['revoke_at'])}, "
                     f"das Abo läuft laut Ablefy aber wieder seit {de(f['resumed'])}.")
    return "\n".join(t)


def sende_dm(text):
    """DM an Max ueber die tg()-Funktion des Ablauf-Jobs. Gibt True zurueck, wenn alles rausging."""
    job = lade_job()
    if not job.ADMIN:
        log("DM nicht gesendet: TELEGRAM_CHAT_ID fehlt")
        return False
    ok, teil = True, ""
    for zeile in text.split("\n") + [None]:
        if zeile is None or len(teil) + len(zeile) + 1 > 3500:
            if teil:
                r = job.tg("sendMessage", chat_id=job.ADMIN, text=teil)
                ok = ok and bool(r.get("ok"))
            teil = ""
        if zeile is not None:
            teil += zeile + "\n"
    return ok


def als_json(plan):
    def klein(r):
        return {"id": r["id"], "name": r["name"], "cat": r["cat"], "ausfall": r["ausfall"].strftime("%Y-%m-%d"),
                "tg": bool(r["tg"]), "warum": r["warum"], "alt": r["alt"], "schutz": r["schutz"]}
    return {"neu": plan["neu"], "rueckzug": plan["rueckzug"], "laeuft": plan["laeuft"],
            "altbestand": [klein(r) for r in plan["altbestand"]],
            "namenstreffer": [klein(r) for r in plan["namenstreffer"]],
            "schutz": [klein(r) for r in plan["schutz"]],
            "frueher": [{"id": f["rec"]["id"], "zeile": f["zeile"], "revoke_at": f["revoke_at"]} for f in plan["frueher"]],
            "nicht_bezahlt_status": [klein(r) for r in plan["nicht_bezahlt_status"]],
            "nur_bericht": {k: [r["id"] for r in v] for k, v in plan["nur_bericht"].items()},
            "k_neu": plan["k_neu"], "k_treffer": plan["k_treffer"], "k_rueckzug": plan["k_rueckzug"],
            "k_laeuft": plan["k_laeuft"],
            "k_hat_zeile": [{"id": f["rec"]["id"], "zeile": f["zeile"], "revoke_at": f["revoke_at"],
                             "quelle": f["quelle"]} for f in plan["k_hat_zeile"]],
            "k_erledigt": [{"id": f["rec"]["id"], "zeile": f["zeile"], "status": f["status"]} for f in plan["k_erledigt"]],
            "k_schutz": [r["id"] for r in plan["k_schutz"]], "k_status": [r["id"] for r in plan["k_status"]],
            "k_andere_wieder": [{"id": f["id"], "zeile": f["zeile"], "quelle": f["quelle"],
                                 "resumed": f["resumed"].strftime("%Y-%m-%d")} for f in plan["k_andere_wieder"]]}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Nichtzahler-Abgleich")
    ap.add_argument("--stichtag", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--kuendiger", action="store_true")
    ap.add_argument("--now")
    ap.add_argument("--db")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.apply and (a.now or a.db or a.json):
        print("ABBRUCH: --now, --db und --json sind nur in der Probe erlaubt.")
        return 2
    try:
        stichtag = date.fromisoformat(a.stichtag)
    except ValueError:
        print("ABBRUCH: --stichtag in der Form JJJJ-MM-TT angeben.")
        return 2

    chk = lade_check()
    now = chk.ts(a.now) if a.now else datetime.now(timezone.utc)
    if now is None:
        print("ABBRUCH: --now nicht lesbar (Form 2026-12-07T08:45:00)")
        return 2
    db = a.db or standard_db()
    if a.apply:
        con = sqlite3.connect(db, timeout=15)
        con.execute("PRAGMA busy_timeout=10000")
    else:
        con = chk.oeffne_nur_lesen(db)

    plan = plane(con, now, stichtag, chk)
    if a.json:
        print(json.dumps(als_json(plan), ensure_ascii=False))
        return 0
    if a.apply:
        schreibe(con, plan, now, a.kuendiger)
    for zeile in bericht(plan, now, stichtag, "APPLY" if a.apply else "PROBE", a.kuendiger):
        log(zeile)
    if a.apply:
        text = dm_text(plan, now, a.kuendiger)
        if text:
            try:
                gesendet = sende_dm(text)
            except Exception as e:                     # die Zeilen stehen schon, nur die DM fehlt
                gesendet = False
                log(f"DM-Fehler: {type(e).__name__}: {e}")
            log("Sammel-DM an Max: " + ("gesendet" if gesendet else "NICHT gesendet (Zeilen sind geschrieben)"))
        else:
            log("Keine Aenderung, keine DM.")
    else:
        log("PROBE, nichts geschrieben.")
    con.close()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        log(f"FEHLER: {type(e).__name__}: {e}")
        if "--apply" in sys.argv:
            try:
                _job = lade_job()
                if _job.ADMIN:
                    _job.tg("sendMessage", chat_id=_job.ADMIN,
                            text=f"[NICHTZAHLER-ABGLEICH FEHLER] Der taegliche Abgleich ist abgebrochen: "
                                 f"{type(e).__name__}: {e}. Bitte das Log nichtzahler_abgleich.log ansehen.")
            except Exception:
                pass
        sys.exit(1)
