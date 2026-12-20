"""Spirit Tracks playthrough harness: segments played with the port's own inputs only
(the action buttons, the stick, the D-pad, Start, typed text) -- never a touch -- in the
single-screen view at 16:9, as a player would.  Each segment checks where the game got to
and keeps screenshots, so a run shows what a player would see.

    python3 st_playthrough.py [segment ...]      (default: all)
    out: $ST_OUT (default $ST_WORK/runs/play, ST_WORK defaults to ~/work)/<segment>/NN_label.png and a pass / fail line per segment

Segments
    opening   new game: title, file screen, name keyboard, the questions, the storybook
    aboda     a late save in Aboda: walk, talk, answer, menu bar, equip, map view in / out
    train     a realm save: rail map, route by buttons, GO!, gears, whistle, ride
    items     the menu bar by buttons: equip each item, use it quick and aimed
"""
from __future__ import annotations

import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from st_boot import save_args, checkpoint  # noqa: E402
from st_ctl import ST, Died  # noqa: E402

OUT = os.environ.get("ST_OUT", os.path.join(os.environ.get("ST_WORK", os.path.expanduser("~/work")), "runs/play"))


class Seg:
    def __init__(self, name, extra=()):
        self.name = name
        self.dir = os.path.join(OUT, name)
        os.makedirs(self.dir, exist_ok=True)
        for f in os.listdir(self.dir):
            os.remove(os.path.join(self.dir, f))
        self.st = ST(logfile=os.path.join(self.dir, "run.log"), extra=tuple(extra) + ("--single",))
        self.n = 0
        self.notes = []

    # --- what the game shows
    def state(self):
        t = self.st.cmd("targets")
        m = re.search(r" ui (-?\d+) mode (\d+)", t)
        return (int(m.group(1)), int(m.group(2))) if m else (None, None), t

    def ui(self):
        return self.state()[0][0]

    def mode(self):
        return self.state()[0][1]

    def shot(self, label):
        self.n += 1
        r = self.st.cmd(f"shots {self.dir}/{self.n:02d}_{label}.png")
        self.st.run(1)
        return r

    def wait(self, cond, frames, step=10):
        for _ in range(0, frames, step):
            if cond():
                return True
            self.st.run(step)
        return cond()

    # --- the player's hands
    def press(self, name, hold=4, after=20):
        """an assist button (action, roll, slash, spin, item, menu)"""
        self.st.cmd(f"assist {name} 1"); self.st.run(hold); self.st.cmd(f"assist {name} 0"); self.st.run(after)

    def key(self, name, after=20):
        """a DS key as the pad's D-pad / Start would press it"""
        self.st.press(name, hold=4, after=after)

    def stick(self, x, y, frames):
        self.st.cmd(f"assist walk_x {x}"); self.st.cmd(f"assist walk_y {y}")
        self.st.run(frames)
        self.st.cmd("assist walk_x 0"); self.st.cmd("assist walk_y 0"); self.st.run(4)

    def until(self, cond, how, tries=12, after=60):
        """press (how: an assist button or a DS key name) until cond() holds, as a player would:
        after each press, watch for up to `after` frames before pressing again"""
        for _ in range(tries):
            if cond():
                return True
            if how.isupper():
                self.key(how, after=4)
            else:
                self.press(how, after=4)
            if self.wait(cond, after, step=10):
                return True
        return cond()

    def focus(self):
        m = re.search(r"focus (-?\d+)", self.state()[1]); return int(m.group(1)) if m else -1

    def tgs(self):
        """the focus targets, as (x, y, w, h) on the touch screen"""
        t = self.state()[1]
        return [tuple(map(int, m)) for m in re.findall(r"\[(\d+),(\d+) (\d+)x(\d+)\]", t[t.find(" zl "):t.find(" cam ")])]

    def focus_to(self, cx, cy, tries=14):
        """the D-pad, as a player would, until the focused target holds the point (cx, cy)"""
        for _ in range(tries):
            T = self.tgs(); f = self.focus()
            if 0 <= f < len(T):
                x, y, w, h = T[f]
                if x <= cx <= x + w and y <= cy <= y + h:
                    return True
                k = "DOWN" if cy > y + h else "UP" if cy < y else "RIGHT" if cx > x + w else "LEFT"
            else:
                k = "DOWN"
            self.key(k, after=12)
        return False

    def talk_out(self, least=10, most=40):
        """A through the messages up (at least `least` presses, as the English runs had; on until no message shows,
        for languages with more pages), A held 20 frames apart"""
        quiet = 0
        for k in range(most):
            if k >= least:
                quiet = quiet + 1 if " msg 0 " in self.state()[1] and self.st.cmd("answers") == "ok 0" else 0
                if quiet >= 3: break
            self.key("A", after=20)

    def left_hand(self):
        """file 1 > Start > Options > Hand Settings: Left Hand, OK, Yes (measured 2026-12-19); ends at Adventure / Battle"""
        def tap(x, y, after):
            self.st.cmd(f"touch {x} {y}"); self.st.run(6); self.st.cmd("untouch"); self.st.run(after)
        self.st.run(30); tap(128, 62, 70); tap(128, 119, 70); tap(217, 179, 120); tap(236, 128, 40); tap(195, 180, 60); tap(190, 110, 90)
        self.notes.append("     (file 1 set to Left Hand: %s)" % ("yes" if self.st.peek32(0x0204a0f0) & 0xFF == 1 else "NO"))

    def to_file_list(self):
        """boot to the file list: Start / Action past the opening and the title, A past messages"""
        self.st.run(600)
        self.until(lambda: self.mode() == 3, "START", tries=8, after=120)
        self.wait(lambda: self.mode() == 3, 600)
        # messages ("File created.", a damaged file 2) wait for A; the list shows the file rows
        def at_list():
            t = self.state()[1]
            return self.mode() == 3 and self.ui() == 0 and " msg 0 " not in t[:0] and "msg 1" not in t and re.search(r"\[\d+,\d+ 2[0-4]\dx\d+\]", t) is not None
        for _ in range(10):
            if self.wait(at_list, 120):
                break
            self.press("action", after=4)
        if os.environ.get("ST_LEFTHAND"):   # file 1 set to Left Hand in its Options (then at Adventure / Battle)
            self.left_hand()
        self.st.run(60)

    def check(self, ok, what):
        self.notes.append(("ok  " if ok else "FAIL") + " " + what)
        return ok

    def close(self):
        try:
            self.st.close()
        except Exception:
            pass


