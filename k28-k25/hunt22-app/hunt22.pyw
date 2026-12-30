"""Hunt 22: a window around engine(.exe) that searches for a special 2-colouring of K_22.

Standard library only, Python 3.8+.   hunt22.pyw          the real search (22 points)
                                      hunt22.pyw --n 21   quick self-test (already known)
"""
import argparse
import json
import math
import os
import queue
import secrets
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox

import checker

HERE = os.path.dirname(os.path.abspath(__file__))
WINDOWS = os.name == "nt"
ENGINE = os.path.join(HERE, "engine.exe" if WINDOWS else "engine")
RED_MAX, BLUE_MAX = 7, 4          # most common neighbours a pair may have
SAVE_EVERY = 30                   # seconds
BG, CARD, INK, MUTED = "#f4f5f7", "#ffffff", "#1c2330", "#5d6675"
RED, BLUE, BAD, GREEN = "#e08a8a", "#8fb2e8", "#f5a300", "#1d7f4b"


# ---------- colouring helpers ----------
def edge_list(n):
    return [(i, j) for j in range(1, n) for i in range(j)]


def matrix(edges, n):
    rows = [["-"] * n for _ in range(n)]
    for (i, j), ch in zip(edge_list(n), edges):
        rows[i][j] = rows[j][i] = ch
    return ["".join(r) for r in rows]


def broken_pairs(edges, n):
    """Return (score, list of pairs with too many common neighbours)."""
    rows, score, bad = matrix(edges, n), 0, []
    for i, j in edge_list(n):
        over = 0
        for ch, most in (("0", RED_MAX), ("1", BLUE_MAX)):
            e = sum(1 for a, b in zip(rows[i], rows[j]) if a == b == ch) - most
            if e > 0:
                over += e * (e + 1) // 2
        if over:
            score += over
            bad.append((i, j))
    return score, bad


def good_edges(edges, n):
    return isinstance(edges, str) and len(edges) == n * (n - 1) // 2 and set(edges) <= {"0", "1"}


# ---------- small utilities ----------
def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def nice_time(s):
    s = int(s)
    d, h, m = s // 86400, s // 3600 % 24, s // 60 % 60
    if d:
        return "%d d %d h %d min" % (d, h, m)
    if h:
        return "%d h %d min" % (h, m)
    return "%d min %d s" % (m, s % 60)


def nice_count(x):
    for size, name in ((1e15, "quadrillion"), (1e12, "trillion"), (1e9, "billion"), (1e6, "million")):
        if x >= size:
            return "%.2f %s" % (x / size, name)
    return "{:,}".format(int(x))


def keep_awake(on):
    """Stop Windows from going to sleep while searching (the screen may still turn off)."""
    if not WINDOWS:
        return
    try:
        import ctypes
        fn = ctypes.windll.kernel32.SetThreadExecutionState
        fn.argtypes, fn.restype = [ctypes.c_uint], ctypes.c_uint
        fn(0x80000001 if on else 0x80000000)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    except Exception:
        pass


def take_lock(path):
    """Return an open, locked file, or None if another copy of the app holds it."""
    f = open(path, "a+")
    try:
        if WINDOWS:
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        f.close()
        return None


# ---------- one engine process ----------
class Worker:
    def __init__(self, n, inbox):
        flags = 0
        if WINDOWS:   # no console window, and stay out of the way of other programs
            flags = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
        self.proc = subprocess.Popen(
            [ENGINE, str(n), str(RED_MAX), str(BLUE_MAX), str(secrets.randbits(63))],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, bufsize=1, cwd=HERE, creationflags=flags)
        self.steps = 0
        self.stop_time = None     # set once we have asked it to stop
        self.finished = False     # it said goodbye properly
        self.inbox = inbox
        self.thread = threading.Thread(target=self._read, daemon=True)
        self.thread.start()

    def _read(self):
        try:
            for line in self.proc.stdout:
                try:
                    msg = json.loads(line)
                except ValueError:
                    continue
                if isinstance(msg, dict):
                    self.inbox.put((self, msg))
        except (OSError, ValueError):
            pass
        self.proc.wait()
        self.inbox.put((self, {"type": "exit"}))

    def stop(self):
        if self.stop_time is None:
            self.stop_time = time.monotonic()
            try:
                self.proc.stdin.write("stop\n")
                self.proc.stdin.close()
            except (OSError, ValueError):
                pass

    def kill(self):
        try:
            self.proc.kill()
        except OSError:
            pass


