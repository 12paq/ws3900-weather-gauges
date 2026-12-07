#!/usr/bin/env python3
from datetime import datetime
import json, math, os, tkinter as tk

FILE = os.path.expanduser("~/weather_web/realtimegauges.txt")
BG, CARD, FG, MUTED, ACCENT, GUST, RED = "#111317", "#1a1d24", "#f1f5f9", "#94a3b8", "#38bdf8", "#f97316", "#ef4444"
DIRS16 = ["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"]
DEG = "\u00b0"

class App:
    def __init__(self, root):
        self.root = root
        root.title("WS3900 Live Weather Gauges")
        root.configure(bg=BG)
        root.geometry("960x450")
        try:
            self._icon = tk.PhotoImage(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "ws3900-gauge.png"))
            root.iconphoto(True, self._icon)
        except Exception:
            pass
        hdr = tk.Frame(root, bg=BG)
        hdr.pack(fill="x", padx=16, pady=(10, 4))
        tk.Label(hdr, text="WS3900 LIVE STATION", font=("Sans", 13, "bold"), fg=ACCENT, bg=BG).pack(side="left")
        self.tm = tk.Label(hdr, text="Reading...", font=("Sans", 10), fg=MUTED, bg=BG)
        self.tm.pack(side="right")
        gf = tk.Frame(root, bg=BG)
        gf.pack(fill="both", expand=True, padx=12, pady=4)
        for i in range(3): gf.columnconfigure(i, weight=1, uniform="gauges")
        gf.rowconfigure(0, weight=1, minsize=240)
        self.ct, self.cw, self.cd, self.cg = [tk.Canvas(gf, bg=CARD, highlightthickness=1, highlightbackground="#2a2f3a") for _ in range(4)]
        self.ct.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.cw.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.cd.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        st = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground="#2a2f3a")
        st.pack(fill="x", padx=17, pady=(4, 12))
        for i in range(5): st.columnconfigure(i, weight=1)
        self.v_fl, self.v_in, self.v_hu, self.v_pr, self.v_rn = [self.box(st, i, t) for i, t in enumerate(["FEELS LIKE","INDOOR TEMP","HUMIDITY / DEW","BAROMETER","TODAY RAIN"])]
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
            tu, pu, ru = self.d.get("tempunit", DEG + "F"), self.d.get("pressunit", "inHg"), self.d.get("rainunit", "in")
            self.tm.config(text=f"Updated: {datetime.now().strftime('%I:%M:%S %p').lstrip('0')}")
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
        dim = min(w, h)
        sc = dim / 300.0
        ft, fk = max(11, int(round(13 * sc))), max(9, int(round(10.5 * sc)))
        lbl_off = 14 * sc + fk * 1.15
        cx, cy, r = w / 2, h * 0.49, dim * 0.355
        c.create_text(w / 2, max(16, int(round(20 * sc))), text=title, fill=MUTED, font=("Sans", ft, "bold"))
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=-45, extent=270, style="arc", outline="#334155", width=max(6, int(round(8 * sc))))
        for v in range(lo, hi + 1, step):
            a = math.radians(225 - ((v - lo) / (hi - lo)) * 270)
            m = (v % major == 0)
            tl = (14 if m else 8) * sc
            c.create_line(cx + (r - tl) * math.cos(a), cy - (r - tl) * math.sin(a), cx + r * math.cos(a), cy - r * math.sin(a), fill=FG if m else MUTED, width=max(2, int(round(2 * sc))) if m else max(1, int(round(1 * sc))))
            if m: c.create_text(cx + (r - lbl_off) * math.cos(a), cy - (r - lbl_off) * math.sin(a), text=str(v), fill=FG, font=("Sans", fk, "bold"))
        return cx, cy, r, sc

    def draw(self):
        tu = self.d.get("tempunit", DEG + "F")
        t = float(self.d.get("temp", 32) or 32)
        tl, th = float(self.d.get("tempTL", t) or t), float(self.d.get("tempTH", t) or t)
        res = self.dial_base(self.ct, "OUTDOOR TEMP", -20, 110, 5, 10)
        if res:
            cx, cy, r, sc = res
            fv, fs = max(12, min(18, int(round(13.5 * sc)))), max(9, min(12, int(round(10 * sc))))
            nw, hub = max(3, int(round(4 * sc))), max(4, int(round(5 * sc)))
            for mv, col in [(tl, "#60a5fa"), (th, "#f59e0b")]:
                ma = math.radians(225 - max(0, min((mv + 20) / 130, 1)) * 270)
                self.ct.create_line(cx + (r - 15 * sc) * math.cos(ma), cy - (r - 15 * sc) * math.sin(ma), cx + (r + 4 * sc) * math.cos(ma), cy - (r + 4 * sc) * math.sin(ma), fill=col, width=max(2, int(round(3 * sc))))
            ta = math.radians(225 - max(0, min((t + 20) / 130, 1)) * 270)
            nc = ACCENT if t <= 32 else ("#22c55e" if t < 75 else GUST)
            self.ct.create_line(cx, cy, cx + (r - 12 * sc) * math.cos(ta), cy - (r - 12 * sc) * math.sin(ta), fill=nc, width=nw, capstyle="round")
            self.ct.create_oval(cx - hub, cy - hub, cx + hub, cy + hub, fill=FG, outline=nc, width=2)
            self.ct.create_text(cx, cy + r * 0.90, text=f"{t:.1f}{tu}", fill=FG, font=("Sans", fv, "bold"))
            self.ct.create_text(cx, cy + r * 1.16, text=f"L:{tl:.1f}{DEG}  H:{th:.1f}{DEG}", fill=MUTED, font=("Sans", fs, "bold"))

        sp, gu = float(self.d.get("wspeed", 0) or 0), float(self.d.get("wgust", 0) or 0)
        pk = float(self.d.get("wgustTM", gu) or gu)
        mx = max(100, int(math.ceil(max(sp, gu, pk, 100) / 10.0)) * 10)
        res = self.dial_base(self.cw, "WIND SPEED (0-100)", 0, mx, 5, 10)
        if res:
            cx, cy, r, sc = res
            fv, fs = max(12, min(18, int(round(13.5 * sc)))), max(9, min(12, int(round(10 * sc))))
            nw, hub = max(3, int(round(4 * sc))), max(4, int(round(5 * sc)))
            ga = math.radians(225 - min(gu / mx, 1) * 270)
            self.cw.create_line(cx + (r - 15 * sc) * math.cos(ga), cy - (r - 15 * sc) * math.sin(ga), cx + (r + 4 * sc) * math.cos(ga), cy - (r + 4 * sc) * math.sin(ga), fill=GUST, width=nw)
            sa = math.radians(225 - min(sp / mx, 1) * 270)
            self.cw.create_line(cx, cy, cx + (r - 12 * sc) * math.cos(sa), cy - (r - 12 * sc) * math.sin(sa), fill=ACCENT, width=nw, capstyle="round")
            self.cw.create_oval(cx - hub, cy - hub, cx + hub, cy + hub, fill=FG, outline=ACCENT, width=2)
            self.cw.create_text(cx, cy + r * 0.90, text=f"{sp:.1f} {self.d.get('windunit', 'mph')}", fill=FG, font=("Sans", fv, "bold"))
            self.cw.create_text(cx, cy + r * 1.16, text=f"Gust: {gu:.1f}  |  Peak: {pk:.1f}", fill=GUST, font=("Sans", fs, "bold"))

        self.cd.delete("all")
        w, h = self.cd.winfo_width(), self.cd.winfo_height()
        if w >= 40 and h >= 40:
            dim = min(w, h)
            sc = dim / 300.0
            ft, fc, fv = max(10, int(round(12 * sc))), max(11, int(round(14.5 * sc))), max(12, min(17, int(round(13.5 * sc))))
            nw, hub = max(3, int(round(4 * sc))), max(4, int(round(5 * sc)))
            cx, cy, r = w / 2, h * 0.49, dim * 0.355
            br = float(self.d.get("bearing", 0) or 0)
            cmp = self.d.get("compass", "--")
            if not cmp or cmp == "--": cmp = DIRS16[int((br + 11.25) / 22.5) % 16]
            self.cd.create_text(w / 2, max(16, int(round(20 * sc))), text="WIND DIRECTION", fill=MUTED, font=("Sans", ft, "bold"))
            self.cd.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#334155", width=max(5, int(round(6 * sc))))
            for dg in range(0, 360, 15):
                a = math.radians(90 - dg)
                m = (dg % 45 == 0)
                tl = (12 if m else 6) * sc
                self.cd.create_line(cx + (r - tl) * math.cos(a), cy - (r - tl) * math.sin(a), cx + r * math.cos(a), cy - r * math.sin(a), fill=FG if m else MUTED, width=max(2, int(round(2 * sc))) if m else max(1, int(round(1 * sc))))
            lbl_off = 13 * sc + fc * 1.15
            for lb, dg in [("N",0),("NE",45),("E",90),("SE",135),("S",180),("SW",225),("W",270),("NW",315)]:
                a = math.radians(90 - dg)
                self.cd.create_text(cx + (r - lbl_off) * math.cos(a), cy - (r - lbl_off) * math.sin(a), text=lb, fill=ACCENT if lb=="N" else FG, font=("Sans", fc, "bold"))
            ba = math.radians(90 - br)
            self.cd.create_line(cx - r * 0.45 * math.cos(ba), cy + r * 0.45 * math.sin(ba), cx + (r - 14 * sc) * math.cos(ba), cy - (r - 14 * sc) * math.sin(ba), fill=RED, width=nw, arrow=tk.LAST, arrowshape=(12 * sc, 15 * sc, 5 * sc))
            self.cd.create_oval(cx - hub, cy - hub, cx + hub, cy + hub, fill=FG, outline=RED, width=2)
            self.cd.create_text(cx, cy + r * 1.16, text=f"{int(br)}{DEG} ({cmp})", fill=FG, font=("Sans", fv, "bold"))

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