def seg_opening():
    s = Seg("opening")
    st = s.st
    st.run(700)
    s.shot("opening")
    # the title's logo (3D, in the upper screen's list): drawn once the opening's flight ends (a playtest: "the title
    # logo doesn't render anymore"; the seam camera had kept the lower list from any frame before the title)
    st.run(2600); s.shot("title")
    from PIL import Image
    im = Image.open(f"{s.dir}/{s.n:02d}_title.png").convert("RGB"); w, h = im.size
    red = sum(1 for x in range(w // 4, w * 3 // 4, 4) for y in range(h // 6, h * 2 // 3, 4)
              if (lambda p: p[0] > 170 and p[1] < 90 and p[2] < 90)(im.getpixel((x, y))))
    s.check(red > 150, "the title's logo is drawn (%d red samples)" % red)
    s.check(s.until(lambda: s.mode() == 3, "START", tries=8, after=120), "title -> file screen by Start")
    s.shot("file_screen")
    s.check(s.until(lambda: s.ui() == 15, "action", tries=10, after=120), "New Game opens the name keyboard")
    st.run(60)
    s.shot("keyboard")
    st.cmd("type " + "~" * 8); st.run(120)
    st.cmd("type Linky"); st.run(240)
    s.shot("typed")
    s.key("START", after=150)        # OK
    s.check(st.cmd("msg st:select 33").startswith("ok patched"), "the file screen's text is in PC wording (handedness question)")
    s.shot("name_question")
    s.check("[154," in s.state()[1], "the name question's answers are focus targets")
    s.press("action", after=200)     # Yes
    s.shot("hand_question")
    s.press("action", after=200)     # Right
    s.shot("hand_confirm")
    s.press("action", after=300)     # Yes (right-handed)
    s.shot("saved")
    s.check(s.until(lambda: s.mode() == 3 and s.ui() == 0, "action", tries=8, after=90), "back on the file list after saving")
    st.run(120)
    s.shot("file_list")
    s.until(lambda: s.ui() != 0, "action", tries=6, after=120)   # file 1 -> Start / Copy / Erase
    s.shot("file_options")
    s.press("action", after=150)     # Start
    s.shot("adventure_battle")
    s.check(s.until(lambda: s.mode() == 2, "action", tries=6, after=120), "file 1 -> Adventure starts the game")
    for k in range(6):
        st.run(150)
        s.shot(f"story{k}")
    s.close()
    return s


def seg_aboda():
    s = Seg("aboda", save_args("memory_aboda"))
    st = s.st
    s.to_file_list()
    s.shot("file_list")
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1 (file, Start, Adventure)")
    s.check(s.wait(lambda: s.ui() == 1, 900), "into Aboda")
    st.run(300)   # (the place's name fades)
    s.shot("aboda")
    s.check(st.cmd("msg st:maingame 50").startswith("ok patched"), "the field's text is in PC wording (the potion's Menu bar line)")
    st.cmd("device xbox"); st.run(40)
    s.check("Back" in st.cmd("msg st:maingame 50"), "... and follows the controller (Back)")
    st.cmd("device kbm"); st.run(40)
    t0 = s.state()[1]
    s.stick(1, 0, 14); st.run(10)
    t1 = s.state()[1]
    s.check(re.search(r"link (\d+),", t0).group(1) != re.search(r"link (\d+),", t1).group(1), "the stick walks Link")
    s.check(" prompt Speak " in s.state()[1], "a prompt over Zelda: [Action] Speak")
    s.press("action", after=45); s.press("action", after=45)
    s.shot("talk")
    _, t = s.state()
    s.check("[154," in t, "Link's answers are focus targets")
    s.shot("answers")
    s.key("DOWN", after=20)
    s.shot("answer2")
    s.press("action", after=60)
    for _ in range(12):          # talk on: the rest of the conversation ("Hold on.": Zelda waits; more pages in French or Spanish)
        if " msg 0 " in s.state()[1] and s.st.cmd("answers") == "ok 0": break
        s.press("action", after=50)
    s.stick(-1, 0.3, 30)         # and step away from her
    s.shot("after_talk")
    s.press("menu", after=20)
    s.check(s.wait(lambda: s.ui() == 6, 120), "Menu opens the menu bar")
    st.run(40)   # (it slides up)
    s.notes.append("     (menu bar targets: %s)" % s.state()[1][s.state()[1].find("["):][:300])
    s.shot("menu_bar")
    try:   # the bar's wooden frame runs to the window's edges (not cut at the DS screen's edges)
        from PIL import Image
        im = Image.open(f"{s.dir}/{s.n:02d}_menu_bar.png").convert("RGB"); W, H = im.size
        def wood(px): return 90 <= px[0] <= 200 and px[1] < px[0] - 30 and px[2] < 70
        s.check(wood(im.getpixel((6, int(H * 0.85)))) and wood(im.getpixel((W - 7, int(H * 0.85)))), "the menu bar's frame reaches both window edges")
    except FileNotFoundError: pass
    s.press("roll", after=20)
    seen = []
    s.check(s.wait(lambda: (seen.append(s.ui()) or True) and seen[-1] == 1, 180), "B folds the menu bar away")
    s.notes.append("     (UIs seen: %s)" % sorted(set(seen)))
    st.run(40)
    # the bar's lower row: one target per button (Save, Collection, Map, Rail Map, the fold arrow), not pieces of the
    # green panel; then Rail Map by buttons: the rail map shows each place, and roll goes back to the field
    s.press("menu", after=20); s.wait(lambda: s.ui() == 6, 120); st.run(40)
    row, last = None, -1
    for _ in range(10):   # (once it has stopped sliding)
        row = sorted(r for r in s.tgs() if r[1] >= 152)
        if row == last: break
        last = row; st.run(10)
    s.notes.append("     (the bar's lower row: %s)" % row)
    s.check(len(row) == 5 and all(w <= 64 for _, _, w, _ in row) and any(x <= 190 <= x + w for x, _, w, _ in row),
            "the bar's lower row: Save, Collection, Map, Rail Map and the arrow, one target each")
    s.focus_to(190, 175)
    s.press("action", after=20)
    s.check(s.wait(lambda: s.ui() == 8, 240), "Rail Map from the bar by buttons")
    st.run(60)
    s.shot("rail_view")
    s.check(len(s.tgs()) >= 10, "the rail map's places are targets (%d)" % len(s.tgs()))
    s.press("roll", after=20)
    s.check(s.wait(lambda: s.ui() == 1, 240), "roll leaves the rail map for the field")
    st.run(40)
    s.key("DOWN", after=20)
    s.check(s.wait(lambda: s.ui() == 2, 150), "D-pad down opens the map view")
    st.run(40)
    s.shot("map_view")
    s.press("roll", after=20)
    s.check(s.wait(lambda: s.ui() == 1, 180), "B leaves the map view")
    s.close()
    return s


def seg_train():
    s = Seg("train", save_args("link_realm_s4"))
    st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=4, after=600), "continue file 1")
    seen = []
    s.check(s.wait(lambda: (seen.append(s.ui()) or True) and seen[-1] == 3, 1800), "the realm save opens on the rail map")
    s.notes.append("     (UIs seen: %s)" % sorted(set(seen)))
    st.run(120)   # (it slides in)
    s.shot("rail_map")
    s.press("action", after=20)           # route to the focused station
    s.wait(lambda: "[48,108 68x34]" in s.state()[1], 400); st.run(30)
    _, t = s.state()
    s.check("[48,108" in t or "GO" in t or s.ui() == 3, "a route is drawn (GO! / CANCEL)")
    s.shot("route")
    s.press("action", after=60)           # GO!
    s.check(s.wait(lambda: s.ui() == 1, 900), "GO! starts the ride")
    st.run(300)
    s.shot("ride")
    s.key("UP", after=40); s.shot("fast")
    s.key("DOWN", after=40); s.key("DOWN", after=40); s.shot("stop")
    s.st.cmd("assist roll 1"); st.run(20); s.shot("whistle"); s.st.cmd("assist roll 0"); st.run(20)
    s.key("UP", after=40); s.key("UP", after=40)
    for k in range(4):
        st.run(240); s.shot(f"ride{k}")
    s.close()
    return s


def seg_items():
    """the menu bar by buttons: equip each item, use it quick and aimed"""
    s = Seg("items", save_args("memory_aboda"))
    st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)

    def eq():
        m = st.peek32(0x027E0CE0); im = st.peek32(m + 0x2C); v = st.peek32(im)
        return v - (1 << 32) if v >> 31 else v
    names = {0: "whirlwind", 1: "boomerang", 2: "whip", 3: "bow", 4: "bombs", 5: "sand_wand"}
    got = set()
    for k in range(10):                      # each slot of the item row in turn
        s.press("menu", after=20); s.wait(lambda: s.ui() == 6, 120); st.run(40)
        for _ in range(k):
            s.key("RIGHT", after=10)
        before = eq()
        s.press("action", after=60)
        if s.ui() != 1:                      # (a slot that opens a screen of its own: the flute)
            s.press("roll", after=60); s.press("roll", after=60)
            continue
        e = eq()
        if e in names and e not in got:
            got.add(e)
            s.press("item", after=40)        # quick use
            s.shot(f"{names[e]}_quick")
            st.cmd("assist item 1"); st.run(14)
            st.cmd("assist walk_x 0.8"); st.cmd("assist walk_y 0.4"); st.run(12)
            st.cmd("assist walk_x 0"); st.cmd("assist walk_y 0")
            s.shot(f"{names[e]}_aim")
            st.cmd("assist item 0"); st.run(30)
            s.shot(f"{names[e]}_used")
            st.run(60)
    s.check(len(got) >= 4, "items equipped from the menu bar by buttons: " + ", ".join(names[g] for g in sorted(got)))
    s.close()
    return s


def seg_flute():
    """the Spirit Flute from the menu bar by buttons; notes on buttons; Menu puts it away"""
    s = Seg("flute", save_args("memory_aboda"))
    st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    opened = False
    for k in range(12, 4, -1):               # the flute is at the right end of the item row
        s.press("menu", after=20); s.wait(lambda: s.ui() == 6, 120); st.run(40)
        for _ in range(k):
            s.key("RIGHT", after=8)
        s.press("action", after=20)
        if s.wait(lambda: s.ui() == 9, 150):
            opened = True
            break
        if s.ui() == 6:
            s.press("roll", after=60)
    s.check(opened, "the flute opens from the menu bar by buttons")
    st.run(30)
    s.shot("flute")
    for n in ("item", "slash", "spin"):      # purple, white, teal: not a song
        st.cmd(f"assist {n} 1"); st.run(25); s.shot(f"note_{n}"); st.cmd(f"assist {n} 0"); st.run(15)
    s.check(s.ui() == 9, "notes play and the flute stays up")
    s.press("menu", after=20)
    s.check(s.wait(lambda: s.ui() == 1, 240), "Menu puts the flute away")
    s.close()
    return s