# ---------- the window ----------
class App:
    def __init__(self, root, n):
        self.root, self.n, self.test = root, n, n != 22
        self.save_path = os.path.join(HERE, "progress_%d.json" % n)
        self.found_path = os.path.join(HERE, "FOUND_%d.txt" % n)
        self.inbox, self.workers = queue.Queue(), []
        self.running = self.closing = False
        self.total_secs, self.total_steps, self.restarts_failed = 0.0, 0, 0
        self.best, self.best_edges, self.cores = None, None, 3
        self.speed_log, self.last_tick, self.last_save = [], time.monotonic(), time.monotonic()
        note = self.load()
        self.build()
        self.say(note or "Ready. Press Start.")
        self.refresh()
        self.check_old_find()
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.after(200, self.tick)

    # ----- saving -----
    def load(self):
        try:
            with open(self.save_path, encoding="utf-8") as f:
                d = json.load(f)
            secs, steps = float(d["total_seconds"]), int(d["total_steps"])
            if not (math.isfinite(secs) and secs >= 0 and steps >= 0):
                raise ValueError("bad totals")
            cores = int(d.get("cores", 3))
        except FileNotFoundError:
            return None
        except OSError as e:
            return "Could not open the saved progress (%s). Starting from zero." % e.strerror
        except (ValueError, KeyError, TypeError, OverflowError, AttributeError, RecursionError):
            spare = self.save_path + ".damaged_" + time.strftime("%Y%m%d_%H%M%S")
            try:
                os.replace(self.save_path, spare)
            except OSError:
                pass
            return "The saved progress was damaged, so totals start again from zero. The damaged file was kept."
        self.total_secs, self.total_steps = secs, steps
        self.cores = min(4, max(1, cores))
        edges = d.get("best_colouring")
        if good_edges(edges, self.n):
            self.best_edges, self.best = edges, broken_pairs(edges, self.n)[0]   # recount, do not trust
        return "Welcome back. Your earlier progress is loaded."

    def save(self):
        self.last_save = time.monotonic()
        data = {"points": self.n, "total_seconds": round(self.total_secs, 1), "total_steps": self.total_steps,
                "best_score": self.best, "best_colouring": self.best_edges, "cores": self.cores,
                "saved_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        try:
            write_atomic(self.save_path, json.dumps(data, indent=1))
            self.saved.config(text="Progress saved at " + time.strftime("%H:%M:%S"), fg=MUTED)
            return True
        except OSError as e:
            self.saved.config(text="Could not save progress: %s" % (e.strerror or e), fg="#b3261e")
            return False

    # ----- layout -----
    def build(self):
        r, px = self.root, self.root.winfo_fpixels("1i") / 96.0
        self.px = px
        fam = "Segoe UI" if WINDOWS else "DejaVu Sans"
        big = 10 if WINDOWS else 9
        r.title("Hunt 22" + ("  -  TEST MODE (21 points)" if self.test else ""))
        r.configure(bg=BG)
        r.columnconfigure(1, weight=1)
        r.rowconfigure(1, weight=1)
        p = lambda v: int(v * px)

        self.banner = tk.Label(r, font=(fam, big + 4, "bold"), bg=GREEN, fg="white", justify="center",
                               padx=p(16), pady=p(12), wraplength=p(860))
        left = tk.Frame(r, bg=BG)
        left.grid(row=1, column=0, sticky="ns", padx=(p(18), p(10)), pady=p(14))
        tk.Label(left, text="Hunt 22" if not self.test else "Hunt 22 - test mode", bg=BG, fg=INK,
                 font=(fam, big + 8, "bold")).pack(anchor="w")
        tk.Label(left, bg=BG, fg=MUTED, justify="left", wraplength=p(350), font=(fam, big), text=(
            "Looking for a red/blue colouring of all lines between %d points where no two points share "
            "8 red neighbours or 5 blue neighbours." % self.n)).pack(anchor="w", pady=(p(2), p(10)))

        card = tk.Frame(left, bg=CARD, highlightbackground="#dde1e7", highlightthickness=1)
        card.pack(fill="x")
        card.columnconfigure(1, weight=1)
        self.val = {}
        rows = (("best", "Best score ever"), ("time", "Total search time"), ("steps", "Total steps"),
                ("speed", "Speed now"))
        for i, (key, text) in enumerate(rows):
            pad = (p(10) if i == 0 else p(3), p(10) if i == len(rows) - 1 else p(3))
            tk.Label(card, text=text, bg=CARD, fg=MUTED, font=(fam, big)).grid(
                row=i, column=0, sticky="w", padx=p(12), pady=pad)
            self.val[key] = tk.Label(card, bg=CARD, fg=INK, font=(fam, big + (5 if key == "best" else 1), "bold"))
            self.val[key].grid(row=i, column=1, sticky="e", padx=p(12), pady=pad)

        self.button = tk.Button(left, command=self.toggle, font=(fam, big + 3, "bold"), fg="white", relief="flat",
                                activeforeground="white", bd=0, pady=p(8), cursor="hand2",
                                disabledforeground="#e6e8ec")
        self.button.pack(fill="x", pady=(p(12), p(8)))
        row = tk.Frame(left, bg=BG)
        row.pack(fill="x")
        tk.Label(row, text="Processor cores to use", bg=BG, fg=INK, font=(fam, big)).pack(side="left")
        self.slider = tk.Scale(row, from_=1, to=4, orient="horizontal", bg=BG, fg=INK, highlightthickness=0,
                               font=(fam, big), length=p(150), command=self.set_cores, troughcolor="#d5dae2")
        self.slider.set(self.cores)
        self.slider.pack(side="right")
        self.status = tk.Label(left, bg=BG, fg=INK, font=(fam, big), justify="left", wraplength=p(350))
        self.status.pack(anchor="w", pady=(p(10), 0))
        self.saved = tk.Label(left, bg=BG, fg=MUTED, font=(fam, big - 1), justify="left", wraplength=p(350))
        self.saved.pack(anchor="w")
        tk.Label(left, bg=BG, fg=MUTED, justify="left", wraplength=p(350), font=(fam, big - 1), text=(
            "There is no percent done. The app keeps trying colourings until one works, and nobody knows whether "
            "one exists. Finding nothing proves nothing, and a low score does not mean it is close."
        )).pack(side="bottom", anchor="w", pady=(p(10), 0))

        right = tk.Frame(r, bg=BG)
        right.grid(row=1, column=1, sticky="nsew", padx=(p(8), p(18)), pady=p(14))
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        self.canvas = tk.Canvas(right, width=p(470), height=p(440), bg=CARD, highlightthickness=1,
                                highlightbackground="#dde1e7")
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.caption = tk.Label(right, bg=BG, fg=INK, font=(fam, big), justify="center", wraplength=p(460))
        self.caption.grid(row=1, column=0, pady=(p(6), 0))
        self.fonts = (fam, big - 1)
        r.update_idletasks()
        r.minsize(r.winfo_reqwidth(), r.winfo_reqheight())

    def say(self, text):
        self.status.config(text=text)

    def refresh(self):
        self.val["best"].config(text="none yet" if self.best is None else "%d   (goal: 0)" % self.best)
        self.val["time"].config(text=nice_time(self.total_secs))
        self.val["steps"].config(text=nice_count(self.total_steps))
        speed = 0
        if self.running and len(self.speed_log) > 1:
            (t0, s0), (t1, s1) = self.speed_log[0], self.speed_log[-1]
            speed = (s1 - s0) / max(t1 - t0, 0.001)
        self.val["speed"].config(text="%s steps/s" % nice_count(speed) if speed else
                                 ("starting..." if self.running else "paused"))
        self.button.config(text="Pause" if self.running else "Start", bg="#5d6675" if self.running else "#2459c4",
                           activebackground="#4a5260" if self.running else "#1c479e")

    def draw(self):
        c, n = self.canvas, self.n
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 50:
            return
        rad = min(w, h) / 2 - 30 * self.px
        pts = [(w / 2 + rad * math.sin(2 * math.pi * i / n), h / 2 - rad * math.cos(2 * math.pi * i / n))
               for i in range(n)]
        if self.best_edges:
            for (i, j), ch in zip(edge_list(n), self.best_edges):
                c.create_line(*pts[i], *pts[j], fill=BLUE if ch == "1" else RED)
            bad = broken_pairs(self.best_edges, n)[1]
            for i, j in bad:
                c.create_line(*pts[i], *pts[j], fill=INK, width=5 * self.px, capstyle="round")
                c.create_line(*pts[i], *pts[j], fill=BAD, width=3 * self.px, capstyle="round")
            text = ("Best colouring so far. No pair breaks the rules." if not bad else
                    "Best so far. Orange: the %d pair%s that still break%s the rules."
                    % (len(bad), "" if len(bad) == 1 else "s", "s" if len(bad) == 1 else ""))
        else:
            text = "The best colouring will be drawn here."
        self.caption.config(text=text)
        d = 10 * self.px
        for i, (x, y) in enumerate(pts):
            c.create_oval(x - d, y - d, x + d, y + d, fill=INK, outline=CARD, width=2)
            c.create_text(x, y, text=str(i + 1), fill="white", font=self.fonts)

    # ----- control -----
    def toggle(self):
        if self.running:
            self.pause("Paused. Press Start to go on.")
        else:
            self.start()

    def start(self):
        self.running, self.restarts_failed = True, 0
        self.last_tick, self.speed_log = time.monotonic(), []
        keep_awake(True)
        self.say("Searching. You can leave this open all night.")
        self.match_cores()
        self.refresh()

    def pause(self, text):
        self.running = False
        keep_awake(False)
        for w in self.workers:
            w.stop()
        self.say(text)
        self.save()
        self.refresh()

    def set_cores(self, value):
        self.cores = int(float(value))
        if self.running:
            self.match_cores()

    def match_cores(self):
        active = [w for w in self.workers if w.stop_time is None]
        for w in active[self.cores:]:
            w.stop()
        for _ in range(self.cores - len(active)):
            try:
                self.workers.append(Worker(self.n, self.inbox))
            except OSError as e:
                self.pause("Could not start the search engine: %s. Your antivirus may have blocked or removed %s. "
                           "See README.txt." % (e.strerror or e, os.path.basename(ENGINE)))
                return
        self.speed_log = []

    def handle(self, w, msg):
        kind = msg.get("type")
        if kind == "progress":
            self.total_steps += max(0, msg["steps"] - w.steps)
            w.steps = msg["steps"]
        elif kind == "best":
            if good_edges(msg["edges"], self.n) and (self.best is None or msg["score"] < self.best):
                score = broken_pairs(msg["edges"], self.n)[0]
                if self.best is None or score < self.best:
                    self.best, self.best_edges, self.new_best = score, msg["edges"], True
        elif kind == "found":
            w.finished = self.found(msg["edges"])     # a rejected claim counts as a failure
        elif kind == "stopped":
            w.finished = True
        elif kind == "error":
            w.finished = True
            self.pause("The search engine reported a problem: %s" % msg.get("msg"))
        elif kind == "exit":
            if w in self.workers:
                self.workers.remove(w)
            if self.running and w.stop_time is None:
                if not w.finished:
                    self.restarts_failed += 1
                if self.restarts_failed > 5:
                    self.pause("The search engine keeps stopping by itself, so I paused. See README.txt.")
                else:
                    self.match_cores()

    def drain(self):
        self.new_best = False
        for _ in range(500):
            try:
                w, msg = self.inbox.get_nowait()
            except queue.Empty:
                break
            try:
                self.handle(w, msg)
            except (KeyError, TypeError):
                pass          # a garbled line is not worth stopping for
        if self.new_best:
            self.draw()

    def tick(self):
        now = time.monotonic()
        if self.running:
            self.total_secs += min(now - self.last_tick, 60)   # a long gap means the PC slept
        self.last_tick = now
        self.drain()
        for w in self.workers:
            if w.stop_time is not None and now - w.stop_time > 3:
                w.kill()
        if self.running:
            if not self.speed_log or now - self.speed_log[-1][0] >= 1:
                self.speed_log = (self.speed_log + [(now, self.total_steps)])[-8:]
            if now - self.last_save >= SAVE_EVERY:
                self.save()
        self.refresh()
        self.root.after(200, self.tick)

    def close(self):
        if self.closing:
            return
        self.closing, self.running = True, False
        keep_awake(False)
        for w in self.workers:
            w.stop()
        end = time.monotonic() + 3
        for w in list(self.workers):
            w.thread.join(max(0, end - time.monotonic()))
            if w.thread.is_alive():
                w.kill()
                w.thread.join(1)
        while not self.inbox.empty():
            self.drain()
        if not self.save() and not messagebox.askyesno("Hunt 22", "Progress could not be saved. Close anyway?"):
            self.closing = False
            return
        self.root.destroy()

    # ----- success -----
    def found(self, edges):
        path, k = self.found_path, 2
        while os.path.exists(path) and not self.test:   # never overwrite an earlier find
            path, k = os.path.join(HERE, "FOUND_%d_%d.txt" % (self.n, k)), k + 1
        head = ("# Colouring of all lines between %d points, one row per point. 0 = red, 1 = blue.\n"
                "# Claim: no two points have 8 common red neighbours, no two have 5 common blue neighbours.\n"
                "# Written %s. Check it with: python checker.py %s\n"
                % (self.n, time.strftime("%Y-%m-%d %H:%M:%S"), os.path.basename(path)))
        text = head + "\n".join(matrix(edges, self.n)) + "\n"
        ok, reason = checker.check([s for s in text.splitlines() if not s.startswith("#")], self.n)
        if not ok:
            self.say("The engine claimed a solution, but the independent check rejected it (%s). "
                     "It does not count. Still searching." % reason)
            return False
        try:
            write_atomic(path, text)
            ok, reason = checker.check(checker.read_matrix(path), self.n)   # check what is on disk
            if not ok:
                raise OSError("the file on disk does not match")
        except OSError as e:
            self.pause("Found one and it passed the check, but the file could not be written: %s. It is also stored "
                       "in the progress file as best_colouring." % (e.strerror or e))
            self.best, self.best_edges = 0, edges
            self.save()
            self.draw()
            return True
        self.best, self.best_edges = 0, edges
        self.pause("Stopped, because a solution was found.")
        self.draw()
        self.show_banner(os.path.basename(path))
        return True

    def check_old_find(self):
        try:
            if checker.check(checker.read_matrix(self.found_path), self.n)[0]:
                self.show_banner(os.path.basename(self.found_path))
        except (OSError, ValueError):
            pass

    def show_banner(self, name):
        if self.test:
            text = ("TEST PASSED. A 21-point colouring was found, checked and saved as %s.\n"
                    "This is already known, so it is not a discovery. The app works." % name)
        else:
            text = ("FOUND! A 22-point colouring passed the independent check.\n"
                    "Send the file %s to Claude before announcing anything." % name)
        self.banner.config(text=text)
        self.banner.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.root.update_idletasks()
        self.root.minsize(self.root.winfo_reqwidth(), self.root.winfo_reqheight())
        self.root.lift()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, choices=(21, 22), default=22)
    n = ap.parse_args().n
    if WINDOWS:
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)     # sharp text on scaled screens
        except Exception:
            pass
    root = tk.Tk()
    problem = None
    if not os.path.exists(ENGINE):
        problem = ("%s is missing.\n\nIf you opened this from inside the zip, extract the whole folder first. "
                   "Otherwise your antivirus may have removed it; see README.txt." % os.path.basename(ENGINE))
    else:
        try:
            lock = take_lock(os.path.join(HERE, "running_%d.lock" % n))
            if lock is None:
                problem = "Hunt 22 is already open."
        except OSError:
            problem = "This folder cannot be written to. Move the hunt22 folder to your Desktop or Documents."
    if problem:
        root.withdraw()
        messagebox.showerror("Hunt 22", problem)
        return
    root.lock = lock     # held until the app exits
    App(root, n)
    root.mainloop()


if __name__ == "__main__":
    main()
