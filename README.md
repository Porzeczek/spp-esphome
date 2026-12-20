# Bolecki SPP ↔ ESPHome / Home Assistant

Integracja sterownika kotła z podajnikiem **Bolecki SPP** z Home Assistant przez **ESPHome** i RS-485.
Moduł ESP8266 zastępuje fabryczny moduł ETH/BET: sam odpytuje sterownik, pokazuje wszystko w HA
i potrafi „naciskać” klawisze sterownika.

*English summary: ESPHome integration for Bolecki SPP pellet/coal boiler controllers over RS-485
(57600 8N1). The ESP8266 replaces the vendor ETH module, polls the controller, decodes the 2×16 LCD
text and 14 status bytes, and emulates keypad presses. Protocol notes (in Polish) are in
[docs/PROTOKOL.md](docs/PROTOKOL.md), general know-how in [docs/WIEDZA.md](docs/WIEDZA.md).*

> ⚠️ To projekt hobbystyczny, oparty na podsłuchu protokołu, a nie na dokumentacji producenta.
> Sterownik kotła odpowiada za bezpieczeństwo instalacji. Używasz na własną odpowiedzialność.
> Nie podłączaj niczego pod napięciem 230 V bez uprawnień.

## Co działa

**Odczyt:**
- temperatura kotła (z dziesiątymi), CWU i podajnika;
- zadana kotła i CWU;
- moc kotła;
- czy sterownik jest włączony (wyłączony przyciskiem = „PIEC WYŁĄCZONY”);
- praca pomp CO i CWU oraz podajnika;
- kod błędu z opisem i sensor „alarm kotła”;
- szacowany zapas opału (kg i dni), obroty dmuchawy, cykle podawania, przerwa między podaniami;
- licznik podań (pamiętany po restarcie ESP) i „Spalony opał (ESP)” = podania × „Waga dawki”
  ustawiana w HA. W HA z `utility_meter` (cykl `daily`) wychodzi zużycie dobowe niezależne od
  licznika sterownika. Zmiana wagi przelicza całą sumę, więc HA zobaczy skok;
- treść obu linii wyświetlacza, z polskimi znakami, a w trybie edycji wartość w `[nawiasach]`.

**Sterowanie:**
- zmiana zadanej temperatury kotła (30–85 °C);
- przyciski ▲ ▼ kredka menu;
- „Podaj wsad”;
- „Kosz zasypany (nowy zbiornik)”;
- „Kasuj alarm”, który odmawia przy ER3/ER4, bo tam zły klawisz kasuje ustawienia;
- opcjonalne automatyczne kasowanie ostrzeżenia ER14 (mało opału);
- jak panel pokojowy PPX: „Blokada pompy CO”, „Blokada pompy CWU” (na ekranie „r.p”) i
  „Obniżenie temperatury kotła” (0–20 °C, np. na noc). Po restarcie ESP wszystko jest wyłączone,
  a po ok. 10 s bez komunikacji sterownik sam przestaje je uwzględniać. Obniżenia sterownik
  nigdzie nie pokazuje (zadana na ekranie zostaje ta sama).
  Wymaga „REG. POKOJOWY: PPX” w sterowniku. ESP wysyła zapytania w formacie panelu PPX, bo ramka
  w formacie ETH wyłącza obsługę tych poleceń.

**Diagnostyka:**
- surowe bajty, nieznane pola jako osobne encje;
- stan komunikacji;
- „Tryb podsłuchu”: ESP przestaje nadawać i loguje ramki innych urządzeń, np. panelu PPX.

**Nie da się:** wyłączyć ani włączyć sterownika zdalnie, bo przytrzymania klawisza nie da się
wysłać przez magistralę. Nie ma też odczytu pracy dmuchawy (widać ją tylko jako „DM.” na ekranie).
Szczegóły są w [docs/PROTOKOL.md](docs/PROTOKOL.md). Zebraną wiedzę o SPP, BET i PPX (menu,
ukryty ekran PID, ustawienia przy włączaniu, strojenie, pompy, błędy) opisuje
[docs/WIEDZA.md](docs/WIEDZA.md).

## Sprzęt