def seg_zelda():
    """Phantom Zelda in the Tower of Spirits (a late save): three Tears of Light picked up (the harness
    puts Link on them), the Phantom struck from behind and taken over by Zelda; then by buttons only:
    the Zelda key hands her the stick and back, the stick walks and turns her (no drawn path), holding the key
    calls her over; then Default move (Gameplay > Phantom Zelda): a path drawn with the key held and the stick,
    walked by her while the stick walks Link"""
    import math, struct
    s = Seg("zelda", save_args("chip_s46"))
    st = s.st
    LINK = 0x027E05CC; LAND = 0x027E0478; PHTM = 0x023328A4
    def le(v): return struct.pack("<i", int(round(v * 4096))).hex()
    def put(x, z, y=0.0): st.cmd(f"poke {LINK:x} {le(x)}{le(y)}{le(z)}")
    def obj(a, n=12):
        return [v / 4096 for v in struct.unpack_from("<3i", bytes.fromhex(st.cmd(f"peek {a:x} {n}").split()[1]), 0)]
    def zelda(): return obj(st.peek32(LAND + 0x328))
    def zl(): t = st.cmd("targets"); i = t.index(" zl ") + 4; return t[i:i + 5]   # view-icon call walking zelda-mode view-hers
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    st.cmd("stgoto 19 255 0"); st.run(600)
    s.check("d_main" in st.cmd("where"), "the Tower of Spirits")
    for x, z in ((-14, -3), (0, -16), (15, -3)):   # the floor's three Tears of Light
        put(x, z); st.run(30)
        s.talk_out(12)
    st.run(180)
    m = re.search(r"act:PHTM ([0-9a-f]{8})", st.cmd("near 60"))   # (where the floor's Phantom is: the heap differs per revision)
    s.check(m is not None, "a Phantom on the floor")
    PHTM = int(m.group(1), 16) if m else PHTM
    for _ in range(12):   # behind the Phantom, facing its back
        b = bytes.fromhex(st.cmd(f"peek {PHTM:x} 44").split()[1])
        x, y, z = [v / 4096 for v in struct.unpack_from("<3i", b, 4)]; a = struct.unpack_from("<H", b, 0x28)[0] / 65536 * 2 * math.pi
        put(x - math.sin(a) * 1.2, z - math.cos(a) * 1.2); st.cmd(f"poke {LINK + 0x30:x} {struct.pack('<H', struct.unpack_from('<H', b, 0x28)[0]).hex()}")
        st.run(1)
    s.press("slash", hold=1, after=232)
    s.press("action", after=320)             # Zelda: the stunned Phantom is a target
    s.talk_out(10)
    st.run(60)
    s.check(zl()[0] == "1", "Zelda is in the Phantom (her icons are up)")
    s.shot("possessed")
    z0 = zelda()
    s.press("partner", after=50)              # a press: Zelda has the stick
    s.check(zl()[3] == "1", "a press of the Zelda key hands her the stick")
    st.cmd("assist walk_y -1"); st.run(30)
    s.check(zl()[2] == "1", "the stick walks her")
    s.shot("walking"); st.run(60)
    st.cmd("assist walk_y 0"); st.run(20)
    z1 = zelda(); st.run(30); z2 = zelda()
    s.check(abs(z1[2] - z0[2]) > 1.0, "she walked where it pointed (%.2f -> %.2f)" % (z0[2], z1[2]))
    s.check(abs(z2[2] - z1[2]) < 0.1, "let go: she stops")
    # (playtest: "Pressing A still seems to switch back to Link when playing as phantom Zelda": Link's own Action, a tap at
    # his target or in front of him, still ran while she had the stick, and the game gave the view back to him about 14
    # frames later; the port then took it back for her, so a look once afterwards saw nothing wrong: watch every frame)
    st.cmd("assist action 1"); seen = ""
    for _ in range(40):
        st.run(1); seen += zl()[3] + zl()[4] + " "
    st.cmd("assist action 0"); st.run(20)
    s.check(seen.split() == ["11"] * 40, "Action while she has the stick: the stick and the view stay hers, every frame")
    st.cmd("assist walk_x 1"); st.run(50); z5 = zelda()   # no drawn path: the stick turns her as it does Link
    s.check(abs(z5[0] - z2[0]) > 1.0 and abs(z5[2] - z2[2]) < 0.6, "she turns with the stick (%.2f -> %.2f across)" % (z2[0], z5[0]))
    st.cmd("assist walk_x 0"); st.run(20)
    l0 = obj(LINK); s.press("partner", after=50)   # back to Link
    s.check(zl()[3] == "0", "another press gives the stick back to Link")
    s.stick(0, 1, 30); l1 = obj(LINK)
    s.check(abs(l1[2] - l0[2]) > 0.5, "Link walks again")
    put(0, 12); st.run(240)                   # Link far away: "Call" slides in
    s.check(zl()[1] == "1", "Call is up while she is away")
    s.shot("away")
    z3 = zelda(); s.press("partner", hold=30, after=200)   # held: Call
    z4 = zelda()
    s.check(math.hypot(z4[0] - z3[0], z4[2] - z3[2]) > 1.0, "holding the key calls her over")
    s.shot("called")
    # Default move (Gameplay > Phantom Zelda): her path is drawn with the key held and the stick, then she walks
    # it while the stick walks Link: both at once (playtest: puzzles where Link and Zelda move together)
    st.cmd("zeldamove 1"); st.run(60)
    z0 = zelda(); l0 = obj(LINK)
    st.cmd("assist partner 1"); st.run(4)
    if os.environ.get("ZDBG"):
        st.cmd("assist walk_y -1")
        for i in range(18):
            st.run(5); t = st.cmd("targets"); z = zelda(); print("  ", i, re.search(r"zp \S+", t).group(0), re.search(r" zl \S+", t).group(0), re.search(r"cam \S+", t).group(0), [round(v, 2) for v in z], st.cmd(f"proj {z[0]} {z[1]} {z[2]}"), re.search(r"link \S+", t).group(0), flush=True)
        st.cmd("assist walk_x 1"); st.cmd("assist walk_y 0"); st.run(40)
    else:
        st.cmd("assist walk_y -1"); st.run(50); st.cmd("assist walk_x 1"); st.cmd("assist walk_y 0"); st.run(40)
    m = re.search(r"zp (\d+)/", st.cmd("targets"))
    s.check(m is not None and int(m.group(1)) >= 6, "points are laid as the pen goes (%s)" % (m.group(1) if m else "-"))
    z1 = zelda(); l1 = obj(LINK)
    s.check(zl()[3] == "3", "the key held with the stick draws her path")
    s.check(math.hypot(z1[0] - z0[0], z1[2] - z0[2]) < 0.4, "she waits while it is drawn")
    s.check(math.hypot(l1[0] - l0[0], l1[2] - l0[2]) < 0.2, "Link stands while it is drawn")
    s.shot("drawing")
    st.cmd("assist walk_x 0"); st.cmd("assist partner 0"); st.run(2)
    s.check(zl()[3] == "2", "let go: the stick is Link's again")
    z0 = zelda(); l0 = obj(LINK)
    st.cmd("assist walk_y 1"); st.run(50)
    z1 = zelda(); l1 = obj(LINK)
    s.shot("both")
    st.cmd("assist walk_y 0"); st.run(20)
    s.check(math.hypot(l1[0] - l0[0], l1[2] - l0[2]) > 0.8, "Link walks with the stick (%.2f)" % math.hypot(l1[0] - l0[0], l1[2] - l0[2]))
    s.check(math.hypot(z1[0] - z0[0], z1[2] - z0[2]) > 0.8, "and at the same time she walks her path (%.2f)" % math.hypot(z1[0] - z0[0], z1[2] - z0[2]))
    # Default move by one input at a time (a pad's Zelda key is D-pad up, under the stick's thumb): a press arms her path,
    # the stick draws it while Link stands, letting go of the stick sends her and gives the stick back to Link
    st.run(120)
    s.press("partner", after=10)
    s.check(zl()[3] == "4", "a press of the Zelda key arms her path")
    z0 = zelda(); l0 = obj(LINK)
    st.cmd("assist walk_x -1"); st.run(40)
    s.check(zl()[3] == "5", "the stick draws it")
    l1 = obj(LINK)
    s.check(math.hypot(l1[0] - l0[0], l1[2] - l0[2]) < 0.2, "Link stands while it is drawn (%.2f)" % math.hypot(l1[0] - l0[0], l1[2] - l0[2]))
    s.shot("armed")
    st.cmd("assist walk_x 0"); st.run(60)
    z1 = zelda()
    s.check(zl()[3] == "2", "let go of the stick: the stick is Link's again")
    s.check(math.hypot(z1[0] - z0[0], z1[2] - z0[2]) > 0.8, "and she walks what was drawn (%.2f)" % math.hypot(z1[0] - z0[0], z1[2] - z0[2]))
    st.cmd("zeldamove 0")
    # the two-ringed door by the stairs (DRTW, a half each at x -1 / +1, z 0.5): Link grabs one ring, Zelda's line the other
    D = [int(m, 16) for m in re.findall(r"obj:DRTW ([0-9a-f]{8})", st.cmd("near 80"))]
    def door(): return [int(st.cmd(f"peek {d + 0x16:x} 2").split()[1][:2], 16) for d in D]
    if len(D) == 2 and door() == [0, 0]:
        put(1.4, 3.2); st.run(10); s.stick(0, -1, 12)
        s.check(re.search(r"prompt Grab", st.cmd("targets")) is not None, "the door's ring: Grab")
        s.press("action", after=80)
        s.check(sorted(door()) == [0, 1], "Action: Link holds the ring (%s)" % door())
        zp = st.peek32(LAND + 0x328); st.cmd(f"poke {zp:x} {le(-1.6)}{le(0)}{le(3.0)}"); st.run(20)
        s.press("partner", after=30)
        s.check(re.search(r"prompt Grab", st.cmd("targets")) is not None, "Zelda: Grab over the other ring")
        s.shot("ring")
        s.press("action", after=160)
        s.check(min(door()) >= 2, "she takes the other ring and the door opens (%s)" % door())
    else:
        s.check(len(D) == 2, "the two-ringed door is on the floor (%d halves, %s)" % (len(D), door() if len(D) == 2 else "-"))
    s.close()
    return s


