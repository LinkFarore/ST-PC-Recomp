"""Drive st-native over --control (runtime/src/control.c) for Spirit Tracks tests.

    from st_ctl import ST
    st = ST(logfile="run.log")
    st.run(600); st.tap(128, 100); st.shot("a.png")

Environment: ST_ROM / ST_BIOS7 / ST_BIOS9 / ST_PORT override the defaults below.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

# Where your own files are: ST_WORK (default ~/work) holds roms/, bios/, saves/ and runs/; ST_ROM, ST_BIOS7,
# ST_BIOS9 and ST_PORT name single files instead.
HOME = Path(os.environ.get("ST_WORK", str(Path.home() / "work")))
ROM = os.environ.get("ST_ROM", str(HOME / "roms/st_usa.nds"))   # Rev 0 (the decomp's base ROM); Rev 1: roms/st_usa_rev1.nds
B7 = os.environ.get("ST_BIOS7", str(HOME / "bios/bios7.bin"))
B9 = os.environ.get("ST_BIOS9", str(HOME / "bios/bios9.bin"))
PORT = os.environ.get("ST_PORT", str(Path(__file__).resolve().parents[2] / "build/native/st-native"))


class Died(Exception):
    pass


class ST:
    def __init__(self, logfile="st.log", extra=(), env=None):
        e = dict(os.environ); e.setdefault("PH_STATEFILES", "1")   # save states on disk, so later runs can start from them
        if e.get("PH_LANGUAGE"): e.setdefault("PH_CONTROL_WINDOW", "1")   # (the language is set with the window's settings, which --control alone skips)
        e.update(env or {})
        self.log = open(logfile, "w")
        self.p = subprocess.Popen([PORT, ROM, B7, "--bios9", B9, "--control", "--rtc", "2026-11-27 12:00:00", *extra],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, text=True, env=e)
        self.frame = 0
        if not self.p.stdout.readline():   # greeting: "ok <frame>"
            raise Died("did not start (see log)")
        if "--single" in extra and not os.environ.get("ST_DS_SHAPE"):   # as a player first sees it: 16:9, 1280x720
            self.cmd("wide 43"); self.cmd("canvas 1280 720")
        if "--single" in extra: self.cmd("onecam 2")   # (settings.ini isn't read under --control: the player's default for two-screen scenes)

    def cmd(self, line: str) -> str:
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()
        r = self.p.stdout.readline()
        if not r:
            raise Died(f"died during '{line}' (see log)")
        return r.strip()

    def run(self, n: int) -> int:
        r = self.cmd(f"run {n}")
        self.frame = int(r.split()[1])
        return self.frame

    def keys(self, *names):
        self.cmd("keys " + ",".join(names) if names else "keys")

    def press(self, name: str, hold=6, after=20):
        self.keys(name); self.run(hold); self.keys(); self.run(after)

    def tap(self, x: int, y: int, hold=6, after=20):
        self.cmd(f"touch {x} {y}"); self.run(hold); self.cmd("untouch"); self.run(after)

    def shot(self, path: str):
        return self.cmd(f"shot {path}")

    def peek32(self, addr: int) -> int:
        h = self.cmd(f"peek {addr:x} 4").split()[1]
        return int.from_bytes(bytes.fromhex(h), "little")

    def close(self):
        try:
            self.cmd("quit")
        except Exception:
            pass
        self.p.kill()
