#!/usr/bin/env python3
from datetime import datetime
import json, math, os, tkinter as tk

FILE = os.path.expanduser("~/weather_web/realtimegauges.txt")
BG, CARD, FG, MUTED, ACCENT, GUST, RED = "#111317", "#1a1d24", "#f1f5f9", "#94a3b8", "#38bdf8", "#f97316", "#ef4444"
DIRS16 = ["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"]

class App:
    def __init__(self, root):
        self.root = root
        root.title("WS3900 Live Weather Gauges")
        root.configure(bg=BG)
        root.geometry("960x450")
        hdr = tk.Frame(root, bg=BG)
        hdr.pack(fill="x", padx=16, pady=(10, 4))
        tk.Label(hdr, text="WS3900 LIVE STATION", font=("Sans", 13, "bold"), fg=ACCENT, bg=BG).pack(side="left")
        self.tm = tk.Label(hdr, text="Reading...", font=("Sans", 10), fg=MUTED, bg=BG)
        self.tm.pack(side="right")
        gf = tk.Frame(root, bg=BG)
        gf.pack(fill="both", expand=True, padx=12, pady=4)
        for i in range(3): gf.columnconfigure(i, weight=1)
        gf.rowconfigure(0, weight=1)
        self.ct = tk.Canvas(gf, bg=CARD, highlightthickness=1, highlightbackground="#2a2f3a")
        self.cw = tk.Canvas(gf, bg=CARD, highlightthickness=1, highlightbackground="#2a2f3a")
        self.cd = tk.Canvas(gf, bg=CARD, highlightthickness=1, highlightbackground="#2a2f3a")
        self.ct.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.cw.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.cd.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        st = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground="#2a2f3a")
        st.pack(fill="x", padx=17, pady=(4, 12))
        for i in range(5): st.columnconfigure(i, weight=1)
        self.v_fl = self.box(st, 0, "FEELS LIKE")
        self.v_in = self.box(st, 1, "INDOOR TEMP")
        self.v_hu = self.box(st, 2, "HUMIDITY / DEW")
        self.v_pr = self.box(st, 3, "BAROMETER")
        self.v_rn = self.box(st, 4, "TODAY RAIN")
        self.d = {}
        for c in (self.ct, self.cw, self.cd): c.bind("<Configure>", lambda e: self.draw())
        self.poll()

    def box(self, p, col, title):
        f = tk.Frame(p, bg=CARD, pady=8)
        f.grid(row=0, column=col)
        tk.Label(f, text=title, font=("Sans", 9, "bold"), fg=MUTED, bg=CARD).pack()
        l = tk.Label(f, text="--", font=("Sans", 13, "bold"), fg=FG, bg=CARD)
        l.pack()
        return l

    def poll(self):
        try:
            with open(FILE, "r") as f: self.d = json.load(f)
            tu, pu, ru = self.d.get("tempunit", "°F"), self.d.get("pressunit", "inHg"), self.d.get("rainunit", "in")
            now = datetime.now().strftime("%I:%M:%S %p").lstrip("0")
            self.tm.config(text=f"Updated: {now}")
            self.v_fl.config(text=f"{self.d.get('apptemp', self.d.get('wchill', '--'))}{tu}")
            self.v_in.config(text=f"{self.d.get('intemp', '--')}{tu}")
            self.v_hu.config(text=f"{self.d.get('hum', '--')}% ({self.d.get('dew', '--')}{tu})")
            self.v_pr.config(text=f"{self.d.get('press', '--')} {pu}")
            self.v_rn.config(text=f"{self.d.get('rfall', '--')} {ru}")
            self.draw()
        except Exception as e:
            self.tm.config(text=f"Waiting: {e}")
        self.root.after(2000, self.poll)

    def dial_base(self, c, title, lo, hi, step, major):
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 40 or h < 40: return None
        cx, cy, r = w / 2, h / 2 - 4, min(w, h) * 0.36
        c.create_text(w / 2, 18, text=title, fill=MUTED, font=("Sans", 10, "bold"))
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=-45, extent=270, style="arc", outline="#334155", width=8)
        for v in range(lo, hi + 1, step):
            a = math.radians(225 - ((v - lo) / (hi - lo)) * 270)
            m = (v % major == 0)
            c.create_line(cx + (r - (14 if m else 8)) * math.cos(a), cy - (r - (14 if m else 8)) * math.sin(a), cx + r * math.cos(a), cy - r * math.sin(a), fill=FG if m else MUTED, width=2 if m else 1)
            if m: c.create_text(cx + (r - 24) * math.cos(a), cy - (r - 24) * math.sin(a), text=str(v), fill=FG, font=("Sans", 8, "bold"))
        return cx, cy, r, h

    def draw(self):
        tu = self.d.get("tempunit", "°F")
        t = float(self.d.get("temp", 32) or 32)
        tl, th = float(self.d.get("tempTL", t) or t), float(self.d.get("tempTH", t) or t)
        res = self.dial_base(self.ct, "OUTDOOR TEMP", -20, 110, 5, 10)
        if res:
            cx, cy, r, h = res
            for mv, col in [(tl, "#60a5fa"), (th, "#f59e0b")]:
                ma = math.radians(225 - max(0, min((mv + 20) / 130, 1)) * 270)
                self.ct.create_line(cx + (r - 15) * math.cos(ma), cy - (r - 15) * math.sin(ma), cx + (r + 4) * math.cos(ma), cy - (r + 4) * math.sin(ma), fill=col, width=3)
            ta = math.radians(225 - max(0, min((t + 20) / 130, 1)) * 270)
            nc = ACCENT if t <= 32 else ("#22c55e" if t < 75 else GUST)
            self.ct.create_line(cx, cy, cx + (r - 12) * math.cos(ta), cy - (r - 12) * math.sin(ta), fill=nc, width=4, capstyle="round")
            self.ct.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill=FG, outline=nc, width=2)
            self.ct.create_text(cx, cy + r * 0.86, text=f"{t:.1f}{tu}", fill=FG, font=("Sans", 15, "bold"))
            self.ct.create_text(cx, cy + r * 1.12, text=f"L:{tl:.1f}°  H:{th:.1f}°", fill=MUTED, font=("Sans", 9, "bold"))

        sp, gu = float(self.d.get("wspeed", 0) or 0), float(self.d.get("wgust", 0) or 0)
        pk = float(self.d.get("wgustTM", gu) or gu)
        mx = max(100, int(math.ceil(max(sp, gu, pk, 100) / 10.0)) * 10)
        res = self.dial_base(self.cw, "WIND GUST (0-100)", 0, mx, 5, 10)
        if res:
            cx, cy, r, h = res
            sa = math.radians(225 - min(sp / mx, 1) * 270)
            self.cw.create_line(cx + (r - 15) * math.cos(sa), cy - (r - 15) * math.sin(sa), cx + (r + 4) * math.cos(sa), cy - (r + 4) * math.sin(sa), fill=ACCENT, width=4)
            ga = math.radians(225 - min(gu / mx, 1) * 270)
            self.cw.create_line(cx, cy, cx + (r - 12) * math.cos(ga), cy - (r - 12) * math.sin(ga), fill=GUST, width=4, capstyle="round")
            self.cw.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill=FG, outline=GUST, width=2)
            self.cw.create_text(cx, cy + r * 0.86, text=f"{gu:.1f} {self.d.get('windunit', 'mph')}", fill=FG, font=("Sans", 15, "bold"))
            self.cw.create_text(cx - 4, cy + r * 1.12, text=f"Wind: {sp:.1f}", anchor="e", fill=ACCENT, font=("Sans", 9, "bold"))
            self.cw.create_text(cx, cy + r * 1.12, text=f"  |  Peak: {pk:.1f}", anchor="w", fill=FG, font=("Sans", 9, "bold"))

        self.cd.delete("all")
        w, h = self.cd.winfo_width(), self.cd.winfo_height()
        if w >= 40 and h >= 40:
            cx, cy, r = w / 2, h / 2 - 4, min(w, h) * 0.36
            br = float(self.d.get("bearing", 0) or 0)
            cmp = self.d.get("compass", "--")
            if not cmp or cmp == "--": cmp = DIRS16[int((br + 11.25) / 22.5) % 16]
            self.cd.create_text(w / 2, 18, text="WIND DIRECTION", fill=MUTED, font=("Sans", 10, "bold"))
            self.cd.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#334155", width=6)
            for dg in range(0, 360, 15):
                a = math.radians(90 - dg)
                m = (dg % 45 == 0)
                self.cd.create_line(cx + (r - (12 if m else 6)) * math.cos(a), cy - (r - (12 if m else 6)) * math.sin(a), cx + r * math.cos(a), cy - r * math.sin(a), fill=FG if m else MUTED, width=2 if m else 1)
            for lb, dg in [("N",0),("NE",45),("E",90),("SE",135),("S",180),("SW",225),("W",270),("NW",315)]:
                a = math.radians(90 - dg)
                self.cd.create_text(cx + (r - 22) * math.cos(a), cy - (r - 22) * math.sin(a), text=lb, fill=ACCENT if lb=="N" else FG, font=("Sans", 9, "bold"))
            ba = math.radians(90 - br)
            self.cd.create_line(cx - r * 0.45 * math.cos(ba), cy + r * 0.45 * math.sin(ba), cx + (r - 14) * math.cos(ba), cy - (r - 14) * math.sin(ba), fill=RED, width=4, arrow=tk.LAST, arrowshape=(12, 15, 5))
            self.cd.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill=FG, outline=RED, width=2)
            self.cd.create_text(cx, cy + r * 1.12, text=f"{int(br)}° ({cmp})", fill=FG, font=("Sans", 11, "bold"))

root = tk.Tk()
App(root)
root.mainloop()