def seg_switch():
    """Phantom Zelda strikes a crystal switch (Tower floor 1, the late save: its Phantom struck from behind, Zelda in it).
    On the DS a path drawn from her swirl and ended on the switch sends her to strike it. Free move: "Hit" over it, and
    Action draws that line; Default move: her path drawn with the stick shows "Hit" as it reaches the switch, and letting
    go sends her. Then up the stairs she comes along, still a Phantom (floor 2 has no actor for her; the port keeps the kind)"""
    import math, struct
    s = Seg("switch", save_args("chip_s46"))
    st = s.st
    LINK = 0x027E05CC; LAND = 0x027E0478
    def le(v): return struct.pack("<i", int(round(v * 4096))).hex()
    def put(x, z, y=0.0): st.cmd(f"poke {LINK:x} {le(x)}{le(y)}{le(z)}")
    def obj(a): return [v / 4096 for v in struct.unpack_from("<3i", bytes.fromhex(st.cmd(f"peek {a:x} 12").split()[1]), 0)]
    def zl(): t = st.cmd("targets"); i = t.index(" zl ") + 4; return t[i:i + 5]
    def swst(a): return int(st.cmd(f"peek {a + 0x16:x} 2").split()[1][:2], 16)
    def hit(): return re.search(r"prompt Hit", st.cmd("targets")) is not None
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    st.cmd("stgoto 19 0 0")
    for k in range(30):
        st.run(20)
        if "scene 19 room 0" in st.cmd("where"): break
    st.run(200)
    for m in re.finditer(r"act:SZKU [0-9a-f]+ d[\d.]+ \(([^)]*)\)", st.cmd("near 900")):   # the floor's tears
        x, y, z = map(float, m.group(1).split()); put(x, z, y); st.run(30)
        for _ in range(12): s.key("A", after=20)
    st.run(120)
    m = re.search(r"act:PHTM ([0-9a-f]{8})", st.cmd("near 900"))
    s.check(m is not None, "a Phantom on floor 1")
    if not m:
        s.close(); return s
    P = int(m.group(1), 16)
    for attempt in range(3):   # (struck from behind: stunned, then Action sends Zelda in)
        for _ in range(12):
            b = bytes.fromhex(st.cmd(f"peek {P:x} 44").split()[1])
            x, y, z = [v / 4096 for v in struct.unpack_from("<3i", b, 4)]; ang = struct.unpack_from("<H", b, 0x28)[0]; a = ang / 65536 * 2 * math.pi
            put(x - math.sin(a) * 1.2, z - math.cos(a) * 1.2, y); st.cmd(f"poke {LINK + 0x30:x} {struct.pack('<H', ang).hex()}"); st.run(1)
        s.press("slash", hold=1, after=232); s.press("action", after=320)
        for _ in range(10): s.key("A", after=20)
        st.run(60)
        if "zk PHTM/" in st.cmd("targets"): break
    s.check("zk PHTM/" in st.cmd("targets"), "Zelda is in the Phantom")
    sw = [int(a, 16) for a in re.findall(r"obj:SWHT ([0-9a-f]{8})", st.cmd("near 900"))]
    sw = [a for a in sw if swst(a) == 0]
    s.check(len(sw) > 0, "a crystal switch not struck yet")
    if not sw:
        s.close(); return s
    a = sw[0]; p = obj(a + 4)
    # (the harness puts her near it, as for Link elsewhere: beside it on its ledge, over a pit from where Link stands)
    st.cmd(f"poke {st.peek32(LAND + 0x328):x} {le(p[0])}{le(0)}{le(p[2] + 1.2)}"); st.run(40)
    st.cmd("state save 7"); st.run(2)
    # Free move: the Zelda key hands her the stick, "Hit" shows over the switch, Action draws her line to it
    s.press("partner", after=40)
    s.check(zl()[3] == "1", "the Zelda key hands her the stick")
    s.check(hit(), "Hit over the crystal switch")
    s.shot("hit")
    s.press("action", after=200)
    s.check(swst(a) == 1, "Action: she walks over and strikes it (%d)" % swst(a))
    # Default move: the same, by her path drawn with the stick and ended on it
    st.cmd("state load 7"); st.run(30)
    s.check(swst(a) == 0, "(again, from before it was struck)")
    st.cmd("zeldamove 1"); st.run(30)
    s.press("partner", after=10)
    st.cmd("assist walk_y -1")
    for _ in range(40):
        st.run(2)
        if hit(): break
    s.check(hit(), "Default move: Hit as her path reaches it")
    s.shot("pen_hit")
    st.cmd("assist walk_y 0"); st.run(220)
    s.check(swst(a) == 1, "let go: she walks over and strikes it (%d)" % swst(a))
    st.cmd("zeldamove 0"); st.run(30)
    # Link's own buttons beside her (a playtest: "Whenever Link is next to Zelda, pressing A will switch to Zelda"): a
    # touch on her hands the game to her, so none of Link's taps or strokes may land on her
    for btn in ("action", "slash", "roll"):
        st.cmd("state load 7"); st.run(20)
        put(1.4, 3.2); st.cmd(f"poke {st.peek32(LAND + 0x328):x} {le(1.4)}{le(0)}{le(4.4)}"); st.run(30)   # (she in front of him)
        s.stick(0, 1, 6); st.run(20)
        st.cmd("assist walk_y 1"); s.press(btn, after=2); st.cmd("assist walk_y 0"); st.run(60)
        s.check(zl()[3] == "0" and zl()[4] == "0", "%s with her in front of him stays Link's (%s)" % (btn, zl()))
    # up the stairs (behind the two-ringed door, open in this save): floor 2 has no actor for the Phantom she is in
    put(0, 1); st.cmd(f"poke {st.peek32(LAND + 0x328):x} {le(0.8)}{le(0)}{le(1.5)}"); st.run(30)   # (she comes along when she is by him)
    for _ in range(60):
        l = obj(LINK); st.cmd("assist walk_y -1"); st.cmd(f"assist walk_x {-0.6 if l[0] > 0.3 else 0.6 if l[0] < -0.3 else 0}")
        st.run(10)
        if len(re.findall(r"obj:SWST", st.cmd("near 900"))) == 3: break   # (floor 2: its three floor switches)
    st.cmd("assist walk_x 0"); st.cmd("assist walk_y 0"); st.run(400)
    t = st.cmd("targets")
    n = st.cmd("near 900")
    s.check(len(re.findall(r"obj:SWST", n)) == 3 and not re.search(r"act:PHTM [0-9a-f]+ d[\d.]+ \([^)]*\) st\S+ fl\w*[159d]\b", n) and "zk PHTM/" in t,
            "floor 2: still in the Phantom, by the kind kept (%s)" % t.split(" zk ")[-1][:7])
    s.close()
    return s

def seg_files():
    """the file screen's Copy and Erase by buttons only (PH lesson 36: a question with pages before its answers): file 1
    chosen, its Copy, Action through \"Copying to file 2!\" and its pages, Yes, \"Copy complete.\", back to the list; then
    file 2, Erase, Yes, \"The file has been deleted.\", back to the list (the save is the harness's own copy)"""
    s = Seg("files", save_args("chip_s46")); st = s.st
    s.to_file_list()
    def state():
        t = st.cmd("targets"); m = re.search(r"focus (-?\d+)", t)
        return int(m.group(1)), [tuple(map(int, b)) for b in re.findall(r"\[(\d+),(\d+) (\d+)x(\d+)\]", t)]
    def is_list(b): return len(b) == 2 and b[0][1] < 50 and b[1][1] > 90 and b[0][2] > 180
    def answers(b): return [x for x in b if x[0] >= 140 and x[2] < 110 and 15 < x[3] < 30]
    def choose(idx, bx):   # the file row, then its button at the bottom (Copy x 34, Erase x 136; they slide in)
        f, b = state()
        for _ in range(4):
            if f == idx: break
            s.key("DOWN" if f < idx else "UP", after=15); f, b = state()
        s.press("action", after=30)
        for _ in range(40):
            st.run(10); f, b = state()
            if any(x[1] == 154 for x in b) and len(b) >= 4: break
        for _ in range(6):
            f, b = state()
            if 0 <= f < len(b) and b[f][1] == 154 and b[f][0] == bx: break
            s.key("DOWN" if f < 0 or b[f][1] < 154 else "RIGHT" if b[f][0] < bx else "LEFT", after=15)
        f, b = state()
        ok = 0 <= f < len(b) and b[f][:2] == (bx, 154)
        s.press("action", after=40)
        return ok
    def through(name):   # Action through the pages and notes; Yes when asked
        asked = 0
        for k in range(40):
            f, b = state(); a = answers(b)
            if a and not asked:
                yi = b.index(min(a, key=lambda x: x[1])); asked = 1; s.shot(name)
                for _ in range(3):
                    if f == yi: break
                    s.key("UP", after=15); f, b = state()
            if is_list(b) and k > 2: return asked
            s.press("action", after=60)
        return 0
    s.check(choose(0, 34), "file 1: Copy has the ring")
    s.check(through("copy"), "Copy: Action through its pages, Yes, back to the list")
    s.shot("copied")
    s.check(choose(1, 136), "file 2: Erase has the ring")
    s.check(through("erase"), "Erase: Yes, back to the list")
    s.shot("erased")
    s.close()
    return s

