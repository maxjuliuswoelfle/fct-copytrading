#!/usr/bin/env python3
"""(C) check_nichtzahler.py — NUR LESEN: aktive Kunden ohne bezahlten Zeitraum pruefen (v5, 2026-12-09).

Schreibt NICHTS: Datenbank schreibgeschuetzt (mode=ro). Telegram nur mit --tg und dann nur getChatMember.
Der Bot-Token wird ueber load_env() geladen, nie ausgegeben, nie kopiert, nie in eine Datei geschrieben.

Aufruf (Server 2):
  cd /home/botuser/scripts && python3 check_nichtzahler.py     Liste nach Gruppen
      --tg                       zusaetzlich Telegram-Status je offenem Fall (nur getChatMember)
      --json                     maschinenlesbar (alle aktiven Konten)
      --db PFAD                  andere Datenbank, z. B. eine Sicherung
      --now 2026-12-02T13:27:00  Stichzeit simulieren (Events danach zaehlen nicht)
      --kulanz N                 Kulanztage (Standard 3)

Importierbar: Ereignisse(con), pruefe_alle(con, ...), pruefe_konto(con, konto_id, ...).
Genau diese Logik benutzen der taegliche Abgleich (nichtzahler_abgleich.py) und der Ablauf-Job
(revoke_access_daily.py). Wer hier etwas aendert, laesst danach test_nichtzahler_abgleich.py laufen.

Versionen:
  v1  Ablefy-access_valid_until           -> zu grob (bei Verlaengerungen veraltet, fehlt bei Einmalzahlung)
  v2  letzte Zahlung + 31 T / +365 T      -> falsch bei VORAUSZAHLUNG (Robin Ebner, Manuela Orsag)
  v3  Ablefys Feld 'payments_schedule_next_rate_date' ("naechste Rate faellig am") = verbindlich bezahlt bis
  v4  (2026-12-04) vier Korrekturen an v3:
      1. Kein Vorfilter mehr auf access_valid_until: geprueft werden ALLE aktiven Konten ausser Lifetime.
      2. Eine Zahlung NACH einer Kuendigung zaehlt (bezahlt bis zur naechsten Rate; Fehlalarm Scharfenberg).
      3. Ablefys Kuendigungs-GRANT hebt eine Zahlungspause NICHT auf. Vorher galt ein pausierter
         Nichtzahler nach einer Kuendigung als "bezahlt bis <Ablefy-Enddatum>" (Order 16544298: letzte
         Zahlung 02.10., Pause 02.11., Kuendigung 04.12. mit GRANT bis 01.01.2027). Der Pausentag bleibt
         der ERSTE Zahlungs-REVOKE seit der letzten Zahlung, auch wenn danach ein Kuendigungs-REVOKE kommt.
      4. Eine laufende SEPA-Lastschrift deckt nur, solange danach nichts anderes kam: ein spaeterer
         Fehler, eine Pause oder die Zahlung selbst loesen sie ab.
      Dazu: Logik als Funktionen, JSON-Ausgabe, Spalte "pausiert seit / Tage".
  v5  (2026-12-09) Kuendigungen fuer den Kuendiger-Schritt des Abgleichs:
      1. Eine Kuendigung gilt nur, solange danach kein Event derselben Bestellung mit dem Status
         'active_subscription' kam ("Abo laeuft wieder", in der Regel order.subscription.paying).
         Danach ist die Bestellung nicht mehr gekuendigt (Fall Scharfenberg, Order 16543830:
         Kuendigung 25.10., wieder aufgenommen 13.11., erneut gekuendigt 06.12.).
      2. Neue Felder je Konto: kuend (Kuendigung gilt), kuend_am, kuend_ende, kuend_oid,
         kuend_hinweis, resumed (wieder aufgenommen am), grant_max. kuend ist nur wahr, wenn die
         gekuendigte Bestellung keine Zahlungspause hat und keine zweite Bestellung weiterlaeuft.
      3. Der Namens-Treffer unter anderer E-Mail wird auch fuer Kuendiger gesucht, deren Zugang noch laeuft.
      4. Die Liste fuer Menschen zeigt zusaetzlich die Kuendiger, deren Zugang noch laeuft.

Deckung PRO ORDER unseres Produkts (517561/517562):
  - pausiert:    Ende am Pausentag (erster Zahlungs-REVOKE). Eine SPAETERE Zahlung oder ein neuer
                 Zugangs-GRANT (ausser dem Kuendigungs-GRANT) hebt die Pause auf.
  - gekuendigt:  Ablefys Enddatum aus dem Kuendigungs-GRANT (sonst naechste Rate); eine Zahlung nach
                 der Kuendigung verlaengert bis zur naechsten Rate.
  - sonst:       naechste Rate faellig (ohne Feld: letzte Zahlung + 31 T bzw. + 365 T bei Einmalzahlung)
Kunde gedeckt, wenn irgendeine Order bis jetzt minus Kulanz deckt oder eine SEPA-Lastschrift laeuft.
Mehrfach-Bestellungen zaehlen zusammen (E-Mail inkl. gmail/googlemail-Alias + Order-ID des Kontos).
Fuer offene Faelle zusaetzlich: zahlt jemand mit demselben Vor- + Nachnamen unter ANDERER E-Mail?

Gruppen: OK gedeckt · A Ablefy hat pausiert · B gekuendigt + abgelaufen · C Zahlung fehlgeschlagen ohne
Entzug · E nie bezahlt · F Zeitraum abgelaufen ohne Event. Der Abgleich handelt bei A und C
(Zahlungsausfall) und, ueber das Feld kuend, bei gueltigen Kuendigungen (Kuendiger-Schritt).
"""
import argparse
import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

