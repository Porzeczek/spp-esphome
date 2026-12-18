#!/usr/bin/env python3
"""Generuje schematy połączeń docs/schemat-*.svg (uruchom: python3 docs/gen_schematy.py)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1040, 700
FONT = "font-family='Helvetica, Arial, sans-serif'"
COL = {"pwr": "#d62728", "gnd": "#222222", "tx": "#1f77b4", "rx": "#2ca02c", "de": "#9467bd",
       "a": "#ff7f0e", "b": "#8c564b", "ow": "#17becf"}


class Svg:
    def __init__(self):
        self.o = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}' {FONT}>",
                  f"<rect width='{W}' height='{H}' fill='#ffffff'/>"]

    def t(self, x, y, s, size=14, anchor="start", weight="normal", fill="#222"):
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.o.append(f"<text x='{x}' y='{y}' font-size='{size}' text-anchor='{anchor}' font-weight='{weight}' fill='{fill}'>{s}</text>")

    def box(self, x, y, w, h, title, sub=None, fill="#f3f6fa", dash=False):
        d = " stroke-dasharray='6 4'" if dash else ""
        self.o.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' fill='{fill}' stroke='#444' stroke-width='2'{d}/>")
        self.t(x + w / 2, y + 22, title, 15, "middle", "bold")
        if sub:
            for i, line in enumerate(sub.split("\n")):
                self.t(x + w / 2, y + 40 + i * 15, line, 11, "middle", fill="#555")

    def pin(self, x, y, label, side):
        self.o.append(f"<circle cx='{x}' cy='{y}' r='4' fill='#fff' stroke='#444' stroke-width='2'/>")
        if side == "r":
            self.t(x - 10, y + 5, label, 13, "end")
        else:
            self.t(x + 10, y + 5, label, 13, "start")

    def wire(self, pts, col, width=3):
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.o.append(f"<polyline points='{p}' fill='none' stroke='{col}' stroke-width='{width}' stroke-linejoin='round'/>")

    def dot(self, x, y, col):
        self.o.append(f"<circle cx='{x}' cy='{y}' r='5' fill='{col}'/>")

    def res(self, x, y1, y2, label):   # pionowy rezystor
        m = (y1 + y2) / 2
        self.wire([(x, y1), (x, m - 18)], COL["gnd"], 2)
        self.o.append(f"<rect x='{x - 7}' y='{m - 18}' width='14' height='36' fill='#fff' stroke='#222' stroke-width='2'/>")
        self.wire([(x, m + 18), (x, y2)], COL["gnd"], 2)
        self.t(x + 12, m + 5, label, 12)

    def gnd(self, x, y):
        for i, w in enumerate((18, 12, 6)):
            self.wire([(x - w / 2, y + i * 5), (x + w / 2, y + i * 5)], "#222", 2)

    def save(self, name):
        self.o.append("</svg>")
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write("\n".join(self.o))


def schemat(name, title, mcu, mcu_sub, mcu_pins, notes, relays=None):
    s = Svg()
    s.t(W / 2, 34, title, 20, "middle", "bold")

    # --- ESP ---
    ex, ey, ew, eh = 50, 70, 230, 370
    s.box(ex, ey, ew, eh, mcu, mcu_sub)
    ey0 = 150
    P = {}
    for i, (key, lab) in enumerate(mcu_pins):
        y = ey0 + i * 38
        s.pin(ex + ew, y, lab, "r")
        P[key] = (ex + ew, y)
    if relays:
        s.t(ex + 14, ey + eh - 42, relays[0], 11, fill="#555")
        s.t(ex + 14, ey + eh - 26, relays[1], 11, fill="#555")

    # --- moduł RS-485 ---
    mx, my, mw, mh = 450, 110, 190, 300
    s.box(mx, my, mw, mh, "Moduł RS-485", "MAX485 / MAX3485\n(np. 'TTL to RS485')")
    M = {}
    for i, (k, lab) in enumerate([("VCC", "VCC"), ("GND", "GND"), ("DI", "DI"), ("RO", "RO"), ("DE", "DE"), ("RE", "RE")]):
        y = 175 + i * 38
        s.pin(mx, y, lab, "l")
        M[k] = (mx, y)
    for k, lab, y in [("A", "A", 230), ("B", "B", 290)]:
        s.pin(mx + mw, y, lab, "r")
        M[k] = (mx + mw, y)

    # --- sterownik ---
    cx, cy, cw, ch = 790, 150, 210, 240
    s.box(cx, cy, cw, ch, "Sterownik SPP", "złącze modułu ETH/BET\nlub panelu PPX", fill="#fdf6e3")
    C = {}
    for k, lab, y in [("D+", "D+", 230), ("D-", "D−", 290), ("GND", "GND", 340)]:
        s.pin(cx, y, lab, "l")
        C[k] = (cx, y)
    s.t(cx + 18, 370, "V+ : nie podłączać", 12, fill="#a00")
    s.t(cx + 18, 386, "(ESP zasilaj osobno)", 11, fill="#a00")

    # --- przewody ESP -> moduł ---
    def route(a, b, chx, col):
        s.wire([a, (chx, a[1]), (chx, b[1]), b], col)

    route(P["5V"], M["VCC"], 300, COL["pwr"])
    route(P["GND"], M["GND"], 318, COL["gnd"])
    route(P["TX"], M["DI"], 336, COL["tx"])
    route(P["RX"], M["RO"], 354, COL["rx"])
    route(P["DE"], M["DE"], 372, COL["de"])
    # DE+RE zwarte
    s.wire([(M["DE"][0] - 22, M["DE"][1]), (M["DE"][0] - 22, M["RE"][1]), M["RE"]], COL["de"])
    s.dot(M["DE"][0] - 22, M["DE"][1], COL["de"])
    # 10k DE -> GND
    s.dot(400, M["DE"][1], COL["de"])
    s.res(400, M["DE"][1], 470, "10 kΩ")
    s.gnd(400, 470)

    # --- moduł -> sterownik ---
    s.wire([M["A"], C["D+"]], COL["a"])
    s.wire([M["B"], C["D-"]], COL["b"])
    s.t(715, 222, "A → D+", 12, "middle", fill=COL["a"])
    s.t(715, 282, "B → D−", 12, "middle", fill=COL["b"])
    # wspólna masa
    s.wire([C["GND"], (740, 340), (740, 500), (318, 500), (318, P["GND"][1])], COL["gnd"])
    s.dot(318, P["GND"][1], COL["gnd"])
    s.t(530, 494, "wspólna masa ESP – moduł – sterownik", 12, "middle")

    # --- opcjonalny DS18B20 ---
    if "OW" in P:
        dx, dy = 70, 520
        s.box(dx, dy, 190, 78, "DS18B20 (opcja)", "VDD → 3V3, GND → GND\n4,7 kΩ między DQ a 3V3", fill="#f7fbfc", dash=True)
        s.wire([P["OW"], (290, P["OW"][1]), (290, 545), (dx + 190, 545)], COL["ow"])
        s.t(296, 540, "DQ", 12, fill=COL["ow"])

    # --- legenda/uwagi ---
    y = 612 if "OW" in P else 560
    for i, n in enumerate(notes):
        s.t(300 if "OW" in P else 50, y + i * 18, n, 12, fill="#333")
    s.save(name)


NOTES_COMMON = [
    "• Moduł ETH/BET i panel PPX odłącz od magistrali (albo włącz w ESP „Tryb podsłuchu”).",
    "• MAX485 jest 5-woltowy: z VCC=5 V wyjście RO podaje 5 V na RX ESP (w praktyce działa, ale poza specyfikacją).",
    "  Bezpieczniej: moduł MAX3485/SP3485 zasilany z 3V3 albo dzielnik na RO.",
    "• Przy zakłóceniach: rezystory polaryzujące 680 Ω (A → VCC, B → GND), terminator 120 Ω tylko na długim kablu.",
]

schemat("schemat-wemos.svg", "Bolecki SPP ↔ ESPHome: Wemos D1 mini + RS-485",
        "Wemos D1 mini", "ESP8266",
        [("5V", "5V"), ("3V3", "3V3"), ("GND", "GND"), ("TX", "TX (GPIO1)"), ("RX", "RX (GPIO3)"),
         ("DE", "D1 (GPIO5)"), ("OW", "D2 (GPIO4)")],
        NOTES_COMMON + ["• Pierwsze wgranie przez USB z odłączonym modułem RS-485 (dzieli RX/TX z USB), potem OTA."])

schemat("schemat-esp12f-relay-x4.svg", "Bolecki SPP ↔ ESPHome: ESP12F_Relay_X4 + RS-485",
        "ESP12F_Relay_X4", "ESP8266, 4 przekaźniki\nzasilanie wg opisu płytki\n(7–30 V DC lub 5 V)",
        [("5V", "5V"), ("3V3", "3V3"), ("GND", "GND"), ("TX", "TX (GPIO1)"), ("RX", "RX (GPIO3)"),
         ("DE", "GPIO5"), ("OW", "GPIO4")],
        NOTES_COMMON + ["• Wgrywanie: USB-UART na TX/RX/GND, IO0 do GND przy włączaniu; moduł RS-485 wtedy odłączony."],
        relays=("RY1 GPIO16, RY2 GPIO14", "RY3 GPIO12, RY4 GPIO13"))
print("ok")
