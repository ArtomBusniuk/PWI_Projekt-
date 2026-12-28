import threading
import time
import psutil
STATUS = {}
_LOCK = threading.Lock()

def _nazwy_procesow():
    wynik = set()
    for p in psutil.process_iter(["name", "cmdline"]):
        try:
            name = (p.info["name"] or "").lower()
            if name.endswith(".exe"):
                name = name[:-4]
            if name:
                wynik.add(name)

            for argument in p.info["cmdline"] or []:
                czesci = argument.replace("\\", "/").lower().split("/")
                skrypt = czesci[-1]
                if skrypt.endswith(".py"):
                    wynik.add(skrypt[:-3])
                    if skrypt == "main.py" and len(czesci) > 1:
                        wynik.add(czesci[-2])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return wynik

def _petla(klucze, interwal):
    while True:
        uruchomione = _nazwy_procesow()
        with _LOCK:
            for k in klucze:
                STATUS[k] = k.lower() in uruchomione
        time.sleep(interwal)

def start(klucze, interwal=2.0):
    with _LOCK:
        for k in klucze:
            STATUS.setdefault(k, False)

    t = threading.Thread(target=_petla, args=(klucze, interwal), daemon=True)
    t.start()
    return t

def is_running(klucz):
    with _LOCK:
        return STATUS.get(klucz, False)