PRODUKTE = ("517561", "517562")
KULANZ_TAGE = 3          # Liste fuer Menschen. Der Abgleich und der Job rechnen mit 0.
SEPA_TAGE = 10           # so lange gilt eine laufende SEPA-Lastschrift als Deckung
ZAHLUNGS_REVOKE = ("payment_paused", "payment_not_completed", "payment_chargebacked", "payment_refunded")
INTERN_IDS = {10, 11, 13, 74, 160, 210}   # Team-Konten, wie INTERN_S2_IDS im Zugangs-Sync
PID_SQL = ("CAST(COALESCE(json_extract(payload,'$.product.id'), json_extract(payload,'$.product.product_id'), "
           "json_extract(payload,'$.product_id')) AS TEXT)")

NOTES = {
    "max.woelfle5@gmail.com": "INTERN: Max' eigener Account",
    "inaherrmann3@gmx.net": "TEAM/LIFETIME — Marker durch Rate am 03.08. ueberschrieben, NICHT kicken",
    "rico.andres@web.de": "TEAM/LIFETIME — Marker durch Rate am 03.08. ueberschrieben, NICHT kicken",
    "felix.roth87@gmail.com": "Jahresabo bis 28.07.2027 — Ablefy bucht seit der Kuendigung nicht mehr ab",
    "nblock70@googlemail.com": "Jahresabo bis 29.07.2027 — Ablefy bucht seit der Kuendigung nicht mehr ab",
}

LABEL = {"N": "ZAHLT EVTL. UNTER ANDERER E-MAIL (Namens-Treffer, pruefen)",
         "A": "ABLEFY HAT PAUSIERT / ZUGANG ENTZOGEN (Zahlung fehlgeschlagen)",
         "B": "GEKUENDIGT + ABGELAUFEN, NIE ENTFERNT",
         "C": "ZAHLUNG FEHLGESCHLAGEN, KEIN ENTZUG DURCH ABLEFY",
         "E": "NIE ERFOLGREICH BEZAHLT",
         "F": "BEZAHLTER ZEITRAUM ABGELAUFEN, KEIN EVENT (unklar)"}


# --------------------------------------------------------------------------- Hilfen

def ts(s):
    if not s:
        return None
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def aliases(email):
    e = (email or "").lower().strip()
    out = {e}
    if "@" in e:
        loc, dom = e.rsplit("@", 1)
        alt = {"gmail.com": "googlemail.com", "googlemail.com": "gmail.com"}.get(dom)
        if alt:
            out.add(f"{loc}@{alt}")
    return sorted(out)


