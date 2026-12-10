# (C) pruefe_mitglieder.py
#
# Festes Pruef-Skript (Token-Regel Max W., 09.12.2026): Wer sitzt in Main und Scalp, und ist der
# Einladungslink eines Kontos noch gueltig? NUR LESEN.
#
#   - Telegram: nur getChatMember. Jede andere Methode bricht ab.
#   - Der Token wird vom Ablauf-Job selbst ueber seine Lade-Funktion gelesen (import
#     revoke_access_daily). Dieses Skript fasst ihn nicht an und gibt ihn nie aus: kein print,
#     kein Log, keine Datei, Fehler nur als Typname.
#   - Datenbank nur lesend (mode=ro).
#   - Link-Pruefung ueber die oeffentliche Vorschauseite https://t.me/+<Code> (ohne Token, siehe
#     Wissensbasis LINK-PRUEFUNG). Ausgegeben wird nur "gueltig" / "nicht gueltig", nie der Link.
#     Gueltig heisst bei unseren Einmal-Links: nie benutzt. Nicht gueltig: benutzt oder widerrufen.
#
# Ablage auf Server 2: eigener Temp-Ordner (z. B. /root/pruef-JJJJMMTT, Rechte 700), Datei OHNE
# "(C) " im Namen. NICHT nach /home/botuser/scripts/ legen. Ordner danach wieder entfernen.
#
# Aufruf (Konten = dashboard_users.id; --tg fuer Telegram-IDs, die nicht am Konto stehen):
#   python3 pruefe_mitglieder.py --konto 146 364 211 --tg 355002795 6361330645
#   Optional: --kein-link (nur Gruppen), --keine-gruppen (nur Links)
import os
import re
import sqlite3
import sys
import urllib.request

SCRIPTS = "/home/botuser/scripts"
os.environ.setdefault("CT_BOTDIR", "/home/botuser/copy-trading-bot")
# Der Job schreibt beim Import nichts; falls doch, nie ins Live-Log.
os.environ["CT_REVOKE_LOG"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pruef.log")

args = sys.argv[1:]
assert "--apply" not in args, "Pruef-Skript: --apply ist nicht erlaubt"
sys.argv = ["revoke_access_daily.py"]  # Job im Probemodus importieren
sys.path.insert(0, SCRIPTS)
import revoke_access_daily as job  # noqa: E402

assert job.APPLY is False
_echt_tg = job.tg


def _nur_lesen(method, **params):
    if method != "getChatMember":
        raise AssertionError("Pruef-Skript: Telegram-Methode nicht erlaubt: " + method)
    return _echt_tg(method, **params)


job.tg = _nur_lesen


def status(chat_id, user_id):
    try:
        r = job.tg("getChatMember", chat_id=chat_id, user_id=user_id)
    except AssertionError:
        raise
    except Exception as e:  # nur Typname, nie den Text (koennte die Adresse enthalten)
        return "Fehler:" + type(e).__name__
    if r.get("ok"):
        return r.get("result", {}).get("status") or "?"
    # job.tg() liest bei HTTP 400 den Antworttext nicht; der Fehlertext von urllib enthaelt nur
    # "HTTP Error 400: Bad Request", nie die Adresse. 400 bei getChatMember heisst bei bekannter
    # Gruppe: Telegram kennt den Account in dieser Gruppe nicht (nicht drin).
    fehler = str(r.get("error") or "")
    if fehler.startswith("HTTP Error 400"):
        return "nicht gefunden (400)"
    if fehler:
        return "Fehler:" + fehler.split(":")[0][:30]
    d = str(r.get("description") or "")
    if "not found" in d.lower() or "participant_id_invalid" in d.lower():
        return "nicht gefunden"
    return "Fehler" + (":" + d[:60] if d else "")


def link_zustand(link):
    if not link:
        return "kein Link"
    m = re.search(r"(?:t|telegram)\.me/(\+[A-Za-z0-9_-]+|joinchat/[A-Za-z0-9_-]+)", link)
    if not m:
        return "Link-Format unbekannt"
    url = "https://t.me/" + m.group(1)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf-8", "replace")
    except Exception as e:
        return "Fehler:" + type(e).__name__
    allgemein = 'content="Join group chat on Telegram"' in html
    gruppe = "tgme_page_title" in html and re.search(r"\d[\d\s]*\s+(subscribers|members)", html)
    if gruppe and not allgemein:
        return "GUELTIG (nie benutzt)"
    if allgemein and not gruppe:
        return "nicht gueltig"
    return "unklar"


def werte(flag):
    if flag not in args:
        return []
    out = []
    for a in args[args.index(flag) + 1:]:
        if a.startswith("--"):
            break
        out.append(a)
    return out


konten = [int(x) for x in werte("--konto")]
tg_ids = werte("--tg")
gruppen = "--keine-gruppen" not in args
links = "--kein-link" not in args

con = sqlite3.connect("file:" + os.path.join(job.BOTDIR, "copy_trading.db") + "?mode=ro", uri=True)
for k in konten:
    row = con.execute(
        "SELECT d.id, coalesce(c.name,''), d.telegram_chat_id, d.telegram_invite_link, d.payment_status, "
        "coalesce(c.is_active,'') FROM dashboard_users d LEFT JOIN customers c ON c.id=d.customer_id "
        "WHERE d.id=?", (k,)).fetchone()
    if not row:
        print(f"Konto {k}: nicht gefunden")
        continue
    _, name, tg, link, pay, aktiv = row
    teile = [f"Konto {k} {name} | {pay}, aktiv={aktiv}"]
    if gruppen:
        if tg:
            teile.append(f"TG {tg}: Main {status(job.MAIN, tg)}, Scalp {status(job.SCALP, tg)}")
        else:
            teile.append("keine Telegram-ID am Konto")
    if links:
        teile.append("Link: " + link_zustand(link))
    print(" | ".join(teile))
con.close()

if gruppen:
    for t in tg_ids:
        print(f"TG {t}: Main {status(job.MAIN, t)}, Scalp {status(job.SCALP, t)}")
