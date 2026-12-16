"""Shared boot: new game to the file screen checkpoint (state slot 1), then warp helpers."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from st_ctl import ST

def new_game(st):
    st.run(600 - st.frame); st.press("START")
    for f in (900, 1300, 1700, 2100): st.run(f - st.frame); st.tap(128, 100)
    st.run(2400 - st.frame); st.tap(210, 184)
    st.run(2600 - st.frame); st.tap(215, 112)
    st.run(2900 - st.frame); st.tap(215, 112)
    st.run(3100 - st.frame); st.tap(215, 112)
    st.run(3400 - st.frame); st.tap(128, 100)
    st.run(3700 - st.frame); st.tap(150, 45)
    st.run(3850 - st.frame)

def warp(st, scene, room=255, spawn=0, settle=400):
    st.cmd("state load 1"); st.cmd(f"stwarp {scene} {room} {spawn}")
    st.tap(128, 120); st.run(150); st.tap(128, 88); st.run(settle)

SAVES = os.environ.get("ST_SAVES", os.path.join(os.environ.get("ST_WORK", os.path.expanduser("~/work")), "saves"))

def save_args(label):
    """--save arguments for a test save (a fresh copy, so runs don't change the original)."""
    import shutil
    import os
    dst = f"{os.environ.get('ST_TMPDIR', '/tmp')}/st_{label}.sav"; shutil.copy(f"{SAVES}/{label}.sav", dst)   # (ST_TMPDIR: runs side by side)
    return ("--save", dst)

def continue_file(st, shots=None):
    """From boot to play on file 1 of a loaded save: title, file 1, Start, Adventure."""
    st.run(600 - st.frame); st.press("START"); st.run(300)
    st.tap(150, 60); st.run(90); st.tap(150, 60); st.run(90)   # file 1, then its options
    st.tap(128, 122); st.run(150)                              # Start
    if shots: st.shot(shots + "_a.png")
    st.tap(150, 96); st.run(450)                               # Adventure
    if shots: st.shot(shots + "_b.png")

def checkpoint(st, slot, build):
    """Load save state SLOT; if it's missing or from another build, make it with build(st)."""
    r = st.cmd(f"state load {slot}")
    if r.startswith("err"):
        build(st); st.cmd(f"state save {slot}")
        return False
    return True

def aboda(st):
    """New game, file screen checkpoint (slot 1), then Aboda (scene 47)."""
    if not checkpoint(st, 1, new_game): pass
    warp(st, 47)