def fmt(d):
    return d.strftime("%Y-%m-%d") if d else "-"


def _payer(p):
    return p.get("payer") if isinstance(p.get("payer"), dict) else {}


# --------------------------------------------------------------------------- Events

class Ereignisse:
    """Alle Ablefy-Events unserer Produkte, einmal geladen, auffindbar nach Mail, Order und Name."""

    def __init__(self, con):
        self.zeilen = []                       # (created_at, payload-dict), in Eingangsreihenfolge
        self._mail, self._order, self._name = {}, {}, {}
        sql = f"SELECT created_at, payload FROM webhook_logs WHERE {PID_SQL} IN (?, ?) ORDER BY id"
        for created, payload in con.execute(sql, PRODUKTE):
            try:
                p = json.loads(payload)
            except Exception:
                continue
            if not isinstance(p, dict):
                continue
            i = len(self.zeilen)
            self.zeilen.append((created, p))
            payer = _payer(p)
            mail = str(payer.get("email") or "").lower().strip()
            if mail:
                self._mail.setdefault(mail, []).append(i)
            oid = p.get("order_id")
            if oid not in (None, ""):
                self._order.setdefault(str(oid), []).append(i)
            nachname = str(payer.get("last_name") or "").lower().strip()
            if nachname:
                vorname = str(payer.get("first_name") or "").lower().strip()
                self._name.setdefault((vorname, nachname), []).append(i)

    def fuer_konto(self, email, order_id):
        """Events unter der Konto-Mail (inkl. Alias) ODER mit der Order-ID des Kontos."""
        idx = set()
        for m in aliases(email):
            if m:
                idx.update(self._mail.get(m, ()))
        if order_id not in (None, "", "-"):
            idx.update(self._order.get(str(order_id), ()))
        return [self.zeilen[i] for i in sorted(idx)]

    def unter_anderer_mail(self, vorname, nachname, email):
        """Events mit demselben Vor- + Nachnamen, aber einer anderen E-Mail."""
        eigene = set(aliases(email))
        out = []
        for i in self._name.get((vorname.lower().strip(), nachname.lower().strip()), ()):
            mail = str(_payer(self.zeilen[i][1]).get("email") or "").lower().strip()
            if mail and mail not in eigene:
                out.append(self.zeilen[i])
        return out


def _neue_order():
    return {"pays": [], "next_rate": None, "yearly": False,
            "canceled_at": None, "cancel_end": None, "pay_after_cancel": None,
            "resumed_at": None, "canceled_prev": None,   # v5: wieder aufgenommen am / die aufgehobene Kuendigung
            "revoke_at": None,                    # letzter REVOKE, egal welcher Art
            "pause_at": None, "pause_state": "",  # erster Zahlungs-REVOKE seit der letzten Zahlung
            "grant_end": None, "pending_at": None, "err": [], "first_err": None,
            "last_ev": None, "plan": "", "method": set(), "end": None, "paid_until": None}