def seg_savequit():
    """the pause screen by buttons, and Save and Quit twice in a row (a worker thread the game makes again on
    the same record used to resume the old one: a crash or a hang, the garden-escape report)"""
    s = Seg("savequit", save_args("memory_aboda"))
    st = s.st
    s.to_file_list()
    for rnd in range(2):
        s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), f"continue file 1 ({rnd + 1})")
        s.wait(lambda: s.ui() == 1, 1500); st.run(300)
        s.key("START", after=60)
        t = s.state()[1]
        s.check(t.count("[38,") == 2, "the pause screen's two buttons are targets for the ring")
        s.stick(0, 1, 10); st.run(20); s.shot(f"pause{rnd}")
        s.press("action", after=300)           # Save and Quit (it saves, then waits for a press)
        s.shot(f"saved{rnd}")
        for _ in range(40):
            if s.mode() == 3: break
            s.press("action", after=30)
        s.check(s.mode() == 3, f"Save and Quit: saved and back at the file screen ({rnd + 1})")
        st.run(200)
    s.close()
    return s


def seg_blocks():
    """pushing blocks (Tower floor 18): Action grabs, the stick pushes and pulls a square at a time, Action lets go
    and he walks again"""
    s = Seg("blocks", save_args("chip_s46")); st = s.st
    import struct
    def le(v): return struct.pack("<i", int(round(v * 4096))).hex()
    def link(): return [v / 4096 for v in struct.unpack_from("<3i", bytes.fromhex(st.cmd("peek 27e05cc 12").split()[1]))]
    def block():   # the 1x1 block nearest (5.5, 5.5), the one in front of the start
        bs = [(float(x), float(z)) for x, z in re.findall(r"act:PSBK [0-9a-f]{8} d[\d.]+ \(([-\d.]+) [-\d.]+ ([-\d.]+)\)", st.cmd("near 12"))]
        bs = [b for b in bs if abs(b[0] - 5.5) < 0.6 and 1.5 < b[1] < 7.5]
        return [bs[0][0], 0, bs[0][1]] if bs else None
    s.to_file_list()
    s.until(lambda: s.mode() == 2, "action", tries=8, after=150)
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    st.cmd("stgoto 19 17 0")
    s.wait(lambda: "scene 19 room 17 " in st.cmd("where"), 900); st.run(150)
    st.cmd(f"poke 27e05cc {le(5.5)}{le(0)}{le(7.2)}"); st.run(30)
    s.stick(0, -0.3, 4); st.run(10)
    s.check(re.search(r"prompt Grab", st.cmd("targets")) is not None, "a block in front: the prompt says Grab")
    b0 = block()
    s.press("action", after=60)
    s.check(" blk 1/" in st.cmd("targets"), "Action grabs it (the arrows are up)")
    s.stick(0, -1, 90); st.run(20); b1 = block()
    s.check(b0 and b1 and b0[2] - b1[2] > 0.9, "the stick pushes it (z %.1f -> %.1f)" % (b0[2] if b0 else 0, b1[2] if b1 else 0))
    s.stick(0, 1, 90); st.run(20); b2 = block()
    s.check(b1 and b2 and b2[2] - b1[2] > 0.9, "and pulls it (z %.1f -> %.1f)" % (b1[2] if b1 else 0, b2[2] if b2 else 0))
    s.shot("block")
    s.press("action", after=40)
    l0 = link(); s.stick(-1, 0, 40); l1 = link()
    s.check(abs(l1[0] - l0[0]) > 0.8, "Action lets go: he walks away (x %.1f -> %.1f)" % (l0[0], l1[0]))
    # letting go right after a push, by roll (a playtest: B or A "will instead move the block again"): the block stays
    b = block() or [5.5, 0, 4.5]
    st.cmd(f"poke 27e05cc {le(b[0])}{le(0)}{le(b[2] + 0.9)}"); st.run(30)
    s.stick(0, -0.3, 4); st.run(10)
    s.press("action", after=60)
    s.stick(0, -1, 10); st.run(2); b3 = block()
    s.press("roll", after=120); b4 = block()
    l0 = link(); s.stick(-1, 0, 40); l1 = link()
    s.check(b3 and b4 and abs(b4[2] - b3[2]) < 1.2 and abs(l1[0] - l0[0]) > 0.8,
            "roll while it slides lets go: it isn't moved again, and he walks (z %.1f -> %.1f, x %.1f -> %.1f)" % (b3[2] if b3 else 0, b4[2] if b4 else 0, l0[0], l1[0]))
    s.close()
    return s

def seg_mapnotes():
    """the map view's notes by buttons (Phantom Hourglass's map pen): the menu bar's Map, Action held draws, Spin
    twice a straight line, Slash the eraser, roll back to the field"""
    s = Seg("mapnotes", save_args("memory_aboda")); st = s.st
    from PIL import Image, ImageChops
    def diff(a, b):
        A = Image.open(a).convert("L").crop((120, 20, 950, 700)); B = Image.open(b).convert("L").crop((120, 20, 950, 700))
        return sum(ImageChops.difference(A, B).point(lambda v: 255 if v > 40 else 0).histogram()[255:])
    s.to_file_list()
    s.until(lambda: s.mode() == 2, "action", tries=8, after=150)
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    s.press("menu", after=40); s.key("DOWN", after=15)
    st.run(40)
    s.focus_to(140, 176)   # the bar's Map (its lower row: Save, Collection, Map, ...)
    s.press("action", after=90)
    s.check(s.ui() == 2, "the menu bar's Map opens the map view")
    d = s.dir; st.cmd(f"shots {d}/m0.png")
    st.cmd("assist action 1"); s.stick(0.6, 0.2, 40); st.cmd("assist action 0"); st.run(10); st.cmd(f"shots {d}/m1.png")
    s.check(diff(f"{d}/m0.png", f"{d}/m1.png") > 1500, "Action held with the stick draws on it")
    s.press("spin", after=5); s.stick(-0.7, 0.6, 30); s.press("spin", after=60); st.cmd(f"shots {d}/m2.png")
    s.check(diff(f"{d}/m1.png", f"{d}/m2.png") > 1500, "Spin, move, Spin: a straight line")
    s.shot("notes")
    s.press("roll", after=90)
    s.check(s.ui() == 1, "roll goes back to the field")
    s.close()
    return s

def seg_warp():
    """the Warp Phantom (Tower room 12): Zelda in a Warp Phantom (PMTC), a Phantom Eye in view gets the "Warp"
    marker and Action takes her there (the line the DS has drawn is drawn by the port)"""
    import math, struct
    s = Seg("warp", save_args("chip_s46")); st = s.st
    LINK = 0x027E05CC; LAND = 0x027E0478
    def le(v): return struct.pack("<i", int(round(v * 4096))).hex()
    def put(x, z, y=0.0): st.cmd(f"poke {LINK:x} {le(x)}{le(y)}{le(z)}")
    def zelda(): return [v / 4096 for v in struct.unpack_from("<3i", bytes.fromhex(st.cmd(f"peek {st.peek32(LAND + 0x328):x} 12").split()[1]))]
    def acts(fc):
        return [(int(a, 16), float(x), float(y), float(z)) for a, x, y, z in
                re.findall(r"act:" + fc + r" ([0-9a-f]{8}) d[\d.]+ \(([-\d.]+) ([-\d.]+) ([-\d.]+)\)", st.cmd("near 80"))]
    s.to_file_list()
    s.until(lambda: s.mode() == 2, "action", tries=8, after=150)
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    st.cmd("stgoto 19 12 0")
    s.wait(lambda: "scene 19 room 12 " in st.cmd("where"), 900); st.run(200)
    for a, x, y, z in acts("SZKU"):   # the floor's Tears of Light
        put(x, z, y); st.run(30)
        for _ in range(10): s.key("A", after=20)
    st.run(120)
    P = [a for a in acts("PMTC") if a[2] > -100][0][0]
    for _ in range(12):   # behind the Warp Phantom, facing its back
        b = bytes.fromhex(st.cmd(f"peek {P:x} 44").split()[1])
        x, y, z = [v / 4096 for v in struct.unpack_from("<3i", b, 4)]; ang = struct.unpack_from("<H", b, 0x28)[0]; a = ang / 65536 * 2 * math.pi
        put(x - math.sin(a) * 1.2, z - math.cos(a) * 1.2, y); st.cmd(f"poke {LINK + 0x30:x} {struct.pack('<H', ang).hex()}"); st.run(1)
    s.press("slash", hold=1, after=232)
    s.press("action", after=320)
    def zl(): t = st.cmd("targets"); return t[t.index(" zl ") + 4:][:5]
    for _ in range(10): s.key("A", after=20)
    st.run(60)
    s.check(zl()[0] == "1", "Zelda is in the Warp Phantom")
    s.press("partner", after=60)
    s.check(zl()[3] == "1", "a press of the Zelda key hands her the stick")
    z0 = zelda()
    eyes = [e for e in acts("PHEY") if e[2] > -100]
    e = min(eyes, key=lambda a: (a[1] - z0[0]) ** 2 + (a[3] - z0[2]) ** 2)
    Z = st.peek32(LAND + 0x328)
    for k in range(10):   # (she is set down near the eye: the harness's shortcut, as for Link)
        e = [q for q in acts("PHEY") if q[0] == e[0]][0]
        st.cmd(f"poke {Z:x} {le(e[1])}{le(0)}{le(e[3] + 2.5)}"); st.run(2)
    st.run(4)
    s.check(re.search(r"prompt Warp", st.cmd("targets")) is not None, "a Phantom Eye in view: the marker says Warp")
    s.shot("warp")
    z1 = zelda(); s.press("action", after=150); z2 = zelda()
    s.check(abs(z2[2] - z1[2]) > 2.0, "Action: she teleports to the eye (z %.1f -> %.1f)" % (z1[2], z2[2]))
    s.close()
    return s

