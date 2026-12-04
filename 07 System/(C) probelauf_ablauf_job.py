# (C) probelauf_ablauf_job.py
#
# Probelauf des NEUEN Ablauf-Jobs (Repo-Stand von revoke_access_daily.py) gegen die echte
# Datenbank auf Server 2, ohne dass der Job installiert ist. Doppelt abgesichert:
#   - die Datenbank wird nur lesend geoeffnet (mode=ro), ein Schreibversuch scheitert
#   - Telegram: nur getChatMember ist erlaubt, jede andere Methode bricht ab
# Der Token wird vom Job selbst ueber seine Lade-Funktion gelesen und nie ausgegeben
# (Token-Regel Max W., 04.12.2026).
#
# Gebraucht fuer: "Wen wuerde der erste scharfe Lauf anfassen?" vor dem Scharfschalten der
# Nichtzahler-Automatik. Ablauf und Befehle: Wissensbasis, NICHTZAHLER-AUTOMATIK, "Probelauf".
#
# Voraussetzung: liegt in einem eigenen Temp-Ordner auf Server 2 (z. B. /root/nz-probelauf-JJJJMMTT,
# Rechte 700) zusammen mit revoke_access_daily.py und check_nichtzahler.py OHNE "(C) " im Namen.
# NICHT nach /home/botuser/scripts/ legen. Der Ordner wird danach wieder entfernt.
#
# Aufruf:
#   CT_BOTDIR=/home/botuser/copy-trading-bot CT_REVOKE_LOG=<Temp-Ordner>/job.log \
#       python3 probelauf_ablauf_job.py [--date JJJJ-MM-TT]
import os
import sqlite3 as _sqlite3
import sys

assert "--apply" not in sys.argv, "Probelauf: --apply ist hier nicht erlaubt"
hier = os.path.dirname(os.path.abspath(__file__))
os.chdir(hier)
sys.path.insert(0, hier)
sys.argv = ["revoke_access_daily.py"] + sys.argv[1:]
import revoke_access_daily as job  # noqa: E402

assert job.APPLY is False


class NurLesen:
    """Ersetzt das sqlite3-Modul im Job: jede Verbindung ist nur lesend."""

    def __getattr__(self, n):
        return getattr(_sqlite3, n)

    @staticmethod
    def connect(pfad, timeout=15, **kw):
        return _sqlite3.connect("file:" + os.path.abspath(pfad) + "?mode=ro", uri=True, timeout=timeout)


echt_tg = job.tg
zaehler = {}


def nur_lesen_tg(method, **params):
    if method != "getChatMember":
        raise AssertionError("Probelauf: Telegram-Methode nicht erlaubt: " + method)
    zaehler[method] = zaehler.get(method, 0) + 1
    return echt_tg(method, **params)


job.sqlite3 = NurLesen()
job.tg = nur_lesen_tg
job.main()
print("TELEGRAM-AUFRUFE:", zaehler or "keine")