def analyse(zeilen, now):
    """Wertet Events aus -> (orders, best_end, best_oid, sepa_laeuft, payer_name)."""
    orders, name = {}, ("", "")
    for created, p in zeilen:
        t = ts(created)
        if t is None or t > now:
            continue                                         # Stichzeit simulieren
        oid = str(p.get("order_id", ""))
        o = orders.setdefault(oid, _neue_order())
        ev, state = str(p.get("event") or ""), str(p.get("payment_state") or "")
        payer = _payer(p)
        if payer.get("last_name"):
            name = (str(payer.get("first_name") or "").strip(), str(payer.get("last_name") or "").strip())
        acc = p.get("access") if isinstance(p.get("access"), dict) else {}
        plan = (p.get("pricing_plan") or {}).get("name", "") if isinstance(p.get("pricing_plan"), dict) else ""
        if plan:
            o["plan"] = plan
        if p.get("payment_method"):
            o["method"].add(str(p["payment_method"]))
        try:
            amount = float(p.get("amount") or 0)
        except (TypeError, ValueError):
            amount = 0.0

        # v5: Abo laeuft wieder. Jedes spaetere Event derselben Bestellung mit dem Status
        # 'active_subscription' hebt die Kuendigung auf (im Zweifel fuer den Kunden).
        if o["canceled_at"] and state == "active_subscription" and ev != "order.subscription.canceled":
            o["resumed_at"], o["canceled_prev"] = t, o["canceled_at"]
            o["canceled_at"], o["cancel_end"], o["pay_after_cancel"] = None, None, None

        if ev == "payment.successful":
            o["pays"].append(t)
            o["first_err"] = None
            o["pending_at"] = None
            if "einmalzahlung" in plan.lower() or amount >= 500:
                o["yearly"] = True
            nr = ts(p.get("payments_schedule_next_rate_date"))
            if nr and (o["next_rate"] is None or nr > o["next_rate"]):
                o["next_rate"] = nr
            if o["revoke_at"] and t > o["revoke_at"]:
                o["revoke_at"] = None                         # spaetere Zahlung hebt den REVOKE auf
            if o["pause_at"] and t > o["pause_at"]:
                o["pause_at"], o["pause_state"] = None, ""    # ... und die Pause
            if o["canceled_at"] and t > o["canceled_at"]:
                o["pay_after_cancel"] = t                     # Zahlung nach Kuendigung zaehlt
        elif ev == "payment.error":
            o["err"].append(t)
            if o["first_err"] is None:
                o["first_err"] = t                            # erster Fehler seit der letzten Zahlung
            o["pending_at"] = None
        elif ev == "payment.pending":
            if state in ("payment_pending", "active_subscription"):
                o["pending_at"] = t                           # SEPA-Lastschrift laeuft
        elif ev == "order.subscription.canceled":
            o["canceled_at"] = t
            o["resumed_at"] = None                            # erneut gekuendigt: diese Kuendigung gilt
        elif ev in ("order.subscription.paused", "order.subscription.not_completed", "chargeback.successful"):
            o["pending_at"] = None
        elif ev == "payer.access.changed":
            if acc.get("access_type") == "REVOKE":
                o["revoke_at"] = t
                o["pending_at"] = None
                if state in ZAHLUNGS_REVOKE and o["pause_at"] is None:
                    o["pause_at"], o["pause_state"] = t, state
            elif acc.get("access_type") == "GRANT":
                end = ts(acc.get("access_valid_until"))
                o["revoke_at"] = None
                if state == "subscription_canceled":
                    o["cancel_end"] = end                     # hebt eine Zahlungspause NICHT auf
                else:
                    o["pause_at"], o["pause_state"] = None, ""
                    if end:
                        o["grant_end"] = max(o["grant_end"], end) if o["grant_end"] else end
        o["last_ev"] = (ev, state, t)

    best_end, best_oid, sepa = None, None, False
    for oid, o in orders.items():
        last_pay = max(o["pays"]) if o["pays"] else None
        if o["next_rate"]:
            paid_until = o["next_rate"]
        elif last_pay:
            paid_until = last_pay + timedelta(days=365 if o["yearly"] else 31)
        else:
            paid_until = None
        if o["pause_at"]:
            end = o["pause_at"]
        elif o["canceled_at"]:
            end = o["cancel_end"] or paid_until
            if o["pay_after_cancel"] and paid_until and (end is None or paid_until > end):
                end = paid_until
        elif o["revoke_at"]:
            end = o["revoke_at"]
        else:
            end = max([x for x in (paid_until, o["grant_end"]) if x], default=None)
        o["end"], o["paid_until"] = end, paid_until
        if end and (best_end is None or end > best_end):
            best_end, best_oid = end, oid
        if o["pending_at"] and now - o["pending_at"] <= timedelta(days=SEPA_TAGE):
            sepa = True
    return orders, best_end, best_oid, sepa, name