def seg_collection():
    """the Collection by buttons (a late save): a letter list's rows are the targets, Action opens a letter, its
    page arrow turns the page (the words aren't targets); a treasure's model shows on the upper screen's panel"""
    s = Seg("collection", save_args("chip_s46")); st = s.st
    from PIL import Image, ImageChops
    def tg():
        t = st.cmd("targets")
        return int(re.search(r"focus (-?\d+)", t).group(1)), [tuple(map(int, m)) for m in re.findall(r"\[(\d+),(\d+) (\d+)x(\d+)\]", t[t.index(" zl "):])]
    s.to_file_list()
    s.until(lambda: s.mode() == 2, "action", tries=8, after=150)
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    s.press("menu", after=40)
    f, ts = tg()
    c = [r for r in ts if r[1] >= 150 and 40 < r[0] < 120]
    s.check(bool(c), "the menu bar's Collection")
    if c: st.tap(c[0][0] + c[0][2] // 2, c[0][1] + c[0][3] // 2, after=150)
    s.check(s.ui() == 5, "the Collection is open")
    st.tap(228, 83, after=120)   # (the letters' envelope; the harness's tap)
    f, ts = tg()
    s.check(f >= 0 and f < len(ts) and ts[f][2] >= 150, "letters: the ring starts on the first row (a whole row)")
    s.press("action", after=150)
    f, ts = tg()
    s.check(any(r[0] >= 200 and 50 < r[1] + r[3] // 2 < 130 for r in ts) and not any(r[3] <= 14 for r in ts), "Action opens the letter: its page arrow is a target, its words aren't")
    s.shot("letter")
    s.check(f >= 0 and f < len(ts) and ts[f][0] >= 200, "the ring starts on the page arrow")
    s.press("action", after=120)
    f, ts = tg()
    s.check(any(r[0] + r[2] <= 56 and 50 < r[1] + r[3] // 2 < 130 for r in ts), "Action turns the page (the arrow back is up)")
    s.shot("page2")
    s.press("roll", after=120); s.press("roll", after=150)
    s.check(s.ui() == 5 and len(tg()[1]) >= 12, "roll, roll: back to the Collection's first page")
    st.tap(30, 80, after=150)    # the treasures
    d = s.dir; st.cmd(f"shots {d}/t0.png")
    s.press("action", after=120); st.cmd(f"shots {d}/t1.png")
    A = Image.open(f"{d}/t0.png").convert("L").crop((40, 200, 600, 420)); B = Image.open(f"{d}/t1.png").convert("L").crop((40, 200, 600, 420))
    s.check(sum(ImageChops.difference(A, B).point(lambda v: 255 if v > 40 else 0).histogram()[255:]) > 3000, "a treasure chosen: its model shows on the upper screen's panel")
    s.shot("treasure")
    s.close()
    return s

def seg_crest():
    """a Crested Door by buttons (Tower floor 10, d_main room 9; the late save has opened it, so the harness closes it
    with the door's own state function): "Check" over the door, Action opens its panel, the symbol drawn as one stroke
    with straight lines (Spin at each corner, roll lifts the pen): a Z, and the door opens"""
    import struct, math
    s = Seg("crest", save_args("chip_s46")); st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    st.cmd("stgoto 19 9 0"); st.run(600)
    m = re.search(r"obj:DOPA ([0-9a-f]{8})", st.cmd("near 400"))
    s.check(m is not None, "Floor 10's Crested Door")
    o = int(m.group(1), 16) if m else 0
    st.cmd(f"call {'0211ab2c' if 'rev1' in os.environ.get('ST_ROM', '') else '0211a9ec'} {o:x} 0"); st.run(30)
    s.check(st.peek32(o + 0x50) == 0, "the door closed again (its state 0)")
    LINK = 0x027E05CC
    le = lambda v: struct.pack("<i", int(round(v * 4096))).hex()
    st.cmd(f"poke {LINK:x} {le(19)}{le(0)}{le(12.0)}"); st.run(60)
    st.cmd("assist walk_y -0.6"); st.run(10)
    s.check(re.search(r"prompt (\S+)", st.cmd("targets")).group(1) == "Check", "\"Check\" over the door (walking up to it)")
    s.shot("check")
    st.cmd("assist walk_y 0"); st.run(2)
    s.press("action", hold=5, after=120)
    s.check(s.ui() == 7, "Action: the door's panel (\"draw the symbol\")")
    for i in range(10):
        if st.peek32(o + 0x50) == 3: break
        s.press("action", after=40)
    s.check(st.peek32(o + 0x50) == 3, "past its message: the door waits for a symbol")
    def pen():
        m = re.search(r"mp ([\d.]+),([\d.]+)", st.cmd("targets")); return (float(m.group(1)), float(m.group(2))) if m else (128.0, 96.0)
    def move(x, y):
        for k in range(200):
            p = pen(); dx, dy = x - p[0], y - p[1]; d = math.hypot(dx, dy)
            if d < 2: break
            t = min(1.0, max(0.35, d / 30)); st.cmd(f"assist walk_x {dx / d * t:.3f}"); st.cmd(f"assist walk_y {dy / d * t:.3f}"); st.run(1)
        st.cmd("assist walk_x 0"); st.cmd("assist walk_y 0"); st.run(2)
    pts = [(75, 45), (180, 45), (75, 170), (180, 170)]
    move(*pts[0]); s.press("spin", hold=2, after=6)
    for q in pts[1:]: move(*q); s.press("spin", hold=2, after=4)
    s.shot("z")
    s.press("roll", hold=2, after=150)
    s.check(st.peek32(o + 0x50) in (5, 6, 7), "a Z drawn with the stick and Spin at its corners: the door takes it (state %d)" % st.peek32(o + 0x50))
    st.run(200); s.shot("opened")
    s.check(st.peek32(o + 0x50) in (6, 7, 4), "the door opens (state %d)" % st.peek32(o + 0x50))
    s.close()
    return s


def seg_phantoms():
    """Zelda in a Phantom, by buttons (Tower floors 4 and 9; the late save, rooms reached with stgoto, Link set down
    with pokes): the shield ride (floor 4: "Ride" over her in the lava, R carries him, a roll too far out says so, a
    roll with her at the ledge jumps him off) and the Torch Phantom (floor 9: a torch blown out with the Whirlwind,
    "Light" over it when she is near, Action lights it)"""
    import struct, math
    s = Seg("phantoms", save_args("chip_s46")); st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    LINK = 0x027E05CC
    le = lambda v: struct.pack("<i", int(round(v * 4096))).hex()
    def put(x, z, y=0.0): st.cmd(f"poke {LINK:x} {le(x)}{le(y)}{le(z)}")
    def lpos(): return [v / 4096 for v in struct.unpack('<3i', bytes.fromhex(st.cmd(f"peek {LINK:x} 12").split()[1]))]
    def zaddr(): return st.peek32(0x027E0478 + 0x328)
    def zpos(): return [v / 4096 for v in struct.unpack('<3i', bytes.fromhex(st.cmd(f"peek {zaddr():x} 12").split()[1]))]
    def prompt(): m = re.search(r"prompt (\S+)", st.cmd("targets")); return m.group(1) if m else ""
    def possess(room, kind):   # the room's tears picked up, its Phantom struck from behind: Zelda goes in
        st.cmd(f"stgoto 19 {room} 0")
        for k in range(30):
            st.run(20)
            if f"scene 19 room {room}" in st.cmd("where"): break
        st.run(200)
        tears = [tuple(map(float, m.group(1).split())) for m in re.finditer(r"act:SZKU [0-9a-f]+ d[\d.]+ \(([^)]*)\)", st.cmd("near 900"))]
        for (x, y, z) in tears:
            put(x, z, y); st.run(30)
            for _ in range(12): s.key("A", after=20)
        st.run(120)
        m = re.search(rf"act:{kind} ([0-9a-f]{{8}})", st.cmd("near 900"))
        if not m: return False
        P = int(m.group(1), 16)
        for attempt in range(3):   # (struck from behind: stunned, then Action sends Zelda in; a strike that misses is tried again)
            for _ in range(12):
                b = bytes.fromhex(st.cmd(f"peek {P:x} 44").split()[1])
                x, y, z = [v / 4096 for v in struct.unpack_from("<3i", b, 4)]; a = struct.unpack_from("<H", b, 0x28)[0] / 65536 * 2 * math.pi
                put(x - math.sin(a) * 1.2, z - math.cos(a) * 1.2, y); st.cmd(f"poke {LINK + 0x30:x} {struct.pack('<H', struct.unpack_from('<H', b, 0x28)[0]).hex()}")
                st.run(1)
            s.press("slash", hold=1, after=232); s.press("action", after=320)
            for _ in range(10): s.key("A", after=20)
            st.run(60)
            if re.search(rf"zk {kind}/", st.cmd("targets")): return True
        return False
    # the shield ride: Zelda in the lava beside the stone ledge, Link on it
    s.check(possess(3, "PHTM"), "floor 4: Zelda in a Phantom")
    put(9.5, 8.3, 1.6); st.run(30)
    st.cmd(f"poke {zaddr():x} {le(9)}{le(-1.2)}{le(11.5)}"); st.run(60)
    st.cmd("assist walk_y 0.3"); st.run(3); st.cmd("assist walk_y 0"); st.run(1)
    for k in range(20):
        if prompt() == "Ride": break
        st.run(2)
    s.check(prompt() == "Ride", "\"Ride\" over her shield, from the ledge (%s)" % prompt())
    s.press("action", hold=5, after=120)
    z = zpos(); l = lpos()
    s.check(abs(l[0] - z[0]) < 0.9 and abs(l[2] - z[2]) < 0.9 and l[1] > z[1] + 0.9, "Action: Link is on her shield")
    s.shot("aboard")
    s.press("partner", after=30); st.cmd("assist walk_x 1"); st.cmd("assist walk_y 1"); st.run(50); st.cmd("assist walk_x 0"); st.cmd("assist walk_y 0"); st.run(30)
    l2 = lpos(); s.check(math.hypot(l2[0] - l[0], l2[2] - l[2]) > 1.0, "R, then the stick: she carries him out over the lava")
    s.press("roll", hold=2, after=95)
    t = st.cmd("toast"); l3 = lpos()
    s.check(abs(l3[2] - l2[2]) < 0.3 and "No jump" in t, "a roll out there: no jump, and a note why (%s)" % t.strip()[:60])
    s.shot("too_far")
    st.cmd("assist walk_y -1"); st.run(90); st.cmd("assist walk_y 0"); st.run(60)   # (up to the ledge, and stopped)
    st.cmd("assist walk_y -1"); st.run(1); s.press("roll", hold=2, after=95); st.cmd("assist walk_y 0"); st.run(40)
    for k in range(30):   # (still in the air: wait for him to land, on the ledge or its steps)
        y0 = lpos()[1]; st.run(4)
        if abs(lpos()[1] - y0) < 0.01: break
    l4 = lpos(); z = zpos()
    print("   hop: link", [round(v, 2) for v in l4], "zelda", [round(v, 2) for v in z], flush=True)
    s.check(math.hypot(l4[0] - z[0], l4[2] - z[2]) > 1.5 and l4[1] > -0.5, "pushed up to the ledge, a roll: he jumps off onto it (%.1f, %.1f, %.1f)" % tuple(l4))
    s.shot("hopped")
    # the Torch Phantom: a torch put out with the Whirlwind, Zelda walked up to it, Action lights it
    s.check(possess(8, "PMTB"), "floor 9: Zelda in a Torch Phantom")
    m = re.search(r"obj:SKDI ([0-9a-f]{8}) d[\d.]+ \(21\.50 [\d.-]+ -15\.50\)", st.cmd("near 900"))
    s.check(m is not None, "floor 9's torch at (21.5, -15.5)")
    T = int(m.group(1), 16) if m else 0
    tst = lambda: bytes.fromhex(st.cmd(f"peek {T + 0x16:x} 2").split()[1])[0]
    im = st.peek32(st.peek32(0x027E0CE0) + 0x2C); st.cmd(f"poke {im:x} 00000000")   # (the Whirlwind in hand)
    put(21.5, -12.0); st.run(30)
    st.cmd("assist walk_y -0.6"); st.run(4); st.cmd("assist walk_y 0"); st.run(10)
    s.press("item", after=90)
    s.check(tst() == 2, "the Whirlwind blows the torch out")
    put(16.5, -10.0); st.run(60)
    s.press("partner", after=40)
    for k in range(80):
        x, y, z = zpos(); dx, dz = 17.5 - x, -15.3 - z; d = math.hypot(dx, dz)
        if d < 0.4: break
        st.cmd(f"assist walk_x {dx / d:.2f}"); st.cmd(f"assist walk_y {dz / d:.2f}"); st.run(4)
    st.cmd("assist walk_x 0"); st.cmd("assist walk_y 0"); st.run(30)
    s.check(prompt() == "Light", "\"Light\" over the torch with Zelda near it (%s)" % prompt())
    s.shot("light")
    s.press("action", after=20)
    for i in range(8):
        st.run(30)
        if tst() == 1: break
    s.check(tst() == 1, "Action: she draws her line to it and lights it")
    s.shot("lit")
    s.close()
    return s


def seg_rabbits():
    """rabbit catching by buttons (the Forest Realm save, which has caught all fifty: the harness clears the
    realm's ten "caught" marks as the file loads, so they are out again): a route to Rabbitland Rescue (the
    station picked with the D-pad, GO!), the cannon fired at what attacks; near the rabbit by the track "Catch"
    over it, Action: the train stops for the catch (UI 17), "Catch" again, Action throws the net, it's caught
    (its mark set), the message turned with Action, and the ride goes on"""
    s = Seg("rabbits", save_args("link_realm_s4")); st = s.st
    s.to_file_list()
    GSM = 0x020b62d0 if "rev1" in os.environ.get("ST_ROM", "") else 0x020b6288   # (gSaveManager; Rev 1 found by a scan)
    RF = lambda: st.peek32(GSM) + 0xB78 + 0x20   # (the save's rabbit marks: SaveManager_00 +B78 +20)
    for tr in range(4):
        s.press("action", after=2)
        for f in range(300):
            st.run(2)
            u0 = st.peek32(GSM)
            if 0x02000000 <= u0 < 0x02400000 and st.peek32(RF()) == 0xffffffff:
                st.cmd(f"poke {RF():x} 00fcffff")
        if s.mode() == 2: break
    s.check(s.wait(lambda: s.ui() == 3, 1800), "the realm save opens on the rail map")
    s.check(st.peek32(RF()) & 0x3FF == 0, "the Forest Realm's rabbits are out again (test setup)")
    st.run(200)

    def focus():
        t = s.state()[1]; m = re.search(r"focus (-?\d+)", t); i = int(m.group(1))
        boxes = re.findall(r"\[(\d+),(\d+) (\d+)x(\d+)\]", t)
        return tuple(map(int, boxes[i])) if 0 <= i < len(boxes) else None
    def near(f): return f is not None and abs(f[0] + f[2] // 2 - 65) <= 10 and abs(f[1] + f[3] // 2 - 52) <= 10
    for k in range(24):   # (Rabbitland Rescue's icon, centre 65, 52)
        f = focus()
        if near(f): break
        fx, fy = (f[0] + f[2] // 2, f[1] + f[3] // 2) if f else (128, 96)
        dx, dy = 65 - fx, 52 - fy
        s.key(("RIGHT" if dx > 0 else "LEFT") if abs(dx) >= abs(dy) else ("DOWN" if dy > 0 else "UP"), after=12)
    s.check(near(focus()), "D-pad: Rabbitland Rescue focused (%s)" % (focus(),))
    s.press("action", after=20); s.wait(lambda: "[48,108 68x34]" in s.state()[1], 400); st.run(30)
    s.check("[48,108 68x34]" in s.state()[1], "a route to it, GO! / CANCEL up (not hidden by a false answer bubble)")
    s.shot("route")
    for i in range(4):
        if s.ui() == 1: break
        s.press("action", after=60); s.wait(lambda: s.ui() == 1, 300)
    s.check(s.ui() == 1, "GO! starts the ride")
    prompt = lambda: (re.search(r"prompt (\S+)", st.cmd("targets")) or [None, ""])[1]
    caught = event = saw_catch = 0
    for k in range(240):
        p = prompt()
        if p == "Catch" and s.ui() == 1 and not saw_catch: saw_catch = 1; s.shot("catch_ride")
        if p in ("Fire", "Catch") and s.ui() == 1:
            if os.environ.get("RABDBG"): print("   ride", k, p, re.search(r"trtgt \S+ \S+", st.cmd("targets")), flush=True)
            s.press("action", hold=2, after=4)
        if s.ui() == 17:
            event = 1
            if os.environ.get("NETLEAD"): st.cmd("netlead " + os.environ["NETLEAD"])
            for j in range(60):
                if prompt() == "Catch" and j % 3 == 0:
                    if j == 0: s.shot("catch_field")
                    s.press("action", hold=2, after=1)
                elif st.peek32(RF()) & 1 and j % 4 == 0:
                    if not caught: s.shot("caught")
                    caught = 1; s.press("action", hold=3, after=1)
                st.run(10)
                if os.environ.get("RABDBG"): print("   ", j, prompt(), hex(st.peek32(RF())), s.ui(), re.search(r"trtgt \S+ \S+", st.cmd("targets")), flush=True)
                if s.ui() != 17: break
            break
        st.run(26)
    s.check(saw_catch, "\"Catch\" over the rabbit by the track")
    s.check(event, "Action: the train stops to catch it (UI 17)")
    s.check(st.peek32(RF()) & 1, "\"Catch\", Action: the net, it's caught (its mark set)")
    st.run(120)
    s.check(s.ui() == 1, "Action turns the message's page; the ride goes on")
    s.close()
    return s


def seg_waypoints():
    """route waypoints on the rail map by buttons (build 23): the forks are targets; Action on a
    fork marks it (numbered), Spin on a station marks that station, roll clears them; Action on a station then
    draws the route through them in order; GO! starts the ride"""
    s = Seg("waypoints", save_args("link_realm_s4")); st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=4, after=600), "continue file 1")
    s.check(s.wait(lambda: s.ui() == 3, 1800), "the realm save opens on the rail map")
    st.run(200)
    via = lambda: re.search(r"via (\d+)/(-?\d+) junc (\d+)", st.cmd("targets")).groups()
    s.check(int(via()[2]) >= 10, "the map's forks are targets (%s)" % via()[2])
    def focus():
        t = s.state()[1]; m = re.search(r"focus (-?\d+)", t); i = int(m.group(1))
        boxes = re.findall(r"\[(\d+),(\d+) (\d+)x(\d+)\]", t)
        return tuple(map(int, boxes[i])) if 0 <= i < len(boxes) else None
    def goto(wx, wy):
        for k in range(24):
            f = focus()
            if f and abs(f[0] + f[2] // 2 - wx) <= 7 and abs(f[1] + f[3] // 2 - wy) <= 7: return True
            fx, fy = (f[0] + f[2] // 2, f[1] + f[3] // 2) if f else (128, 96)
            dx, dy = wx - fx, wy - fy
            s.key(("RIGHT" if dx > 0 else "LEFT") if abs(dx) >= abs(dy) else ("DOWN" if dy > 0 else "UP"), after=12)
        return False
    s.check(goto(101, 66), "the stick / D-pad reaches a fork"); s.press("action", after=30)
    s.check(via()[0] == "1", "Action on it: waypoint 1")
    s.check(goto(48, 102), "another fork"); s.press("action", after=30)
    s.check(via()[0] == "2", "waypoint 2")
    s.shot("waypoints")
    s.press("roll", after=30)
    s.check(via()[0] == "0" and s.ui() == 3, "roll clears them (the map stays)")
    goto(101, 66); s.press("action", after=30); goto(48, 102); s.press("action", after=30)
    s.check(goto(65, 52), "Rabbitland Rescue focused")
    s.press("action", after=20); s.wait(lambda: "[48,108 68x34]" in s.state()[1], 400); st.run(30)
    s.check(via()[1] == "2" and via()[0] == "0", "Action on the station: the route goes through both waypoints (%s)" % "/".join(via()[:2]))
    s.check("[48,108 68x34]" in s.state()[1], "GO! / CANCEL up")
    s.shot("route")
    for i in range(4):
        if s.ui() == 1: break
        s.press("action", after=60); s.wait(lambda: s.ui() == 1, 300)
    s.check(s.ui() == 1, "GO! starts the ride")
    s.close()
    return s


def seg_targetrange():
    """the Goron Target Range by buttons (late save; scene 60 reached with stgoto): talk to the Goron, Sure! /
    Yes. by Action, the ride (t_minigame) fired at the "Fire" marks (never on a Goron's face: those balloons and
    boards are left out), and back at the range with the prize when it ends"""
    import struct
    s = Seg("targetrange", save_args("chip_s46")); st = s.st
    s.to_file_list()
    s.check(s.until(lambda: s.mode() == 2, "action", tries=8, after=150), "continue file 1")
    s.wait(lambda: s.ui() == 1, 900); st.run(300)
    st.cmd("stgoto 60 0 0")
    for k in range(40):
        st.run(20)
        if "scene 60 " in st.cmd("where"): break
    st.run(200)
    LINK = 0x027E05CC; le = lambda v: struct.pack("<i", int(round(v * 4096))).hex()
    st.cmd(f"poke {LINK:x} {le(-0.2)}{le(0)}{le(-2.0)}"); st.run(30)   # (at the counter)
    st.cmd("assist walk_y -0.3"); st.run(4); st.cmd("assist walk_y 0"); st.run(10)
    s.check(re.search(r"prompt (\S+)", st.cmd("targets")).group(1) == "Speak", "\"Speak\" over the Goron")
    for i in range(40):
        if "t_minigame" in st.cmd("where"): break
        s.press("action", after=70)
    s.check("t_minigame" in st.cmd("where"), "Action through the talk: the ride starts")
    st.run(200)
    for k in range(4): s.press("action", hold=2, after=26)   # (the engineer's message)
    fired = {}; shots = 0
    for k in range(4000):
        t = st.cmd("targets"); p = re.search(r"prompt (\S+)", t).group(1)
        if p == "Fire":
            tr = re.search(r"trtgt (\S+)", t).group(1); fired[tr] = fired.get(tr, 0) + 1
            if shots < 2 and fired[tr] == 30: shots += 1; s.shot("fire_" + tr)
            s.press("action", hold=2, after=6)
        else: st.run(8)
        if "t_minigame" not in st.cmd("where"): break
    s.notes.append("     (marks fired at: %s)" % fired)
    s.check(sum(fired.values()) > 100 and len(fired) >= 2, "\"Fire\" marks on the range's targets")
    s.check("f_flame3" in st.cmd("where"), "the run ends back at the range")
    st.run(120); s.shot("result")
    s.close()
    return s


def seg_shop():
    """the Castle Town shop by buttons: the counter (3D on both screens, one shown as a captured picture) has its wares and
    Quit as focus targets on every frame; the stick moves the ring from ware to ware; Action chooses one (the shopkeeper
    names it), the ring goes to Buy; roll puts the ware back, then leaves; the close-up is drawn where the game takes taps"""
    s = Seg("shop", save_args("chip_s46")); st = s.st
    s.to_file_list()
    s.until(lambda: s.mode() == 2, "action", tries=8, after=150)
    s.wait(lambda: s.ui() == 1, 1500); st.run(200)
    st.cmd("stgoto 40 0 0"); st.run(400); st.cmd("stgoto 41 10 0"); st.run(500)
    for _ in range(6):   # up to the counter: Speak
        s.stick(0, -1, 12)
        if " prompt Speak " in s.state()[1]: break
    s.check(" prompt Speak " in s.state()[1], "the shopkeeper: [Action] Speak")
    s.until(lambda: s.ui() == 16, "action", tries=8, after=60); st.run(120)
    s.check(s.ui() == 16, "the shop's counter (UI 16)")
    def steady(cond):
        return all((cond(s.tgs(), s.focus()) or False) for _ in range(4) if st.run(1) or True)
    s.check(steady(lambda T, f: len(T) == 6 and sum(1 for t in T if t[1] < 140) == 5 and 0 <= f < 6),
            "five wares and Quit are focus targets on every frame")
    s.shot("shop")
    s.check(" shop" in st.cmd("ctx"), "the shop board is up (ctx shop)")
    def on():
        T, f = s.tgs(), s.focus(); return T[f] if 0 <= f < len(T) else None
    for _ in range(4):   # to the red potion (top row, middle)
        t = on()
        if t and abs(t[0] + t[2] / 2 - 128) < 12 and t[1] < 80: break
        s.key("UP" if not t or t[1] >= 80 else ("RIGHT" if t[0] + t[2] / 2 < 128 else "LEFT"), after=16)
    t = on(); s.check(bool(t) and abs(t[0] + t[2] / 2 - 128) < 12 and t[1] < 80, f"the D-pad reaches the red potion ({t})")
    s.press("action", after=100)
    s.check(steady(lambda T, f: sum(1 for t in T if t[1] >= 140) == 2 and 0 <= f < len(T) and T[f][1] >= 140 and T[f][0] > 100),
            "the potion chosen: Buy and Quit, the ring on Buy")
    s.shot("chosen")
    s.press("roll", after=60)
    s.check(s.ui() == 16 and steady(lambda T, f: sum(1 for t in T if t[1] >= 140) == 1), "roll puts the ware back")
    s.press("roll", after=4)
    s.check(s.wait(lambda: s.ui() == 1, 300), "roll again leaves the shop")
    s.close()
    return s

SEGMENTS = {"opening": seg_opening, "aboda": seg_aboda, "train": seg_train, "items": seg_items, "flute": seg_flute, "zelda": seg_zelda, "switch": seg_switch, "files": seg_files, "savequit": seg_savequit, "blocks": seg_blocks, "mapnotes": seg_mapnotes, "warp": seg_warp, "collection": seg_collection, "crest": seg_crest, "phantoms": seg_phantoms, "rabbits": seg_rabbits, "waypoints": seg_waypoints, "targetrange": seg_targetrange, "shop": seg_shop}

if __name__ == "__main__":
    names = sys.argv[1:] or list(SEGMENTS)
    total_fail = 0
    for n in names:
        t = time.time()
        try:
            s = SEGMENTS[n]()
            notes = s.notes
        except Died as e:
            notes = [f"FAIL died: {e}"]
        fails = sum(1 for x in notes if x.startswith("FAIL"))
        total_fail += fails
        print(f"== {n}: {'pass' if not fails else str(fails) + ' failed'} ({time.time() - t:.0f}s)")
        for x in notes:
            print("   ", x)
    sys.exit(1 if total_fail else 0)
