#!/usr/bin/env python3
"""Własne zapytania do sterownika Bolecki SPP z komputera (przejściówka USB-RS485).

TYLKO NA STOLE: komputer jest wtedy jedynym masterem. Panel PPX, ETH/BET i ESP muszą być
odłączone od magistrali. Po zamknięciu skryptu sterownik w mniej niż minutę wraca do pracy
bez regulatora pokojowego.

Użycie:  pip install pyserial
         python test_ramek.py COM5            (Windows)
         python test_ramek.py /dev/ttyUSB0    (Linux)
         python test_ramek.py COM5 --rts      przejściówka bez automatycznego kierunku
         python test_ramek.py COM5 --rts-odwr  jak wyżej, odwrotna polaryzacja RTS
         python test_ramek.py COM5 --rts --ms=10   dłuższe trzymanie nadawania (domyślnie 3 ms)
         python test_ramek.py COM5 --dtr      kierunek linią DTR (lub --dtr-odwr)

Skrypt odpytuje sterownik co 2 s ramką  0D 80 <b2> <b3> <b4> <b5> <suma>, tak jak panel.
Wartości bajtów zmieniasz poleceniami. Każda zmiana ekranu i bajtów danych trafia na ekran
i do pliku test_ramek_<data>.log.

Polecenia (liczby szesnastkowo):
  ppx                 ustawienia jak panel:  b2=00 b3=00 b4=FF b5=00
  eth                 ustawienia jak ETH:    b2=64 b3=80 b4=00 b5=00
  b2 64 / b3 40 / b4 FF / b5 07   ustaw jeden bajt (b3 = flagi, bez klawisza)
  k gora|dol|kredka|menu          jedno naciśnięcie klawisza (b3 | kod klawisza)
  skan <b2|b3|b4|b5> <wart...> [t=20] [p=10]
                      dla każdej wartości: trzymaj t s, potem wróć do wartości wyjściowej
                      na p s. Ctrl+C przerywa skan i przywraca wartość wyjściową.
  cisza <s>           przestań odpytywać na s sekund (test zaniku komunikacji)
  okres <s>           odstęp między zapytaniami (domyślnie 2, np. okres 0.1 do prób przytrzymania)
  stan                pokaż bieżącą ramkę
  q                   koniec
"""
import sys
import time
import datetime
import threading
import serial

PORT = next((a for a in sys.argv[1:] if not a.startswith("--")), "COM5")
# --rts / --rts-odwr: przejściówka bez automatycznego kierunku, nadawanie sterowane linią RTS
# --dtr / --dtr-odwr: to samo linią DTR (np. DTR przejściówki CP2102 -> DE+RE modułu MAX485)
LINE = "dtr" if any(a.startswith("--dtr") for a in sys.argv) else "rts"
RTS = any(a in sys.argv for a in ("--rts", "--rts-odwr", "--dtr", "--dtr-odwr"))
RTS_TX = not sys.argv.count("--rts-odwr") and not sys.argv.count("--dtr-odwr")   # stan linii podczas nadawania
# --ms=N: ile ms trzymać nadawanie po wysłaniu (USB opóźnia wyjście bajtów), domyślnie 3
RTS_MS = float(next((a[5:] for a in sys.argv if a.startswith("--ms=")), 3))
PERIOD = [2.0]
CHARS = {0xDF: "°", 0x00: "Ą", 0x03: "Ł", 0x04: "Ż", 0x05: "Ś", 0x07: "▼", 0x7F: "←"}
KEYS = {"gora": 0x01, "dol": 0x02, "kredka": 0x03, "menu": 0x04}
NOISY = (2, 3, 4, 6)   # moc, temperatury: zmieniają się same, nie wypisuj ich zmian (d8 tylko na str.1)

log = open(f"test_ramek_{datetime.datetime.now():%Y%m%d_%H%M%S}.log", "w", encoding="utf-8")
lock = threading.Lock()
frame = {"b2": 0x00, "b3": 0x00, "b4": 0xFF, "b5": 0x00}
pending_key = None
silent_until = 0.0
running = True


def out(msg):
    line = f"{datetime.datetime.now():%H:%M:%S.%f}"[:-3] + "  " + msg
    with lock:
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()


def hx(b):
    return " ".join(f"{x:02X}" for x in b)


def txt(b):
    return "".join(CHARS.get(c, chr(c) if 32 <= c < 127 else "?") for c in b).rstrip()


def build(b3_extra=0):
    b = [frame["b2"], frame["b3"] | b3_extra, frame["b4"], frame["b5"]]
    return bytes([0x0D, 0x80] + b + [sum(b) & 0xFF])


last_raw = b""


def read_response(ser, timeout=0.8):   # sterownik czasem odpowiada z opóźnieniem
    global last_raw
    buf = bytearray()
    end = time.time() + timeout
    while time.time() < end:
        buf += ser.read(64)
        i = buf.find(b"\x0D\x0A")
        if i >= 0 and len(buf) >= i + 51:
            r = bytes(buf[i:i + 51])
            if (sum(r[3:50]) & 0xFF) == r[50]:
                return r
            del buf[:i + 1]
    last_raw = bytes(buf)
    return None