def laeuft_ungekuendigt(o, now, grenze):
    """Eine NICHT gekuendigte Bestellung, die den Zugang weiter traegt (bezahlt oder SEPA laeuft)."""
    if o["canceled_at"]:
        return False
    if o["pending_at"] and now - o["pending_at"] <= timedelta(days=SEPA_TAGE):
        return True
    return bool(not o["pause_at"] and not o["revoke_at"] and o["end"] and o["end"] >= grenze)


def kuendigung(orders, now, kulanz_tage=0):
    """v5: Gilt fuer das Konto eine Kuendigung bei Ablefy?

    -> (gilt, order_id, gekuendigt_am, ende, hinweis). gilt ist nur wahr, wenn die gekuendigte
    Bestellung keine Zahlungspause hat (dann laeuft die Zahlungsausfall-Regel) und keine zweite,
    nicht gekuendigte Bestellung den Zugang weiter traegt (z. B. Wechsel aufs Jahresabo).
    Ohne gueltige Kuendigung: (False, None, None, None, "").
    """
    gek = [(oid, o) for oid, o in orders.items() if o["canceled_at"]]
    if not gek:
        return False, None, None, None, ""
    oid, o = max(gek, key=lambda x: x[1]["end"] or x[1]["canceled_at"])
    grenze = now - timedelta(days=kulanz_tage)
    for oid2, o2 in orders.items():
        if laeuft_ungekuendigt(o2, now, grenze):
            return False, oid, o["canceled_at"], o["end"], f"zweite Bestellung {oid2} laeuft weiter"
    if o["pause_at"]:
        return False, oid, o["canceled_at"], o["end"], "Zahlungspause, es gilt die Zahlungsausfall-Regel"
    return True, oid, o["canceled_at"], o["end"], ""


# --------------------------------------------------------------------------- Konten

_KONTO_SQL = """
    SELECT d.id, d.customer_id, COALESCE(d.email,''), COALESCE(d.ablefy_order_id,''),
           COALESCE(d.telegram_chat_id,''), COALESCE(d.telegram_username,''), COALESCE(d.telegram_invite_link,''),
           COALESCE(d.payment_status,''), COALESCE(d.product_tier,''), COALESCE(d.access_valid_until,''),
           c.is_active, COALESCE(c.deactivated_at,''), COALESCE(c.first_name,''), COALESCE(c.last_name,''),
           COALESCE(c.name,'')
    FROM dashboard_users d JOIN customers c ON c.id = d.customer_id
    WHERE COALESCE(d.ablefy_order_id,'') <> 'LIFETIME-FREE' {extra}
    ORDER BY d.id"""
_KONTO_FELDER = ("id", "customer_id", "email", "order", "tg", "tgu", "link", "pstat", "tier", "avu",
                 "active", "deact", "vorname", "nachname", "cname")


def lade_konten(con, konto_id=None):
    """Alle Konten ausser Lifetime (oder genau eines)."""
    if konto_id is None:
        cur = con.execute(_KONTO_SQL.format(extra=""))
    else:
        cur = con.execute(_KONTO_SQL.format(extra="AND d.id = ?"), (konto_id,))
    return [dict(zip(_KONTO_FELDER, tuple(r))) for r in cur.fetchall()]


def _mail_index(con):
    idx = {}
    for kid, mail in con.execute("SELECT id, COALESCE(email,'') FROM dashboard_users ORDER BY id"):
        for m in aliases(mail):
            if m:
                idx.setdefault(m, kid)
    return idx