- **ESP8266**: [Wemos D1 mini](docs/schemat-wemos.svg) albo płytka
  [ESP12F_Relay_X4](docs/schemat-esp12f-relay-x4.svg), która ma 4 wolne przekaźniki, np. pod zawór mieszający.
- **Moduł RS-485**: MAX485 albo lepiej 3,3-woltowy MAX3485/SP3485. DE i RE trzeba zewrzeć i podłączyć do GPIO5,
  z rezystorem 10 kΩ do GND, żeby przy starcie ESP linia nie nadawała.
- Przewód do złącza modułu ETH/panelu w sterowniku: **A → D+**, **B → D−**, plus wspólna masa.

| Wemos D1 mini | ESP12F_Relay_X4 | Moduł RS-485 |
|---|---|---|
| TX (GPIO1) | TX (GPIO1) | DI |
| RX (GPIO3) | RX (GPIO3) | RO |
| D1 (GPIO5) | GPIO5 | DE + RE |
| 5V / 3V3 | 5V / 3V3 | VCC (zależnie od modułu) |
| GND | GND | GND |

![Schemat Wemos D1 mini](docs/schemat-wemos.svg)

![Schemat ESP12F_Relay_X4](docs/schemat-esp12f-relay-x4.svg)

Uwagi:
- **Moduł ETH/BET i panel PPX odłącz.** Na magistrali może być tylko jeden odpytujący.
- RS-485 zajmuje UART0, więc logi idą tylko przez Wi-Fi. Pierwsze wgranie rób z odłączonym modułem RS-485.
- Przy problemach z komunikacją pomagają rezystory polaryzujące 680 Ω (A → VCC, B → GND).

## Instalacja

1. Skopiuj katalog `esphome/` do konfiguracji ESPHome, czyli dodatku ESPHome w HA albo `esphome` CLI.
2. Utwórz `secrets.yaml` na podstawie `secrets.yaml.example`, z nazwą i hasłem Wi-Fi.
3. Wgraj plik dla swojej płytki:
   - `bolecki-spp-wemos.yaml`
   - `bolecki-spp-esp12f-relay-x4.yaml`

   Oba dołączają wspólną część `common/bolecki-spp.yaml`.
   Przy podajniku ślimakowym ustaw w nim `podajnik: slimak`. Sterownik nie podaje typu podajnika,
   a od niego zależy, jak czytać dawkę i przerwę.
4. Podłącz moduł do sterownika i dodaj urządzenie w HA. Integracja ESPHome sama je wykryje.

Urządzenie ma też własną stronę WWW (port 80), z encjami pogrupowanymi tak jak w HA.

## Narzędzia

- [`tools/sniff_ppx.py`](tools/sniff_ppx.py): podsłuch magistrali z komputera przez przejściówkę USB-RS485.
- [`tools/test_ramek.py`](tools/test_ramek.py): własne zapytania z komputera. Tylko na stole, jako jedyny master na magistrali.
  Wypisuje zapytania i zmiany odpowiedzi.
- [`hardware/uchwyt-din/`](hardware/uchwyt-din/): uchwyt do druku 3D (OpenSCAD) na szynę DIN TS35 dla ESP12F_Relay_X4.
  Rozstaw otworów jest parametryczny. Uchwyt nie był jeszcze drukowany.
- [`docs/gen_schematy.py`](docs/gen_schematy.py): generator schematów SVG.

## Do zbadania

- Dłuższy test obniżenia temperatury z ESP (blokady pomp, klawisze i podawanie w formacie
  panelu są sprawdzone).
- Polecenie wyłączenia kotła: bramka BET umiała to zrobić zdalnie, ramka nieznana.
- Bajt 4 zapytania: `00` (ETH) wyłącza obsługę regulatora, `FF` (panel) włącza. Czy ma jeszcze inne
  znaczenie (np. adres panelu), nie wiadomo.
- Nieznane: strona 1 `d11` i `d13`, strona 0 `d8` i `d9`, znaki `01`, `02`, `06`.

Nowe ustalenia i logi z innych wersji sterownika są mile widziane. Załóż issue albo pull request.

## Licencja

MIT, patrz [LICENSE](LICENSE). Nazwy Bolecki, SPP, PPX i ekotlownia.pl należą do ich właścicieli.
Projekt nie jest związany z producentem.
