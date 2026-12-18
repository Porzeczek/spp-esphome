#!/usr/bin/env python3
"""Podsłuch magistrali RS-485 sterownika Bolecki SPP z panelem PPX (przejściówka USB-RS485).

Użycie:  pip install pyserial
         python sniff_ppx.py COM5            (Windows)
         python sniff_ppx.py /dev/ttyUSB0    (Linux)

Przejściówka tylko słucha: A/D+ i B/D- równolegle do zacisków panelu.
Wypisuje każde nowe zapytanie panelu (powtórzenia zwija i liczy), zmiany tekstu
wyświetlacza i bajtów danych w odpowiedziach sterownika. Wszystko idzie też do pliku
sniff_ppx_<data>.log obok skryptu.
"""
import sys
import time
import datetime
import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM5"
CHARS = {0xDF: "°", 0x00: "Ą", 0x03: "Ł", 0x04: "Ż", 0x05: "Ś", 0x07: "▼", 0x7F: "←"}

log = open(f"sniff_ppx_{datetime.datetime.now():%Y%m%d_%H%M%S}.log", "w", encoding="utf-8")


def out(msg):
    line = f"{datetime.datetime.now():%H:%M:%S.%f}"[:-3] + "  " + msg
    print(line, flush=True)
    log.write(line + "\n")
    log.flush()


def hx(b):
    return " ".join(f"{x:02X}" for x in b)


def txt(b):
    return "".join(CHARS.get(c, chr(c) if 32 <= c < 127 else "?") for c in b).rstrip()


ser = serial.Serial(PORT, 57600, timeout=0.01)
out(f"Słucham na {PORT}, 57600 8N1. Ctrl+C kończy. Notuj godziny naciśnięć przycisków na panelu.")

raw = bytearray()
last_q, q_count, q_last = None, 0, 0.0
last_txt, last_data = {}, {}

try:
    while True:
        raw += ser.read(256)
        start = 0
        while True:
            i = raw.find(b"\x0D\x0A", start)
            if i < 0 or len(raw) < i + 51:
                if i < 0 and len(raw) > 200:   # długo nic nie przypomina odpowiedzi
                    out(f"Dane bez odpowiedzi [{len(raw)} B]: {hx(raw)}")
                    raw.clear()
                break
            q, resp = bytes(raw[:i]), bytes(raw[i:i + 51])
            if (sum(resp[3:50]) & 0xFF) != resp[50]:   # 0D 0A w środku czegoś innego, szukaj dalej
                start = i + 1
                continue
            start = 0
            del raw[:i + 51]
            now = time.time()
            if q:
                if q != last_q or now - q_last > 60:
                    rep = f"   (poprzednie powtórzone x{q_count})" if last_q else ""
                    out(f"ZAPYTANIE [{len(q)} B]: {hx(q)}{rep}")
                    last_q, q_count, q_last = q, 0, now
                q_count += 1
            addr = resp[2]
            l1, l2, d = txt(resp[3:19]), txt(resp[19:35]), resp[35:49]
            pg = d[5] & 1
            if last_txt.get(addr) != (l1, l2):
                out(f"  ekran (adres {addr:02X}): '{l1}' | '{l2}'")
                last_txt[addr] = (l1, l2)
            key = (addr, pg)
            if last_data.get(key) != d:
                prev = last_data.get(key)
                ch = "" if prev is None else "  zmiany: " + ", ".join(
                    f"d{n} {prev[n]:02X}->{d[n]:02X}" for n in range(14) if prev[n] != d[n] and n not in (2, 3, 4, 6, 8))
                if prev is None or ch.strip() != "zmiany:":
                    out(f"  dane str.{pg}: {hx(d)}{ch}")
                last_data[key] = d
except KeyboardInterrupt:
    out("Koniec.")