def bewerte(konto, ereignisse, now, kulanz_tage=KULANZ_TAGE, konten_nach_mail=None):
    """Ein Konto bewerten -> dict (Zeitangaben als datetime, fuer JSON siehe als_json)."""
    zeilen = ereignisse.fuer_konto(konto["email"], konto["order"])
    orders, best_end, best_oid, sepa, name = analyse(zeilen, now)
    zahlungen = sorted(t for o in orders.values() for t in o["pays"])
    o = orders.get(best_oid) if best_oid is not None else None
    if o is None and orders:
        o = list(orders.values())[-1]
    grenze = now - timedelta(days=kulanz_tage)
    gedeckt = bool(sepa or (best_end and best_end >= grenze))
    le = o["last_ev"] if o else None

    ausfall = None
    if gedeckt:
        cat = "OK"
        warum = f"bezahlt bis {fmt(best_end)}" if (best_end and best_end >= grenze) else "SEPA-Lastschrift laeuft"
    elif o and o["pause_at"]:
        cat, ausfall = "A", o["pause_at"]
        warum = f"Ablefy pausiert seit {fmt(o['pause_at'])} ({o['pause_state']})"
        if o["canceled_at"] and o["canceled_at"] > o["pause_at"]:
            warum += f", danach gekuendigt am {fmt(o['canceled_at'])}"
    elif o and (o["canceled_at"] or o["revoke_at"]):
        cat = "B"
        warum = f"gekuendigt am {fmt(o['canceled_at'] or o['revoke_at'])}, Zugang laut Ablefy bis {fmt(o['end'])}"
    elif not zahlungen:
        cat, warum = "E", "nie erfolgreich bezahlt"
    elif le and (le[0] in ("payment.error", "order.subscription.paused")
                 or le[1] in ("payment_paused", "payment_not_completed")):
        cat, ausfall = "C", (o["first_err"] or le[2])
        warum = (f"Zahlung fehlgeschlagen am {fmt(ausfall)}, kein Entzug durch Ablefy "
                 f"(letztes Event {le[0]} / {le[1]} am {fmt(le[2])})")
    else:
        cat = "F"
        warum = (f"bezahlter Zeitraum abgelaufen am {fmt(best_end)}, kein Event danach"
                 + (f" (letztes: {le[0]} / {le[1]} am {fmt(le[2])})" if le else ""))

    # v5: Kuendigung auf Konto-Ebene, dazu die letzte Wiederaufnahme und das spaeteste bekannte Zugangsende
    kuend, kuend_oid, kuend_am, kuend_ende, kuend_hinweis = kuendigung(orders, now, kulanz_tage)
    resumed = max((x["resumed_at"] for x in orders.values() if x["resumed_at"]), default=None)
    grant_max = max((e for x in orders.values() for e in (x["grant_end"], x["cancel_end"]) if e), default=None)

    # Zahlt dieselbe Person unter einer anderen E-Mail? Im Zweifel fuer den Kunden: mind. 3 Tage Kulanz.
    alt, alt_mail, alt_konto = "", "", None
    if (cat != "OK" or kuend) and name[1]:
        alt_zeilen = ereignisse.unter_anderer_mail(name[0], name[1], konto["email"])
        if alt_zeilen:
            _, a_end, _, a_sepa, _ = analyse(alt_zeilen, now)
            if a_sepa or (a_end and a_end >= now - timedelta(days=max(kulanz_tage, KULANZ_TAGE))):
                alt_mail = str(_payer(alt_zeilen[-1][1]).get("email") or "?").lower().strip()
                alt = f"zahlt evtl. unter {alt_mail} (bezahlt bis {fmt(a_end)})"
                if konten_nach_mail:
                    alt_konto = next((konten_nach_mail[m] for m in aliases(alt_mail) if m in konten_nach_mail), None)
                    if alt_konto is not None:
                        alt += f", eigenes Konto id {alt_konto}"

    schutz = NOTES.get(konto["email"].lower().strip(), "")
    if not schutz and konto["id"] in INTERN_IDS:
        schutz = "INTERN: Team-Konto"

    anzeige = f"{konto['vorname']} {konto['nachname']}".strip() or " ".join(name).strip() or konto["cname"] or "-"
    return {
        "id": konto["id"], "customer_id": konto["customer_id"], "email": konto["email"], "name": anzeige,
        "active": konto["active"], "pstat": konto["pstat"], "tier": konto["tier"], "deact": konto["deact"][:16],
        "tg": konto["tg"], "tgu": konto["tgu"], "link": konto["link"],
        "cat": cat, "warum": warum, "schutz": schutz, "alt": alt, "alt_mail": alt_mail, "alt_konto": alt_konto,
        "sepa": sepa, "end": best_end, "overdue": (now - best_end).days if best_end else None,
        "paid_until": o["paid_until"] if o else None,
        "n_orders": len(orders), "n_pay": len(zahlungen), "last_pay": zahlungen[-1] if zahlungen else None,
        "plan": (o["plan"] if o else ""), "method": ",".join(sorted(o["method"])) if o else "",
        "oid": best_oid if best_oid is not None else konto["order"],
        "ausfall": ausfall,
        "pause": o["pause_at"] if o else None, "pause_state": o["pause_state"] if o else "",
        "pause_days": (now - o["pause_at"]).days if o and o["pause_at"] else None,
        "first_err": o["first_err"] if o else None,
        "canceled": o["canceled_at"] if o else None, "cancel_end": o["cancel_end"] if o else None,
        "pay_after_cancel": o["pay_after_cancel"] if o else None,
        "kuend": kuend, "kuend_oid": kuend_oid, "kuend_am": kuend_am, "kuend_ende": kuend_ende,
        "kuend_hinweis": kuend_hinweis, "resumed": resumed, "grant_max": grant_max,
        "last_ev": f"{le[0]}/{le[1]}@{fmt(le[2])}" if le else "-",
    }