def poller(ser):
    global pending_key
    last_txt, last_data, misses = None, {}, 0
    while running:
        t0 = time.time()
        if t0 < silent_until:
            time.sleep(0.1)
            continue
        key, pending_key = pending_key, None
        q = build(key or 0)
        ser.reset_input_buffer()
        if RTS:
            setattr(ser, LINE, RTS_TX)
        ser.write(q)
        ser.flush()
        if RTS:
            time.sleep(len(q) * 10 / 57600 + RTS_MS / 1000)   # ostatni bajt musi wyjść z nadajnika
            setattr(ser, LINE, not RTS_TX)
        r = read_response(ser)
        if key:
            out(f"KLAWISZ wysłany: {hx(q)}")
        if r is None:
            misses += 1
            if misses in (1, 5) or misses % 30 == 0:
                out(f"Brak odpowiedzi na {hx(q)} (x{misses}), odebrano [{len(last_raw)} B]: {hx(last_raw[:60])}")
        else:
            if misses:
                out(f"Odpowiedź wróciła po {misses} brakach")
            misses = 0
            l1, l2, d = txt(r[3:19]), txt(r[19:35]), r[35:49]
            if (l1, l2) != last_txt:
                out(f"  ekran: '{l1}' | '{l2}'")
                last_txt = (l1, l2)
            pg = d[5] & 1
            prev = last_data.get(pg)
            if prev != d:
                ch = [f"d{n} {prev[n]:02X}->{d[n]:02X}" for n in range(14)
                      if prev and prev[n] != d[n] and n not in NOISY and not (n == 8 and pg == 1)]
                if prev is None or ch:
                    out(f"  dane str.{pg}: {hx(d)}" + ("  zmiany: " + ", ".join(ch) if ch else ""))
                last_data[pg] = d
        time.sleep(max(0.02, PERIOD[0] - (time.time() - t0)))


def set_field(name, value):
    frame[name] = value & 0xFF
    out(f"USTAWIONO {name}={value:02X} -> ramka {hx(build())}")


def scan(args):
    name = args[0]
    vals = [int(a, 16) for a in args[1:] if "=" not in a]
    opts = dict(a.split("=") for a in args[1:] if "=" in a)
    hold, pause = float(opts.get("t", 20)), float(opts.get("p", 10))
    base = frame[name]
    out(f"SKAN {name}: {' '.join(f'{v:02X}' for v in vals)}  (t={hold:g}s, p={pause:g}s, wyjściowo {base:02X})")
    try:
        for v in vals:
            set_field(name, v)
            time.sleep(hold)
            set_field(name, base)
            time.sleep(pause)
    except KeyboardInterrupt:
        out("SKAN przerwany")
    finally:
        frame[name] = base
        out(f"SKAN koniec, {name}={base:02X}")


def main():
    global pending_key, silent_until, running
    ser = serial.Serial(PORT, 57600, timeout=0.01)
    if RTS:
        setattr(ser, LINE, not RTS_TX)
    out(f"Odpytuję na {PORT}. Panel, ETH i ESP muszą być odłączone! Start z ramką jak panel: {hx(build())}")
    threading.Thread(target=poller, args=(ser,), daemon=True).start()
    while True:
        try:
            cmd = input().strip().lower().split()
        except (EOFError, KeyboardInterrupt):
            break
        if not cmd:
            continue
        try:
            c = cmd[0]
            if c == "q":
                break
            elif c == "ppx":
                frame.update(b2=0x00, b3=0x00, b4=0xFF, b5=0x00)
                out(f"PRESET panel: {hx(build())}")
            elif c == "eth":
                frame.update(b2=0x64, b3=0x80, b4=0x00, b5=0x00)
                out(f"PRESET ETH: {hx(build())}")
            elif c in frame and len(cmd) == 2:
                set_field(c, int(cmd[1], 16))
            elif c == "k" and len(cmd) == 2 and cmd[1] in KEYS:
                pending_key = KEYS[cmd[1]]
            elif c == "skan" and len(cmd) >= 3 and cmd[1] in frame:
                scan(cmd[1:])
            elif c == "cisza" and len(cmd) == 2:
                silent_until = time.time() + float(cmd[1])
                out(f"CISZA na {cmd[1]} s, obserwuj ekran sterownika")
            elif c == "okres" and len(cmd) == 2:
                PERIOD[0] = max(0.05, float(cmd[1]))
                out(f"OKRES zapytań {PERIOD[0]:g} s")
            elif c == "stan":
                out(f"Ramka: {hx(build())}")
            else:
                print(__doc__.split("Polecenia")[1])
        except ValueError:
            print("Wartości podawaj szesnastkowo, np. b5 07")
    running = False
    time.sleep(0.3)
    out("Koniec. Sterownik w mniej niż minutę wróci do pracy bez regulatora pokojowego.")


if __name__ == "__main__":
    main()
