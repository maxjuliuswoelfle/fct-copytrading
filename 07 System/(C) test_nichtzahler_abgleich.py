#!/usr/bin/env python3
"""(C) test_nichtzahler_abgleich.py — Trockentest der Nichtzahler-Automatik (2026-12-04).

Prueft check_nichtzahler.py (v4), nichtzahler_abgleich.py und den geaenderten revoke_access_daily.py
im Zusammenspiel. Fasst nichts Echtes an:
  - eigener temporaerer Ordner (wird am Ende entfernt), darin eine LEERE Datenbank mit der Struktur
    der echten. Die Struktur wird aus einer DB-Kopie/Sicherung gelesen (nur lesend) oder aus schema.sql.
  - nur erfundene Testkonten (…@test.invalid), erfundene .env mit Test-Token
  - Telegram ist ein Nachbau im Speicher. Jeder Aufruf mit einem anderen Token oder an eine andere
    Adresse bricht den Test ab, jeder echte Verbindungsaufbau ebenfalls.

Aufruf:  python3 test_nichtzahler_abgleich.py <DB-Kopie oder schema.sql> [-v]
"""
import contextlib
import io
import json
import os
import shutil
import socket
import sqlite3
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
VERBOSE = "-v" in sys.argv
TEST_TOKEN = "0000000000:TEST-KEIN-ECHTER-TOKEN"
MAIN, SCALP, ADMIN = "-1001111111111", "-1002222222222", "999000111"
N = datetime.now(timezone.utc)
HEUTE = N.date()
STICHTAG = HEUTE - timedelta(days=10)
ERGEBNISSE = []


def check(ok, text, detail=""):
    ERGEBNISSE.append((bool(ok), text))
    print(f"  {'PASS' if ok else 'FAIL'}  {text}" + (f"   [{detail}]" if (detail and not ok) else ""))


# --------------------------------------------------------------------------- Telegram-Nachbau

class Antwort:
    def __init__(self, daten):
        self._d = daten

    def read(self):
        return self._d

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeTelegram:
    def __init__(self):
        self.status, self.calls, self.links, self.dms = {}, [], [], []

    def __call__(self, url, data=None, timeout=None):
        url = getattr(url, "full_url", url)
        prefix = "https://api.telegram.org/bot" + TEST_TOKEN + "/"
        if not str(url).startswith(prefix):
            raise AssertionError("ECHTER NETZAUFRUF VERSUCHT (falsche Adresse oder falscher Token)")
        method = str(url)[len(prefix):].split("?")[0]
        p = dict(urllib.parse.parse_qsl((data or b"").decode()))
        self.calls.append((method, p))
        key, res = (p.get("chat_id"), p.get("user_id")), True
        if method == "getChatMember":
            res = {"status": self.status.get(key, "left")}
        elif method == "banChatMember":
            self.status[key] = "kicked"
        elif method == "unbanChatMember":
            if self.status.get(key) == "kicked":
                self.status[key] = "left"
        elif method == "revokeChatInviteLink":
            self.links.append(p.get("invite_link"))
            res = {"is_revoked": True}
        elif method == "sendMessage":
            self.dms.append(p.get("text", ""))
        return Antwort(json.dumps({"ok": True, "result": res}).encode())

    def methoden(self, ab=0):
        return [m for m, _ in self.calls[ab:]]

    def rein(self, uid, main=True, scalp=True):
        self.status[(MAIN, str(uid))] = "member" if main else "left"
        self.status[(SCALP, str(uid))] = "member" if scalp else "left"

    def st(self, uid):
        return self.status.get((MAIN, str(uid)), "left"), self.status.get((SCALP, str(uid)), "left")


def kein_netz(*a, **k):
    raise AssertionError("ECHTER VERBINDUNGSAUFBAU VERSUCHT")


# --------------------------------------------------------------------------- Testwelt

def baue_db(quelle, ziel):
    if quelle.endswith(".sql"):
        with open(quelle, encoding="utf-8") as f:
            schema = f.read()
    else:
        src = sqlite3.connect("file:" + urllib.parse.quote(os.path.abspath(quelle)) + "?mode=ro", uri=True)
        schema = ";\n".join(r[0] for r in src.execute(
            "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' "
            "ORDER BY CASE type WHEN 'table' THEN 0 ELSE 1 END, name")) + ";"
        src.close()
    con = sqlite3.connect(ziel, isolation_level=None)
    con.executescript(schema)
    return con


def iso(tage_her, nur_tag=False):
    t = N - timedelta(days=tage_her)
    return t.strftime("%Y-%m-%dT00:00:00Z") if nur_tag else t.replace(tzinfo=None).isoformat()


