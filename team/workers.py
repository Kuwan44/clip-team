"""Saubere Worker-Pools für Clip-Läufe und eine Abschlussprüfung auf übrig gebliebene Worker.

Hintergrund (22.12.2026): Ein abgebrochener Transkriptions-Lauf hinterließ 8 Python-Worker
ohne Elternprozess, die je rund 800 MB Auslagerung belegten. Wird der Elternprozess hart
beendet (TaskStop, Fenster zu), läuft kein ``with``-Block und kein ``atexit`` mehr. Darum
überwacht hier jeder Worker selbst seinen Elternprozess und beendet sich, sobald der weg ist.

Verwendung::

    from team.workers import pool, pruefen
    with pool(8) as ex:
        list(ex.map(job, teile))
    pruefen()          # am Ende des Laufs: meldet und beendet eigene Waisen

Als Befehl: ``python -m team.workers`` (nur anzeigen) oder ``python -m team.workers --beenden``.
"""
from __future__ import annotations

import atexit
import os
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor

_POOLS: list[ProcessPoolExecutor] = []


def _lebt(pid: int) -> bool:
    if sys.platform == "win32":
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _waechter(eltern: int) -> None:
    def loop():
        while True:
            time.sleep(5)
            if not _lebt(eltern):
                os._exit(1)
    threading.Thread(target=loop, daemon=True).start()


def _init(eltern: int, user_init, args) -> None:
    _waechter(eltern)
    if user_init:
        user_init(*args)


def _alle_schliessen(*_):
    for ex in _POOLS:
        for p in list((getattr(ex, "_processes", None) or {}).values()):
            try:
                p.terminate()
            except Exception:
                pass
        ex.shutdown(wait=False, cancel_futures=True)
    _POOLS.clear()


def _signal(signum, frame):
    _alle_schliessen()
    raise SystemExit(128 + signum)


def pool(n: int, initializer=None, initargs=()) -> ProcessPoolExecutor:
    """ProcessPoolExecutor, dessen Worker sich selbst beenden, wenn der Elternprozess stirbt.
    Mit ``with`` benutzen; bei Strg+C/Abbruch werden die Worker zusätzlich aktiv beendet."""
    ex = ProcessPoolExecutor(n, initializer=_init, initargs=(os.getpid(), initializer, initargs))
    _POOLS.append(ex)
    if threading.current_thread() is threading.main_thread():
        for s in (signal.SIGINT, signal.SIGTERM, getattr(signal, "SIGBREAK", None)):
            if s is not None:
                signal.signal(s, _signal)
    return ex


atexit.register(_alle_schliessen)


def waisen(nur_repo: bool = True) -> list[tuple[int, str]]:
    """Python-Prozesse dieses Rechners, die multiprocessing-Worker sind und keinen lebenden
    Elternprozess mehr haben. Andere Python-Programme (Dienste, Server) bleiben außen vor."""
    if sys.platform == "win32":
        ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object "
              "{ \"$($_.ProcessId)`t$($_.ParentProcessId)`t$($_.CommandLine)\" }")
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    else:
        out = subprocess.run(["ps", "-eo", "pid=,ppid=,args="], capture_output=True, text=True).stdout
        out = "\n".join("\t".join(l.split(None, 2)) for l in out.splitlines() if l.strip())
    r = []
    for l in out.splitlines():
        f = l.split("\t", 2)
        if len(f) < 3 or not f[0].strip().isdigit():
            continue
        pid, ppid, cmd = int(f[0]), int(f[1] or 0), f[2]
        if pid == os.getpid() or "multiprocessing" not in cmd or "spawn_main" not in cmd:
            continue
        if _lebt(ppid):
            continue
        r.append((pid, cmd))
    return r


def pruefen(beenden: bool = True) -> int:
    """Abschlussprüfung: meldet verwaiste Worker und beendet sie (Standard). Gibt die Anzahl zurück."""
    w = waisen()
    for pid, cmd in w:
        print(f"Verwaister Worker {pid}: {cmd[:100]}", flush=True)
        if beenden:
            try:
                if sys.platform == "win32":
                    subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
                else:
                    os.kill(pid, signal.SIGKILL)
            except Exception as e:
                print(f"  nicht beendet: {e}", flush=True)
    if not w:
        print("Keine verwaisten Python-Worker.", flush=True)
    return len(w)


if __name__ == "__main__":
    sys.exit(1 if pruefen(beenden="--beenden" in sys.argv) and "--beenden" not in sys.argv else 0)