def pruefe_alle(con, now=None, kulanz_tage=KULANZ_TAGE, nur_aktive=True, ereignisse=None):
    """Alle Konten (ausser Lifetime) bewerten. Standard: nur aktive."""
    now = now or datetime.now(timezone.utc)
    ereignisse = ereignisse or Ereignisse(con)
    nach_mail = _mail_index(con)
    return [bewerte(k, ereignisse, now, kulanz_tage, nach_mail)
            for k in lade_konten(con) if k["active"] == 1 or not nur_aktive]


def pruefe_konto(con, konto_id, now=None, kulanz_tage=KULANZ_TAGE, ereignisse=None):
    """Ein Konto bewerten. None, wenn es das Konto nicht gibt oder es ein Lifetime-Konto ist."""
    now = now or datetime.now(timezone.utc)
    konten = lade_konten(con, konto_id)
    if not konten:
        return None
    return bewerte(konten[0], ereignisse or Ereignisse(con), now, kulanz_tage, _mail_index(con))


def als_json(rec):
    return {k: (fmt(v) if isinstance(v, datetime) else v) for k, v in rec.items()}


# --------------------------------------------------------------------------- Aufruf

def standard_botdir():
    hier = os.path.dirname(os.path.abspath(__file__))
    for k in (os.environ.get("CT_BOTDIR"), ".", os.path.join(hier, "..", "copy-trading-bot"),
              "/home/botuser/copy-trading-bot"):
        if k and os.path.exists(os.path.join(k, "copy_trading.db")):
            return k
    return "/home/botuser/copy-trading-bot"


def oeffne_nur_lesen(db_pfad):
    return sqlite3.connect("file:" + urllib.parse.quote(os.path.abspath(db_pfad)) + "?mode=ro", uri=True, timeout=15)