class Welt:
    def __init__(self, con):
        self.con, self.n = con, 1000

    def konto(self, kurz, vor="Test", nach=None, tg=None, link=None, pstat="paid", aktiv=1, order=None, kid=None,
              email=None):
        self.n += 1
        kid = kid or self.n
        nach = nach or f"Fall{kurz.title().replace('_', '')}"
        email = email or f"{kurz}@test.invalid"
        order = order if order is not None else str(90000000 + self.n)
        cust = f"cust-{kurz}"
        self.con.execute("INSERT INTO customers (id, name, uid, api_key, api_secret, is_active, first_name, last_name) "
                         "VALUES (?,?,?,?,?,?,?,?)", (cust, f"{vor} {nach}", f"uid-{kurz}", "-", "-", aktiv, vor, nach))
        self.con.execute("INSERT INTO dashboard_users (id, customer_id, invite_token, email, payment_status, "
                         "ablefy_order_id, telegram_chat_id, telegram_invite_link, product_tier) VALUES (?,?,?,?,?,?,?,?,?)",
                         (kid, cust, f"tok-{kurz}", email, pstat, order, str(tg) if tg else None, link, "paid_signals"))
        return {"id": kid, "cust": cust, "email": email, "order": order, "vor": vor, "nach": nach, "tg": tg, "link": link}

    def ev(self, k, tage_her, event, state, order=None, email=None, **extra):
        p = {"event": event, "payment_state": state, "order_id": int(order or k["order"]), "product": {"id": 517561},
             "payer": {"email": email or k["email"], "first_name": k["vor"], "last_name": k["nach"]},
             "payment_method": "card", "pricing_plan": {"id": "610907", "name": "Monatsabo"}}
        p.update(extra)
        self.con.execute("INSERT INTO webhook_logs (source, payload, created_at) VALUES ('ablefy', ?, ?)",
                         (json.dumps(p), iso(tage_her)))

    def zahlung(self, k, tage_her, naechste_in=None, **kw):
        """Zahlung vor <tage_her> Tagen, naechste Rate 30 Tage spaeter (oder in <naechste_in> Tagen ab jetzt)."""
        bis = iso(-(naechste_in) if naechste_in is not None else tage_her - 30, nur_tag=True)
        self.ev(k, tage_her, "payment.successful", "active_subscription", amount=79.95,
                payments_schedule_next_rate_date=bis, **kw)
        self.zugang(k, tage_her - 0.0001, "GRANT", "active_subscription", bis, **kw)

    def zugang(self, k, tage_her, art, state, bis=None, **kw):
        p = {"event": "payer.access.changed", "payment_state": state, "order_id": int(kw.get("order") or k["order"]),
             "product": {"product_id": 517561}, "payer": {"email": kw.get("email") or k["email"]},
             "access": {"access_type": art, "access_valid_until": bis}}
        self.con.execute("INSERT INTO webhook_logs (source, payload, created_at) VALUES ('ablefy', ?, ?)",
                         (json.dumps(p), iso(tage_her)))

    def pause(self, k, tage_her, state="payment_paused", **kw):
        self.zugang(k, tage_her, "REVOKE", state, **kw)
        self.ev(k, tage_her - 0.0001, "payment.error", state, **kw)
        self.ev(k, tage_her - 0.0002, "order.subscription.paused", state, **kw)

    def kuendigung(self, k, tage_her, ende_in=None, mit_grant=True, **kw):
        self.ev(k, tage_her, "order.subscription.canceled", "subscription_canceled", **kw)
        if mit_grant:
            self.zugang(k, tage_her - 0.0001, "GRANT", "subscription_canceled", iso(-ende_in, nur_tag=True), **kw)
        else:
            self.zugang(k, tage_her - 0.0001, "REVOKE", "subscription_canceled", **kw)

    def zeile(self, k, revoke_at, mode="kulanz", source="zahlungsausfall", status="pending", valid_until=None,
              result=None):
        cur = self.con.execute(
            "INSERT INTO scheduled_access_revocations (dashboard_user_id, customer_id, email, name, revoke_at, "
            "valid_until, invite_link, telegram_user_id, mode, source, reason, status, created_at, result) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (k["id"], k["cust"], k["email"], f"{k['vor']} {k['nach']}", str(revoke_at), valid_until or iso(5, True),
             k["link"], k["tg"], mode, source, "Testzeile", status, iso(0), result))
        return cur.lastrowid

    def zeilen(self, k, source=None):
        q = "SELECT id, status, revoke_at, mode, source, COALESCE(result,''), telegram_user_id, invite_link, valid_until " \
            "FROM scheduled_access_revocations WHERE dashboard_user_id=?"
        rows = self.con.execute(q + (" AND source=?" if source else "") + " ORDER BY id",
                                (k["id"], source) if source else (k["id"],)).fetchall()
        return rows

    def erste(self, k, source="zahlungsausfall"):
        z = self.zeilen(k, source)
        return z[0] if z else (None,) * 9

    def stand(self, k):
        return self.con.execute("SELECT d.payment_status, c.is_active FROM dashboard_users d JOIN customers c "
                                "ON c.id=d.customer_id WHERE d.id=?", (k["id"],)).fetchone()

    def abbild(self):
        return (self.con.execute("SELECT id, status, revoke_at, COALESCE(result,'') FROM scheduled_access_revocations "
                                 "ORDER BY id").fetchall(),
                self.con.execute("SELECT id, payment_status FROM dashboard_users ORDER BY id").fetchall(),
                self.con.execute("SELECT id, is_active FROM customers ORDER BY id").fetchall())


