"""Enter every scene / room of Spirit Tracks with a late save (stgoto S R 0), let it run, record what happens.

    xvfb-run -a python3 st_sweep.py            all 275 playable rooms (about 30 minutes); results.json + a picture each
    SW_ONLY=f_htown,d_main ...                 only those scenes;  SW_SAVE=<label> another test save
    SW_VIA=41                                  go through that scene first (for rooms of the scene the save starts in)
Rooms come from the player's own extracted ROM (Map/<scene>/mapNN.bin); scene numbers from the decomp's Course.hpp.
A command that takes over two minutes counts as a hang (the run is killed and the sweep goes on)."""
import sys, os, re, json, time, threading, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get("ST_WORK", os.path.expanduser("~/work"))   # zeldaret/st checkout in $WORK/st, a dsd extract in $WORK/rev0/extract
from st_playthrough import Seg, save_args
from st_ctl import Died
SAVE = os.environ.get("SW_SAVE", "chip_s46")
OUT = os.environ.get("SW_OUT", os.path.join(WORK, "runs/sweep")); os.makedirs(OUT, exist_ok=True)
RES = OUT + "/results.json"
names = {}
for l in open(os.path.join(WORK, "st/include/Course/Course.hpp")):
    m = re.search(r"/\*\s*(\d+) \*/ SceneIndex_(\w+)\s*=", l)
    if m: names[m.group(2)] = int(m.group(1))
alias = {"d_snow": "d_snow26", "d_water": "d_water27"}
todo = []
for d in sorted(os.listdir(os.path.join(WORK, "rev0/extract/files/Map"))):
    n = alias.get(d, d)
    if n not in names or d.startswith(("test_", "e3_", "battle", "demo_")): continue
    rooms = sorted({int(f[3:5]) for f in os.listdir(os.path.join(WORK, "rev0/extract/files/Map", d)) if re.match(r"map\d\d", f)})
    for r in rooms: todo.append((d, names[n], r))
only = os.environ.get("SW_ONLY")
if only: todo = [t for t in todo if t[0].startswith(tuple(only.split(",")))]
res = json.load(open(RES)) if os.path.exists(RES) else {}
print(len(todo), "rooms;", len(res), "done")

class Run:
    def __init__(self):
        self.s = Seg("sweep_" + SAVE, save_args(SAVE)); self.st = self.s.st
        self.busy = 0; self.dog = threading.Thread(target=self.watch, daemon=True); self.dog.start()
        st = self.st
        r = st.cmd("state load 9")
        if not r.startswith("ok"):
            self.s.to_file_list()
            self.s.until(lambda: self.s.mode() == 2, "action", tries=8, after=150)
            self.s.wait(lambda: self.s.ui() == 1, 900); st.run(300)
            print("fresh:", st.cmd("where"), st.cmd("state save 9"))
        else: st.run(30)
    def watch(self):
        while True:
            time.sleep(5)
            if self.busy and time.time() - self.busy > 120:
                print("  HANG: killing"); self.hung = True; self.st.p.kill(); return
    def cmd(self, c):
        self.busy = time.time(); r = self.st.cmd(c); self.busy = 0; return r
    def run(self, n): return self.cmd(f"run {n}")

R = None
for (d, sc, rm) in todo:
    key = f"{d}/{rm:02d}"
    if key in res: continue
    if R is None:
        R = Run(); R.hung = False
    t0 = time.time(); out = {"scene": sc, "room": rm}
    try:
        R.cmd("state load 9"); R.run(10)
        via = os.environ.get("SW_VIA")
        if via:
            R.cmd(f"stgoto {via} 0 0"); R.run(400)
        R.cmd(f"stgoto {sc} {rm} 0")
        got = None
        for k in range(40):
            R.run(20); w = R.cmd("where")
            m = re.search(r"scene (\d+) room (\d+) (\w+)", w)
            if m and int(m.group(1)) == sc and int(m.group(2)) == rm: got = w; break
        R.run(240)
        w2 = R.cmd("where"); out["where"] = w2; out["arrived"] = bool(got)
        R.cmd(f"shots {OUT}/{d}_{rm:02d}.png")
        R.run(120); out["alive"] = R.cmd("where")
        out["ok"] = True
    except Died as e:
        out["ok"] = False; out["died"] = "hang" if getattr(R, "hung", False) else "crash"
        try:
            logf = glob.glob(os.path.join(WORK, f"runs/play/sweep_{SAVE}/run.log"))[0]
            out["log"] = open(logf, errors="replace").read()[-1500:]
        except Exception: pass
        R.s.close(); R = None
    out["secs"] = round(time.time() - t0)
    res[key] = out; json.dump(res, open(RES, "w"), indent=1)
    print(key, "OK" if out.get("ok") else out.get("died"), "arrived" if out.get("arrived") else "NOT-ARRIVED", out.get("where", ""), out["secs"], flush=True)
if R: R.s.close()