def load_env(botdir):
    env = {}
    with open(os.path.join(botdir, ".env"), encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def tg_status(token, chat, uid):
    """Nur getChatMember. Gibt den Status zurueck, nie den Token."""
    if not (token and chat and uid):
        return "?"
    data = urllib.parse.urlencode({"chat_id": chat, "user_id": uid}).encode()
    try:
        with urllib.request.urlopen("https://api.telegram.org/bot" + token + "/getChatMember", data=data, timeout=15) as r:
            d = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode())
        except Exception:
            d = {"ok": False}
    except Exception:
        d = {"ok": False}
    time.sleep(0.06)
    return d["result"]["status"] if d.get("ok") else "FEHLER"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Nichtzahler-Check (nur lesen)")
    ap.add_argument("--db")
    ap.add_argument("--now")
    ap.add_argument("--kulanz", type=int, default=KULANZ_TAGE)
    ap.add_argument("--tg", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    botdir = standard_botdir()
    db = a.db or os.path.join(botdir, "copy_trading.db")
    now = ts(a.now) if a.now else datetime.now(timezone.utc)
    if now is None:
        print("ABBRUCH: --now nicht lesbar (Form 2026-12-02T13:27:00)")
        return 2
    con = oeffne_nur_lesen(db)
    recs = pruefe_alle(con, now, a.kulanz)
    offen = [r for r in recs if r["cat"] != "OK"]

    if a.tg:
        env = load_env(botdir)
        token, main_id, scalp_id = (env.get("TELEGRAM_BOT_TOKEN", ""), env.get("SIGNAL_PAID_GROUP_ID", ""),
                                    env.get("SIGNAL_SCALP_GROUP_ID", ""))
        del env
        for r in offen:
            r["tg_main"] = tg_status(token, main_id, r["tg"]) if r["tg"] else "keine ID"
            r["tg_scalp"] = tg_status(token, scalp_id, r["tg"]) if r["tg"] else "keine ID"
        del token

    stand = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.json:
        print(json.dumps({"now": stand, "kulanz": a.kulanz, "rows": [als_json(r) for r in recs]}, ensure_ascii=False))
        return 0

    print(f"Stand {stand} | DB {db} | aktive Konten ohne Lifetime: {len(recs)} | gedeckt: {len(recs) - len(offen)} "
          f"| OFFEN: {len(offen)} | Kulanz {a.kulanz} T\n")
    for cat in "NABCEF":
        grp = [r for r in offen if (bool(r["alt"]) if cat == "N" else (r["cat"] == cat and not r["alt"]))]
        if not grp:
            continue
        print(f"=== {cat} {LABEL[cat]} ({len(grp)}) ===")
        for r in sorted(grp, key=lambda x: -(x["overdue"] or 0)):
            teile = [f"id {r['id']:>3}", f"{r['email']:<34}", f"{r['name'][:24]:<24}", f"{(r['plan'] or '-')[:28]:<28}",
                     f"{(r['method'] or '-'):<9}",
                     f"{r['n_pay']} Zahl. auf {r['n_orders']} Order(s), letzte {fmt(r['last_pay'])}",
                     f"bezahlt bis {fmt(r['end'])} (+{r['overdue']} T)"]
            if r["pause"]:
                teile.append(f"pausiert seit {fmt(r['pause'])} ({r['pause_days']} T)")
            if a.tg:
                teile.append(f"TG {r['tg_main']}/{r['tg_scalp']}")
            teile.append((r["alt"] + " | " if cat == "N" else "") + r["warum"])
            print("  " + " | ".join(teile) + (f"  <<< NICHT ANFASSEN: {r['schutz']}" if r["schutz"] else ""))
        print()
    laufende = sorted((r for r in recs if r["cat"] == "OK" and r["kuend"]), key=lambda x: x["kuend_ende"] or now)
    if laufende:
        print(f"=== K GEKUENDIGT BEI ABLEFY, ZUGANG LAEUFT NOCH ({len(laufende)}) ===")
        for r in laufende:
            print("  " + " | ".join([f"id {r['id']:>3}", f"{r['email']:<34}", f"{r['name'][:24]:<24}",
                                     f"gekuendigt am {fmt(r['kuend_am'])}", f"Laufzeitende {fmt(r['kuend_ende'])}",
                                     f"Telegram-ID {'ja' if r['tg'] else 'nein'}"])
                  + (f" | {r['alt']}" if r["alt"] else "")
                  + (f"  <<< NICHT ANFASSEN: {r['schutz']}" if r["schutz"] else ""))
        print()
    print("ZUSAMMENFASSUNG OFFEN: " + " | ".join(
        f"{c}={sum(1 for r in offen if (bool(r['alt']) if c == 'N' else (r['cat'] == c and not r['alt'])))}"
        for c in "NABCEF") + f" | davon Schutzkonten: {sum(1 for r in offen if r['schutz'])}")
    if a.tg:
        drin = [r for r in offen if {"member", "administrator", "creator", "restricted"} & {r["tg_main"], r["tg_scalp"]}]
        print(f"Nachweislich noch in Main/Scalp: {len(drin)} ({', '.join(str(r['id']) for r in drin) or '-'}) | "
              f"ohne Telegram-ID: {sum(1 for r in offen if not r['tg'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