def still(fn, *a, **k):
    """Aufruf mit geschlucker Ausgabe (mit -v sichtbar)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    if VERBOSE:
        print("\n".join("      | " + z for z in buf.getvalue().splitlines()))
    return r, buf.getvalue()


# --------------------------------------------------------------------------- Ablauf

def main():
    quelle = next((a for a in sys.argv[1:] if not a.startswith("-")), None)
    if not quelle or not os.path.exists(quelle):
        print("Aufruf: python3 test_nichtzahler_abgleich.py <DB-Kopie oder schema.sql> [-v]")
        return 2
    tmp = tempfile.mkdtemp(prefix="nz-trockentest-")
    os.chmod(tmp, 0o700)
    try:
        return lauf(quelle, tmp)
    finally:
        os.chdir(HIER)
        shutil.rmtree(tmp, ignore_errors=True)


def lauf(quelle, tmp):
    botdir, scripts = os.path.join(tmp, "copy-trading-bot"), os.path.join(tmp, "scripts")
    os.makedirs(botdir)
    os.makedirs(scripts)
    for name in ("check_nichtzahler.py", "nichtzahler_abgleich.py", "revoke_access_daily.py"):
        src = next(p for p in (os.path.join(HIER, name), os.path.join(HIER, "(C) " + name)) if os.path.exists(p))
        shutil.copy(src, os.path.join(scripts, name))
    with open(os.path.join(botdir, ".env"), "w", encoding="utf-8") as f:
        f.write(f"TELEGRAM_BOT_TOKEN={TEST_TOKEN}\nSIGNAL_PAID_GROUP_ID={MAIN}\nSIGNAL_SCALP_GROUP_ID={SCALP}\n"
                f"TELEGRAM_CHAT_ID={ADMIN}\n")
    db = os.path.join(botdir, "copy_trading.db")
    con = baue_db(quelle, db)
    w = Welt(con)

    os.environ.update(CT_BOTDIR=botdir, CT_REVOKE_LOG=os.path.join(tmp, "job.log"),
                      CT_ABGLEICH_LOG=os.path.join(tmp, "abgleich.log"))
    os.chdir(scripts)
    sys.path.insert(0, scripts)
    tgm = FakeTelegram()
    urllib.request.urlopen = tgm
    socket.socket.connect = kein_netz
    socket.create_connection = kein_netz
    time.sleep = lambda s: None
    sys.argv = ["test"]
    import check_nichtzahler as chk
    import nichtzahler_abgleich as abg
    import revoke_access_daily as job
    check(job.TOKEN == TEST_TOKEN and job.DB == db, "Job arbeitet im Testordner mit dem Test-Token")
    S = STICHTAG.isoformat()

    # ---------------- Konten fuer Check + Abgleich
    k = {}
    k["pause_neu"] = w.konto("pause_neu", tg=7001, link="https://t.me/+linkPauseNeu")
    w.zahlung(k["pause_neu"], 33); w.pause(k["pause_neu"], 3)
    k["pause_alt"] = w.konto("pause_alt", tg=7002)
    w.zahlung(k["pause_alt"], 50); w.pause(k["pause_alt"], 20)
    k["sepa_offen"] = w.konto("sepa_offen")
    w.zahlung(k["sepa_offen"], 32); w.ev(k["sepa_offen"], 2, "payment.pending", "active_subscription", payment_method="sepa")
    k["sepa_geplatzt"] = w.konto("sepa_geplatzt", link="https://t.me/+linkSepa")
    w.zahlung(k["sepa_geplatzt"], 35); w.ev(k["sepa_geplatzt"], 5, "payment.pending", "active_subscription", payment_method="sepa")
    w.pause(k["sepa_geplatzt"], 3)
    k["kuend_zahlt"] = w.konto("kuend_zahlt")
    w.zahlung(k["kuend_zahlt"], 70); w.kuendigung(k["kuend_zahlt"], 45, ende_in=-40); w.zahlung(k["kuend_zahlt"], 10, naechste_in=20)
    k["doppel"] = w.konto("doppel")
    w.zahlung(k["doppel"], 33); w.pause(k["doppel"], 3)
    w.zahlung(k["doppel"], 2, naechste_in=28, order="90009999")
    k["intern"] = w.konto("intern", kid=10)
    w.zahlung(k["intern"], 33); w.pause(k["intern"], 3)
    k["lifetime"] = w.konto("lifetime", order="LIFETIME-FREE")
    w.zahlung(k["lifetime"], 33, order="90008888"); w.pause(k["lifetime"], 3, order="90008888")
    k["notes"] = w.konto("notes", email=next(iter(chk.NOTES)))
    w.zahlung(k["notes"], 33); w.pause(k["notes"], 3)
    k["namens"] = w.konto("namens", vor="Erika", nach="Namensgleich")
    w.zahlung(k["namens"], 33); w.pause(k["namens"], 3)
    w.zahlung(k["namens"], 1, naechste_in=29, order="90007777", email="erika.zweitmail@test.invalid")
    k["fehler_c"] = w.konto("fehler_c", tg=7011)
    w.zahlung(k["fehler_c"], 32); w.ev(k["fehler_c"], 2, "payment.error", "active_subscription")
    k["kuend_nach_pause"] = w.konto("kuend_nach_pause", tg=7012)
    w.zahlung(k["kuend_nach_pause"], 34); w.pause(k["kuend_nach_pause"], 4); w.kuendigung(k["kuend_nach_pause"], 2, ende_in=26)
    k["inaktiv"] = w.konto("inaktiv", pstat="cancelled", aktiv=0)
    w.zahlung(k["inaktiv"], 33); w.pause(k["inaktiv"], 3)
    k["nie_bezahlt"] = w.konto("nie_bezahlt")
    w.ev(k["nie_bezahlt"], 6, "payment.pending", "payment_pending", payment_method="sepa")
    w.pause(k["nie_bezahlt"], 4, state="payment_not_completed")
    k["frist_um"] = w.konto("frist_um", tg=7015)
    w.zahlung(k["frist_um"], 39); w.pause(k["frist_um"], 9)
    k["andere_frueher"] = w.konto("andere_frueher", tg=7016)
    w.zahlung(k["andere_frueher"], 33); w.pause(k["andere_frueher"], 3)
    z_frueher = w.zeile(k["andere_frueher"], HEUTE + timedelta(days=2), mode="permanent", source="support")
    k["andere_spaeter"] = w.konto("andere_spaeter", tg=7017)
    w.zahlung(k["andere_spaeter"], 33); w.pause(k["andere_spaeter"], 3)
    z_spaeter = w.zeile(k["andere_spaeter"], HEUTE + timedelta(days=200), mode="permanent", source="support")
    k["rueckzug"] = w.konto("rueckzug", tg=7018)
    w.zahlung(k["rueckzug"], 35); w.pause(k["rueckzug"], 5)
    k["rueckzug_namen"] = w.konto("rueckzug_namen", vor="Otto", nach="Zweitkauf")
    w.zahlung(k["rueckzug_namen"], 35); w.pause(k["rueckzug_namen"], 5)
    k["status_pending"] = w.konto("status_pending", pstat="pending")
    w.zahlung(k["status_pending"], 33); w.pause(k["status_pending"], 3)
    k["kuend_normal"] = w.konto("kuend_normal")
    w.zahlung(k["kuend_normal"], 60); w.kuendigung(k["kuend_normal"], 40, ende_in=-30)
    k["zahlt"] = w.konto("zahlt", tg=7022)
    w.zahlung(k["zahlt"], 5)
    k["pause_kuend_revoke"] = w.konto("pause_kuend_revoke")
    w.zahlung(k["pause_kuend_revoke"], 35); w.pause(k["pause_kuend_revoke"], 5); w.kuendigung(k["pause_kuend_revoke"], 2, mit_grant=False)
    k["sepa_alt"] = w.konto("sepa_alt")
    w.zahlung(k["sepa_alt"], 44); w.ev(k["sepa_alt"], 14, "payment.pending", "active_subscription", payment_method="sepa")

    k["sepa_nur_revoke"] = w.konto("sepa_nur_revoke")          # Fehler-Event verloren, nur der REVOKE kam an
    w.zahlung(k["sepa_nur_revoke"], 35); w.ev(k["sepa_nur_revoke"], 5, "payment.pending", "active_subscription", payment_method="sepa")
    w.zugang(k["sepa_nur_revoke"], 3, "REVOKE", "payment_paused")
    k["sepa_nur_fehler"] = w.konto("sepa_nur_fehler")          # Lastschrift geplatzt, Ablefy hat nicht pausiert
    w.zahlung(k["sepa_nur_fehler"], 34); w.ev(k["sepa_nur_fehler"], 4, "payment.pending", "active_subscription", payment_method="sepa")
    w.ev(k["sepa_nur_fehler"], 3, "payment.error", "active_subscription", payment_method="sepa")

    print("\n1) Check v4: Einstufung je Konto (ohne Kulanztage)")
    recs = {r["id"]: r for r in chk.pruefe_alle(con, N, kulanz_tage=0, nur_aktive=False)}
    soll = {"pause_neu": "A", "pause_alt": "A", "sepa_offen": "OK", "sepa_geplatzt": "A", "kuend_zahlt": "OK",
            "doppel": "OK", "intern": "A", "notes": "A", "namens": "A", "fehler_c": "C", "kuend_nach_pause": "A",
            "inaktiv": "A", "nie_bezahlt": "A", "frist_um": "A", "andere_frueher": "A", "andere_spaeter": "A",
            "rueckzug": "A", "rueckzug_namen": "A", "status_pending": "A", "kuend_normal": "B", "zahlt": "OK",
            "pause_kuend_revoke": "A", "sepa_alt": "F", "sepa_nur_revoke": "A", "sepa_nur_fehler": "C"}
    for name, cat in soll.items():
        r = recs.get(k[name]["id"])
        check(r is not None and r["cat"] == cat, f"{name}: Gruppe {cat}", r and f"{r['cat']}: {r['warum']}")
    check(k["lifetime"]["id"] not in recs, "lifetime: wird gar nicht geprueft")
    check(chk.pruefe_konto(con, k["lifetime"]["id"]) is None, "lifetime: pruefe_konto liefert None (Job setzt dann aus)")
    r = recs[k["kuend_nach_pause"]["id"]]
    check(r["pause"] and r["pause"].date() == HEUTE - timedelta(days=4) and r["cancel_end"] and r["cancel_end"] > N,
          "Kuendigung nach Pause: Ablefys GRANT bis in die Zukunft hebt die Pause NICHT auf", r["warum"])
    r = recs[k["pause_kuend_revoke"]["id"]]
    check(r["pause"] and r["pause"].date() == HEUTE - timedelta(days=5),
          "Pause, dann Kuendigungs-REVOKE: Pausentag bleibt der erste Zahlungs-REVOKE", fmt_d(r["pause"]))
    check(recs[k["kuend_zahlt"]["id"]]["pay_after_cancel"] is not None, "Zahlung nach Kuendigung zaehlt")
    check(bool(recs[k["namens"]["id"]]["alt"]) and "erika.zweitmail" in recs[k["namens"]["id"]]["alt"],
          "Namens-Treffer unter anderer E-Mail erkannt")
    check(recs[k["sepa_offen"]["id"]]["sepa"] and not recs[k["sepa_geplatzt"]["id"]]["sepa"],
          "SEPA: laufende Lastschrift deckt, geplatzte nicht")
    check(recs[k["zahlt"]["id"]]["cat"] == "OK" and chk.pruefe_konto(con, k["zahlt"]["id"], N, 0)["cat"] == "OK",
          "pruefe_konto und pruefe_alle stimmen ueberein")
    (rc, out) = still(chk.main, ["--db", db, "--json"])
    check(rc == 0 and len(json.loads(out)["rows"]) == sum(1 for r in recs.values() if r["active"] == 1),
          "Aufruf --json liefert alle aktiven Konten")
    (rc, out) = still(chk.main, ["--db", db])
    check(rc == 0 and "pausiert seit" in out and "NICHT ANFASSEN" in out, "Aufruf als Liste laeuft, Spalte 'pausiert seit' da")

    print("\n2) Abgleich PROBE: schreibt nichts, ruft Telegram nicht")
    vorher, c0 = w.abbild(), len(tgm.calls)
    (rc, out) = still(abg.main, ["--stichtag", S])
    check(rc == 0 and w.abbild() == vorher and len(tgm.calls) == c0, "Probe: Tabelle unveraendert, kein Telegram-Aufruf")
    (rc, _) = still(abg.main, ["--stichtag", S, "--apply", "--now", "2026-12-07T08:45:00"])
    check(rc == 2 and w.abbild() == vorher, "--now zusammen mit --apply wird abgelehnt")

    print("\n3) Abgleich APPLY: neue Zeilen")
    (rc, out) = still(abg.main, ["--stichtag", S, "--apply"])
    neu_soll = {"pause_neu": 4, "sepa_geplatzt": 4, "fehler_c": 5, "kuend_nach_pause": 3, "nie_bezahlt": 3, "frist_um": 1,
                "andere_spaeter": 4, "rueckzug": 2, "rueckzug_namen": 2, "pause_kuend_revoke": 2,
                "sepa_nur_revoke": 4, "sepa_nur_fehler": 4}
    for name, plus in neu_soll.items():
        z = w.zeilen(k[name], "zahlungsausfall")
        ok = (len(z) == 1 and z[0][1] == "pending" and z[0][3] == "kulanz"
              and z[0][2] == (HEUTE + timedelta(days=plus)).isoformat())
        check(ok, f"{name}: eine Zeile kulanz/zahlungsausfall, Entzug heute + {plus} T", str(z))
    for name in ("pause_alt", "sepa_offen", "kuend_zahlt", "doppel", "intern", "lifetime", "notes", "namens", "inaktiv",
                 "andere_frueher", "status_pending", "kuend_normal", "zahlt", "sepa_alt"):
        check(not w.zeilen(k[name], "zahlungsausfall"), f"{name}: keine Zeile")
    z = w.erste(k["pause_neu"])
    check(z[6] == 7001 and z[7] == "https://t.me/+linkPauseNeu" and z[8] == iso(3, True),
          "Zeile traegt Telegram-ID, Einladungslink und 'bezahlt bis'", str(z))
    check(w.erste(k["kuend_nach_pause"])[8] == iso(4, True),
          "Kuendigung nach Pause: valid_until = bezahlt bis, nicht Ablefys Enddatum")
    check(len(tgm.dms) == 1 and all(k[n]["nach"] in tgm.dms[0] for n in neu_soll) and "FallPauseAlt" not in tgm.dms[0],
          "eine Sammel-DM an Max mit genau den neuen Faellen", str(len(tgm.dms)))
    check(all(t in out for t in ("ALTBESTAND (1)", "NAMENS-TREFFER (1)", "SCHUTZKONTEN (2)", "ANDERE ZEILE FRUEHER FAELLIG (1)",
                                 "AKTIV OHNE STATUS 'paid' (1)")),
          "Bericht nennt Altbestand, Namens-Treffer, Schutzkonten, fruehere Zeile, Status ohne 'paid'")
    check(set(tgm.methoden()) == {"sendMessage"}, "Abgleich ruft in Telegram nur sendMessage (DM an Max) auf")

    print("\n4) Abgleich zweimal: kein Duplikat, keine zweite DM")
    vorher = w.abbild()
    still(abg.main, ["--stichtag", S, "--apply"])
    check(w.abbild() == vorher and len(tgm.dms) == 1, "zweiter Lauf aendert nichts und schickt keine DM")

    print("\n5) Zahlung in der Frist: Zeile wird zurueckgezogen")
    w.zahlung(k["rueckzug"], 0.01, naechste_in=30)
    w.zahlung(k["rueckzug_namen"], 0.01, naechste_in=30, order="90006666", email="otto.neu@test.invalid")
    still(abg.main, ["--stichtag", S, "--apply"])
    z = w.zeilen(k["rueckzug"], "zahlungsausfall")
    check(len(z) == 1 and z[0][1] == "aborted_paid" and "bezahlt bis" in z[0][5], "gezahlt -> aborted_paid", str(z))
    z = w.zeilen(k["rueckzug_namen"], "zahlungsausfall")
    check(len(z) == 1 and z[0][1] == "aborted_namenstreffer" and "otto.neu" in z[0][5],
          "zahlt unter anderer Mail -> aborted_namenstreffer (angehalten, gemeldet)", str(z))
    check(len(tgm.dms) == 2 and "FallRueckzug" in tgm.dms[1] and "Zweitkauf" in tgm.dms[1], "DM nennt beide")
    still(abg.main, ["--stichtag", S, "--apply"])
    check(len(w.zeilen(k["rueckzug_namen"], "zahlungsausfall")) == 1 and len(tgm.dms) == 2,
          "Namens-Treffer bekommt keine neue Zeile, keine weitere DM")

    # ---------------- Konten fuer den Job
    def faellig(name):
        con.execute("UPDATE scheduled_access_revocations SET revoke_at=? WHERE dashboard_user_id=? AND source='zahlungsausfall' "
                    "AND status='pending'", (HEUTE.isoformat(), k[name]["id"]))

    for name in ("pause_neu", "sepa_geplatzt", "kuend_nach_pause", "nie_bezahlt"):
        faellig(name)
    tgm.rein(7001); tgm.rein(7012, scalp=False); tgm.rein(7011); tgm.rein(7015); tgm.rein(7017)
    k["job_gezahlt"] = w.konto("job_gezahlt", tg=7023)
    w.zahlung(k["job_gezahlt"], 38); w.pause(k["job_gezahlt"], 8); w.zahlung(k["job_gezahlt"], 0.04, naechste_in=30)
    z_gezahlt = w.zeile(k["job_gezahlt"], HEUTE); tgm.rein(7023)
    k["job_namen"] = w.konto("job_namen", vor="Hanna", nach="Doppelmail", tg=7024)
    w.zahlung(k["job_namen"], 38); w.pause(k["job_namen"], 8)
    w.zahlung(k["job_namen"], 0.04, naechste_in=30, order="90005555", email="hanna.neu@test.invalid")
    z_namen = w.zeile(k["job_namen"], HEUTE); tgm.rein(7024)
    k["support_id"] = w.konto("support_id", tg=7025, link="https://t.me/+linkSupport")
    w.zahlung(k["support_id"], 31); w.kuendigung(k["support_id"], 20, ende_in=-1)
    z_support = w.zeile(k["support_id"], HEUTE, mode="permanent", source="support", valid_until=iso(1, True)); tgm.rein(7025)
    k["support_regrant"] = w.konto("support_regrant", tg=7026)
    w.zahlung(k["support_regrant"], 31); w.kuendigung(k["support_regrant"], 20, ende_in=-1)
    w.zahlung(k["support_regrant"], 0.5, naechste_in=30)
    z_regrant = w.zeile(k["support_regrant"], HEUTE, mode="permanent", source="support", valid_until=iso(1, True)); tgm.rein(7026)
    k["support_ohne_id"] = w.konto("support_ohne_id", link="https://t.me/+linkOhneId")
    w.zahlung(k["support_ohne_id"], 31); w.kuendigung(k["support_ohne_id"], 20, ende_in=-1)
    z_ohne = w.zeile(k["support_ohne_id"], HEUTE, mode="permanent", source="support", valid_until=iso(1, True))
    k["kulanz_max"] = w.konto("kulanz_max", tg=7028)
    w.zahlung(k["kulanz_max"], 60); w.kuendigung(k["kulanz_max"], 40, ende_in=-30)
    z_max = w.zeile(k["kulanz_max"], HEUTE, mode="kulanz", source="max", valid_until=iso(30, True)); tgm.rein(7028)
    k["nm_zahlt"] = w.konto("nm_zahlt")
    w.zahlung(k["nm_zahlt"], 2)
    z_nm1 = w.zeile(k["nm_zahlt"], HEUTE - timedelta(days=9), source="max", status="needs_manual", result="Keine telegram_chat_id bekannt")
    k["nm_gesperrt"] = w.konto("nm_gesperrt", pstat="cancelled", aktiv=0)
    w.zahlung(k["nm_gesperrt"], 40); w.pause(k["nm_gesperrt"], 10)
    z_nm2 = w.zeile(k["nm_gesperrt"], HEUTE - timedelta(days=3), source="max", status="needs_manual", result="Keine telegram_chat_id bekannt")
    k["nm_unbezahlt"] = w.konto("nm_unbezahlt")
    w.zahlung(k["nm_unbezahlt"], 60); w.pause(k["nm_unbezahlt"], 30)
    z_nm3 = w.zeile(k["nm_unbezahlt"], HEUTE - timedelta(days=3), source="max", status="needs_manual", result="Keine telegram_chat_id bekannt")

    def zeile(rid):
        return con.execute("SELECT status, COALESCE(result,'') FROM scheduled_access_revocations WHERE id=?", (rid,)).fetchone()

    print("\n6) Job DRY-RUN: aendert nichts")
    vorher, c0, d0 = w.abbild(), len(tgm.calls), len(tgm.dms)
    job.APPLY = False
    (_, out) = still(job.main)
    check(w.abbild() == vorher and set(tgm.methoden(c0)) <= {"getChatMember"} and len(tgm.dms) == d0,
          "Dry-Run: Tabelle unveraendert, in Telegram nur getChatMember", str(set(tgm.methoden(c0))))
    check("ABBRUCH: bezahlt bis" in out and "needs_manual erledigt" in out and "[dry]" in out,
          "Dry-Run zeigt Abbruch wegen Zahlung und die Zeile, die er schliessen wuerde")

    print("\n7) Job APPLY")
    c0, d0 = len(tgm.calls), len(tgm.dms)
    job.APPLY = True
    (_, out) = still(job.main)
    z = w.erste(k["pause_neu"])
    check(z[1] == "done" and tgm.st(7001) == ("left", "left") and tuple(w.stand(k["pause_neu"])) == ("cancelled", 0)
          and "https://t.me/+linkPauseNeu" in tgm.links,
          "Zahlungsausfall mit Telegram-ID: aus Main + Scalp entfernt (left/left), DB gesperrt, Link widerrufen", str(z))
    z = w.erste(k["sepa_geplatzt"])
    check(z[1] == "needs_manual" and "DB gesperrt" in z[5] and "Einladungslink widerrufen" in z[5]
          and tuple(w.stand(k["sepa_geplatzt"])) == ("cancelled", 0) and "https://t.me/+linkSepa" in tgm.links,
          "ohne Telegram-ID: DB gesperrt + Link widerrufen, Zeile needs_manual", str(z))
    z = w.erste(k["nie_bezahlt"])
    check(z[1] == "needs_manual" and "Einladungslink" not in z[5] and tuple(w.stand(k["nie_bezahlt"])) == ("cancelled", 0),
          "ohne Telegram-ID und ohne Link: DB gesperrt, needs_manual", str(z))
    z = w.erste(k["kuend_nach_pause"])
    check(z[1] == "done" and tgm.st(7012) == ("left", "left") and tuple(w.stand(k["kuend_nach_pause"])) == ("cancelled", 0),
          "Kuendigungs-GRANT nach der Pause bricht den Entzug NICHT ab (kein aborted_regrant)", str(z))
    check(zeile(z_gezahlt)[0] == "aborted_paid" and tgm.st(7023) == ("member", "member")
          and tuple(w.stand(k["job_gezahlt"])) == ("paid", 1),
          "inzwischen gezahlt: aborted_paid, bleibt drin, DB unveraendert", str(zeile(z_gezahlt)))
    check(zeile(z_namen)[0] == "aborted_namenstreffer" and tgm.st(7024) == ("member", "member")
          and tuple(w.stand(k["job_namen"])) == ("paid", 1),
          "zahlt unter anderer Mail: angehalten (aborted_namenstreffer), bleibt drin", str(zeile(z_namen)))
    check(zeile(z_support)[0] == "done" and tgm.st(7025) == ("kicked", "kicked")
          and tuple(w.stand(k["support_id"])) == ("cancelled", 0),
          "Support-Kuendigung (permanent) laeuft wie bisher: kicked/kicked, DB gesperrt", str(zeile(z_support)))
    check(zeile(z_regrant)[0] == "aborted_regrant" and tgm.st(7026) == ("member", "member")
          and tuple(w.stand(k["support_regrant"])) == ("paid", 1),
          "Support-Kuendigung mit Neukauf: aborted_regrant wie bisher", str(zeile(z_regrant)))
    check(zeile(z_ohne)[0] == "needs_manual" and tuple(w.stand(k["support_ohne_id"])) == ("cancelled", 0)
          and "https://t.me/+linkOhneId" in tgm.links,
          "Support-Kuendigung ohne Telegram-ID: jetzt DB gesperrt + Link widerrufen", str(zeile(z_ohne)))
    check(zeile(z_max)[0] == "done" and tgm.st(7028) == ("left", "left"), "kulanz/max mit ID: left/left wie bisher")
    check(zeile(z_nm1)[0] == "aborted_regrant" and "zahlt wieder" in zeile(z_nm1)[1],
          "needs_manual + Kunde zahlt wieder und ist aktiv: Zeile geschlossen", str(zeile(z_nm1)))
    check(zeile(z_nm2)[0] == "needs_manual" and zeile(z_nm3)[0] == "needs_manual",
          "needs_manual bleibt offen, wenn das Konto gesperrt ist oder die Zahlung nicht belegt ist")
    for name in ("fehler_c", "frist_um", "andere_spaeter", "pause_kuend_revoke", "sepa_nur_revoke", "sepa_nur_fehler"):
        z = w.erste(k[name])
        check(z[1] == "pending" and tuple(w.stand(k[name])) == ("paid", 1), f"{name}: noch nicht faellig, unberuehrt")
    check(tgm.st(7011) == ("member", "member") and tgm.st(7015) == ("member", "member") and tgm.st(7022) == ("left", "left"),
          "niemand sonst wurde in Telegram angefasst")
    gebannt = {p.get("user_id") for m, p in tgm.calls[c0:] if m == "banChatMember"}
    check(gebannt == {"7001", "7012", "7025", "7028"}, "banChatMember nur fuer die vier faelligen Konten mit ID", str(gebannt))
    dms = tgm.dms[d0:]
    check(sum("[MANUELL NOETIG]" in d for d in dms) == 3 and sum("[ENTZUG ABGEBROCHEN]" in d for d in dms) == 2
          and sum("[KICK ABGEBROCHEN]" in d for d in dms) == 1 and len(dms) == 6,
          "DMs an Max: 3x manuell noetig, 2x Entzug abgebrochen, 1x Kick abgebrochen", str(len(dms)))

    print("\n8) Sicherung: Zahlungs-Check nicht ladbar -> es wird NICHT entfernt")
    faellig("andere_spaeter")
    os.rename(os.path.join(scripts, "check_nichtzahler.py"), os.path.join(scripts, "check_weg.py"))
    job._PRUEFER.update(versucht=False, modul=None)
    d0 = len(tgm.dms)
    (_, out) = still(job.main)
    z = w.erste(k["andere_spaeter"])
    check(z[1] == "pending" and tgm.st(7017) == ("member", "member") and tuple(w.stand(k["andere_spaeter"])) == ("paid", 1),
          "Check fehlt: Zeile bleibt offen, Kunde bleibt drin", str(z))
    check(len(tgm.dms) == d0 + 1 and "[ENTZUG AUSGESETZT]" in tgm.dms[-1], "Max bekommt genau eine DM 'Entzug ausgesetzt'")
    os.rename(os.path.join(scripts, "check_weg.py"), os.path.join(scripts, "check_nichtzahler.py"))
    with open(os.path.join(scripts, "check_nichtzahler.py"), encoding="utf-8") as f:
        v4 = f.read()
    with open(os.path.join(scripts, "check_nichtzahler.py"), "w", encoding="utf-8") as f:
        f.write("raise SystemExit('alte Fassung v3 liefe beim Import los')\n")
    job._PRUEFER.update(versucht=False, modul=None)
    still(job.main)
    check(w.erste(k["andere_spaeter"])[1] == "pending" and tgm.st(7017) == ("member", "member"),
          "alte Check-Fassung neben dem Job: wird nicht importiert, Zeile bleibt offen")
    with open(os.path.join(scripts, "check_nichtzahler.py"), "w", encoding="utf-8") as f:
        f.write(v4)
    job._PRUEFER.update(versucht=False, modul=None)
    still(job.main)
    z = w.erste(k["andere_spaeter"])
    check(z[1] == "done" and tgm.st(7017) == ("left", "left"), "Check wieder da: Entzug laeuft durch", str(z))
    check(zeile(z_spaeter)[0] == "pending" and zeile(z_frueher)[0] == "pending", "nicht faellige Support-Zeilen unberuehrt")

    print("\n9) Abgleich nach dem Entzug + Import-Schutz")
    vorher, d0 = w.abbild(), len(tgm.dms)
    still(abg.main, ["--stichtag", S, "--apply"])
    check(w.abbild() == vorher and len(tgm.dms) == d0, "Entzogene bekommen keine neue Zeile, keine DM")
    with open(os.path.join(scripts, "revoke_access_daily.py"), encoding="utf-8") as f:
        neu = f.read()
    with open(os.path.join(scripts, "revoke_access_daily.py"), "w", encoding="utf-8") as f:
        f.write(neu.replace('if __name__ == "__main__":\n    main()', "main()"))
    try:
        abg.lade_job()
        ok = False
    except ImportError:
        ok = True
    with open(os.path.join(scripts, "revoke_access_daily.py"), "w", encoding="utf-8") as f:
        f.write(neu)
    check(ok, "Abgleich laedt einen Job ohne Import-Schutz nicht (der liefe sonst beim Import los)")
    check(all(m in ("getChatMember", "banChatMember", "unbanChatMember", "revokeChatInviteLink", "sendMessage")
              for m in tgm.methoden()), "kein unerwarteter Telegram-Aufruf im ganzen Test")

    con.close()
    gut = sum(1 for ok, _ in ERGEBNISSE if ok)
    print(f"\nERGEBNIS: {gut}/{len(ERGEBNISSE)} PASS" + ("" if gut == len(ERGEBNISSE) else "  <<< FEHLER"))
    for ok, text in ERGEBNISSE:
        if not ok:
            print("  FAIL:", text)
    return 0 if gut == len(ERGEBNISSE) else 1


def fmt_d(d):
    return d.strftime("%Y-%m-%d") if d else "-"


if __name__ == "__main__":
    sys.exit(main())
