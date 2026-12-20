# Protokół RS-485 sterownika Bolecki SPP

Opis powstał z podsłuchu i testów na dwóch sterownikach SPP (wersja z wyświetlaczem 2×16 i czterema
klawiszami: ▲, ▼, kredka, menu). Producent go nie publikuje, więc wszystko poniżej jest ustalone
doświadczalnie. Rzeczy niepewne są oznaczone **(?)**.

## Warstwa fizyczna

- RS-485, półdupleks, **57600 bit/s, 8N1**.
- Ta sama magistrala i to samo złącze co moduł **ETH/BET** i panel pokojowy **PPX**
  (zaciski panelu: `V+`, `D−`, `D+`, `GND`).
- Na magistrali może być tylko **jeden** odpytujący (master). Sterownik tylko odpowiada.
  ESP zastępujące moduł ETH musi pracować bez modułu ETH i bez panelu, bo inaczej ramki się zderzają.

## Zapytanie (master → sterownik), 7 bajtów

```
0D 80 64 KK 00 00 SS
```

| bajt | wartość | znaczenie |
|---|---|---|
| 0 | `0D` | początek ramki |
| 1 | `80` | adres; sterownik odpowiada **tylko** na `80` (sprawdzone wszystkie 256 wartości) |
| 2 | `64` | (?) zawsze `64` w module ETH; w krótkich testach bez widocznego efektu (patrz „Regulator pokojowy”) |
| 3 | `KK` | kod klawisza (niżej) |
| 4, 5 | `00 00` | (?) w naszych testach ignorowane |
| 6 | `SS` | suma kontrolna = (bajt2 + bajt3 + bajt4 + bajt5) & 0xFF |

Moduł ETH wysyła stale `0D 80 64 80 00 00 E4`. Producent w poście na forum podał jako przykład
`0D 80 64 00 00 00 64` (bajt 3 = `00`, nie `80`), więc bit 7 bajtu 3 może coś znaczyć.
([wątek BET 103](https://oldforum.bolecki.pl/index.php?topic=103.0))

### Kody klawiszy

| KK | klawisz |
|---|---|
| `80` | brak (zwykłe odpytywanie) |
| `81` | ▲ w górę |
| `82` | ▼ w dół |
| `83` | kredka (edycja) |
| `84` | menu |

Jedno naciśnięcie to jedno zapytanie z kodem klawisza, a po nim zapytanie z `80` („puszczony”).
**Przytrzymania nie da się zasymulować**: menu trzymane 4 s wł./wył. sterownik, ale nawet zapytania
z `84` wysyłane co 40–500 ms sterownik traktuje jak serię pojedynczych naciśnięć.
Wyłączanie i włączanie działa więc tylko z klawiatury sterownika. Panel PPX też go nie ma.

## Odpowiedź (sterownik → master), 51 bajtów

```
0D 0A 80 | 16 B linia 1 | 16 B linia 2 | 14 B danych d0..d13 | 00 | SS
```

| bajty | znaczenie |
|---|---|
| 0–2 | `0D 0A 80` nagłówek (`80` = adres) |
| 3–18 | linia 1 wyświetlacza |
| 19–34 | linia 2 wyświetlacza |
| 35–48 | dane `d0..d13` |
| 49 | `00` |
| 50 | suma kontrolna = suma bajtów 3..49 & 0xFF |

Odpowiedź przychodzi także przy wyłączonym sterowniku. Wyświetlacz pokazuje wtedy „STEROWNIK WYŁĄCZONY”.

### Znaki wyświetlacza

Zwykłe ASCII plus znaki własne HD44780:

| kod | znak | przykład |
|---|---|---|
| `00` | Ą | „ZALĄCZ POMPE” |
| `03` | Ł | „WYŁ.” |
| `04` | Ż | „POWYŻEJ” |
| `05` | Ś | „NACIŚNIJ” |
| `07` | ▼ | „PODAJ WSAD ▼▼▼” |
| `DF` | ° | „75°C” |
| `01`, `02`, `06` | (?) | nie spotkane |

### Dane d0..d13

Sterownik wysyła na zmianę dwie „strony” danych. Numer strony jest w `d5`.
Bajty `d0–d7` znaczą to samo na obu stronach, a `d8–d13` zależą od strony.

| bajt | znaczenie |
|---|---|
| d0 | **pozycja kursora edycji** (migająca wartość): `00` = brak edycji; bit `0x80` = linia 2, bity 0–6 = kolumna. Np. `06` = zadana kotła na ekranie głównym (kredka), `0D` = „ZBIORNIK CWU 45°”, `89`/`8B`/`8C` = wartość w kolumnie 9/11/12 linii 2. Na ekranie z dwiema wartościami (podawanie: `82` = liczba podań, `89` = przerwa) widać, która jest edytowana. |
| d1 | alarm: `00` = brak, inaczej bit `0x80` + kod błędu w bitach 0–6 (tabela niżej) |
| d2 | moc kotła % (wyliczona przez regulator PI sterownika, nie obroty dmuchawy; patrz „Menu zaawansowane”) |
| d3 | temperatura kotła, °C (część całkowita) |
| d4 | dziesiąte części temperatury kotła (0–9); sporadycznie wartości 30/35, do pominięcia |
| d5 | numer strony: 0 lub 1 |
| d6 | temperatura CWU, °C |
| d7 | bity: `0x20` pompa CO pracuje, `0x40` pompa CWU pracuje, `0x10` podajnik pracuje (sprawdzone na kotle i na stole: zapala się na czas podania, razem z „POD.” na ekranie), `0x80` sterownik włączony (po wyłączeniu przyciskiem `d7 = 00` i ekran „PIEC WYŁĄCZONY”; po włączeniu chwilę `A0`, potem `80`) |

Strona 1 (`d5 = 1`):

| bajt | znaczenie |
|---|---|
| d8 | temperatura podajnika, °C |
| d9 | zadana temperatura kotła, °C |
| d10 | zapas opału (szacunek sterownika): w dniach, a z bitem `0x80` w godzinach (`94` = 20 h, na ekranie „20h”) |
| d11 | (?) stale 3; nie zmieniają go: typ podajnika, reg. pokojowy, waga dawki, zasobnik, „piec wygasł”, alarm podajnika, ROZR., TŁO, priorytet CWU |
| d12 | zadana temperatura CWU, °C |
| d13 | (?) 0 |

Strona 0 (`d5 = 0`):

| bajt | znaczenie |
|---|---|
| d8, d9 | (?) 0 |
| d10 | zapas opału w kg (szacunek sterownika, potrafi być bardzo nietrafiony) |
| d11 | maksymalne obroty dmuchawy, % |
| d12 | dawka: przy podajniku tłokowym liczba cykli, przy ślimakowym czas pracy w sekundach |
| d13 | przerwa między podaniami: tłok w sekundach ÷ 10 (np. `19` = 250 s), ślimak w sekundach (`1E` = 30 s) |

**Nie ma w danych:** faktycznej pracy dmuchawy, progu temperatury alarmowej, progu
załączania pompy CO, parametrów priorytetu CWU, typu podajnika (tłok/ślimak), ROZR., TŁO, ustawień
przy włączaniu (w tym menu sterownik w ogóle nie odpowiada) ani stanu blokady pompy przez regulator pokojowy (r.p).
Część z nich widać tylko jako tekst w menu.

### Kody błędów (d1 & 0x7F)

| kod | znaczenie | kasowanie |
|---|---|---|
| 1 | czujnik temperatury kotła | kredka |
| 2 | czujnik temperatury CWU | kredka |
| 3 | błąd pamięci ustawień | serwis |
| 4 | zły zapis ustawień | **tylko klawisz menu**; każdy inny klawisz przywraca ustawienia fabryczne! |
| 5 | kocioł wygaszony | kredka |
| 6 | przekroczona temperatura alarmowa kotła | kredka |
| 11 | czujnik temperatury podajnika | kredka |
| 12 | przegrzanie podajnika | kredka |
| 13 | zablokowany podajnik (krańcówka) | kredka |
| 14 | opału na mniej niż 1 dzień (ostrzeżenie) | kredka |

### Ekran główny, linia 2

Przykład: `DM. C.O --- POD.`. Pola to kolejno dmuchawa, pompa CO, pompa CWU i podajnik, a `---` oznacza, że dane urządzenie stoi.
Przy priorytecie CWU w miejscu CO pojawia się „cwu”. Gdy regulator pokojowy blokuje pompę CO, pojawia się „r.p”.
Ekran zmienia się przy przeglądaniu menu, dlatego nie nadaje się do odczytu stanu.

## Sekwencje klawiszy (sprawdzone)

- **Zmiana zadanej kotła:** kredka (d0 = `06`), ▲/▼ do wartości (bieżącą widać w d9), kredka.
- **Podaj wsad:** kredka, menu (ekran „PODAJ WSAD ▼▼▼”), kredka.
- **Nowy zbiornik (kosz zasypany):** menu, aż linia 1 pokaże „NOWY ZBIORNIK?”, potem ▼ aż napis zniknie.
- **Kasowanie alarmu:** kredka (oprócz ER3/ER4!).

## Menu zaawansowane (z forum producenta, niesprawdzone)

Do menu z parametrami wchodzi się, przytrzymując 2. klawisz i naciskając 4. Przez magistralę tego
nie zrobimy (brak przytrzymania i naciśnięcia dwóch klawiszy naraz). Według opisu użytkownika forum:

- **P**: o ile % zmienia się moc przy zmianie temperatury kotła o 0,1 °C (P = 1 → 1%, P = 5 → 5%).
- **I**: jak szybko regulator dokłada dodatkowe % mocy pomiędzy krokami wynikającymi z P
  (I = 50 to najwolniej).

Bez zrozumienia skutków lepiej tych parametrów nie zmieniać.

Obserwacje z ekranu PID (SPPv1, kocioł z podajnikiem tłokowym):

- Górna linia: `P… I… S… T<temperatura kotła>`, dolna: `<czas od włączenia hh:mm> <ŚW> <kg/h>`.
  Wartości fabryczne według forum: P=2, I=20, S=20, ŚW=0.
- Strzałka `→` oznacza tryb edycji i wtedy pola P/I pokazują nastawy. Bez edycji te pola pokazują
  inne liczby, prawdopodobnie bieżący stan regulatora (np. `P156 I 4` przy nastawach P=2, I=20).
  Po ustawieniu I=0 i restarcie pole I spadło do 0.
- **ŚW (SW)** to dodatkowy nadmuch po podaniu opału. Dla tłoka zalecano go zamiast tła, w okolicach
  1/3 przerwy.
- Przy mocno przewymiarowanym kotle i stałej dawce tłoka (dłuższa przerwa = żar ucieka z rusztu)
  zmiana P/I niewiele daje. Kocioł i tak pracuje dwustanowo 0/100 %, z wahaniem ok. 20 °C.

## Ustawienia przy włączaniu

Wchodzi się do nich przy włączaniu sterownika: gdy wyświetla wersję oprogramowania, naciśnij kredkę.
Pozycje: 1 czas wygaśnięcia, 2 **regulator pokojowy** (PPX / ZWARTY = POMPA WŁ / BRAK), 3 typ
podajnika, 4 czas cyklu podajnika, 5 waga podanego opału, 6 pojemność zbiornika, 7 alarm temperatury
podajnika, 8 czas pracy podajnika w trakcie alarmu. Po pozycji 8 sterownik zapisuje ustawienia i
restartuje się. W tym menu sterownik nie odpowiada na magistrali (sprawdzone), a żadna z tych
wartości nie pojawia się w danych. Wejście wymaga wyłączenia i włączenia zasilania, więc tylko na
miejscu. Opis pozycji: [WIEDZA.md](WIEDZA.md#ustawienia-przy-włączaniu).

## Regulator pokojowy i „r.p” (z forum)

- „r.p” w miejscu statusu pompy CO oznacza, że pompę blokuje regulator pokojowy (albo „autolato”).
- Jako regulator pokojowy może działać PPX albo bramka BET (strefy czasowe na ekotlownia.pl).
  Gdy w BET usługa stref jest wyłączona, bramka potrafi domyślnie blokować pompę. Rozwiązanie
  na forum: włączyć usługę i podnieść wszystkie strefy; pompa rusza po ok. 10 minutach.
- Według forum zmiany miały działać z opóźnieniem rzędu minut. **Nasze testy tego nie
  potwierdzają:** blokady i obniżenie z ramek w formacie panelu działają od razu (sekcja PPX niżej).
- Regulator pokojowy musi wiedzieć, kiedy pompa stoi, dlatego zwykły termostat nie zastąpi PPX.
  Tylko jedno urządzenie może pełnić tę rolę naraz.
- Obniżenia i blokady ze stref BET liczy serwer, a sterownik tylko wykonuje polecenie. Gdy
  zerwie się internet, sterownik **zostaje przy ostatnim stanie**, dopóki bramka go odpytuje.
  Sprawdzone: po ok. 10 s bez zapytań sterownik porzuca polecenia regulatora.
  ([wątek SPP „Propozycje zmian”](https://oldforum.bolecki.pl/index.php?board=10.0))
- Ramek tych poleceń forum nie podaje; ustaliliśmy je podsłuchem PPX (sekcja PPX niżej).
- Sterownik musiał mieć oprogramowanie z obsługą BET; starsze wersje mogły jej nie mieć.

Wątki: [BET 591](https://oldforum.bolecki.pl/index.php?topic=591.0),
[BET 414](https://oldforum.bolecki.pl/index.php?topic=414.0),
[SPP 611](https://oldforum.bolecki.pl/index.php?topic=611.0),
[SPP 881](https://oldforum.bolecki.pl/index.php?topic=881.0).

## Inne obserwacje z forum

- **Zdalne wyłączanie było możliwe przez BET:** użytkownik opisał, że po kliknięciu OFF na stronie
  sterownik pokazał „PIEC WYŁĄCZONY”. W protokole BET istnieje więc polecenie wyłączenia. Jego
  ramki nie znamy ([wątek BET 370](https://oldforum.bolecki.pl/index.php?topic=370.0)).
- **Fantomowe naciśnięcia:** zgłaszano, że kredka „sama się naciskała” przy BET/PPX. Błędne ramki
  na magistrali mogą wstrzyknąć klawisz, więc o jakość połączenia i jednego mastera trzeba dbać.
  Sterownik jest wrażliwy na zakłócone ramki.
- **Wskaźnik komunikacji:** migająca kropka przy symbolu strzałek na wyświetlaczu pokazuje
  komunikację. `*` na końcu górnej linii oznacza, że sterownik nie widzi bramki.
- **ER4:** czujnik kotła dzieli linie z pamięcią EEPROM (24C02), więc uszkodzony czujnik może dać
  błąd pamięci. Po ER4 kredka uruchamia sterownik na odczytanych ustawieniach, a nie fabrycznych.
- **Zużycie opału** jest wyliczane z czasu pracy podajnika i wpisanej wagi dawki, nie mierzone.
  „Spalił X kg” to wynik za poprzednie zamknięte 24 h liczone od włączenia albo resetu
  (sprawdzone: przez pierwszą dobę pokazuje 0). Prognoza „na ile dni” liczy się ze zużycia
  godzinowego, więc mocno skacze.
- **„stb”**: zadziałał termik bezpieczeństwa (STB).
- **PPX:** ukryty ekran (przytrzymaj ▲ i naciśnij menu) pokazuje adres panelu (1, 2…) i licznik
  błędów ramek „DirEr”. Kabel do panelu to skrętka: D+/D− w jednej parze, zasilanie w drugiej.

## Moduł ETH/BET

Moduł odpytuje sterownik ramką `0D 80 64 80 00 00 E4`. Co kilka sekund wysyła wynik przez HTTP do
`http://www.ekotlownia.pl/sz/?z1=<tekst wyświetlacza>&z2=<dane HEX>`. Jeśli lokalny DNS
przekieruje tę nazwę na własny serwer, można odbierać dane bez ESP, tylko do odczytu.

## Panel pokojowy PPX

Panel jest na tej samej magistrali, z mikrokontrolerem AT89S52, zegarem RTC z baterią i czujnikiem
temperatury pokojowej. Ma własne ustawienia: noc dla pn–pt i so–nd z obniżeniem temperatury
pokojowej, nocne obniżenie temperatury kotła, cykle pompy CO (np. 1 min pracy na 3 min) i nocną
blokadę CWU. Wygląda na to, że wysyła sterownikowi **polecenia** (obniżenie, blokada pompy, czyli
„r.p”), a nie naciśnięcia klawiszy. Format tych ramek nie jest jeszcze znany. Do podsłuchu służy
`tools/sniff_ppx.py` albo „Tryb podsłuchu” w ESPHome.

Pierwszy podsłuch panelu (na stole):

- Panel odpytuje co ok. 2 s ramką `0D 80 00 00 FF 00 FF`: bajt 2 = `00` (ETH: `64`), bajt 4 =
  `FF` (ETH: `00`), suma liczona tak samo.
- Klawisze panel wysyła jako pojedyncze ramki z kodem **bez bitu 7**: `03` kredka, `04` menu (ETH
  wysyła `83`/`84`). Bit 7 bajtu 3 może więc odróżniać bramkę od panelu.
- „Podaj wsad” z panelu to zwykłe naciśnięcia: kredka (d0 = `06`, linia 2 „PODAJ WSAD ▼▼▼”),
  potem menu. Podajnik ruszył, a w `d7` zapalił się bit `0x10`.
- **Bajt 2 = zapotrzebowanie z regulatora pokojowego.** `00`: w pokoju ciepło, pompa CO
  zablokowana („r.p”). `64` (100): pompa wolna. Zmienił się z `00` na `64`, gdy panel skończył noc
  i zadana pokojowa wzrosła powyżej bieżącej. ETH wysyła stale `64`, więc nigdy nie blokuje pompy.
  Sprawdzone z komputera (`tools/test_ramek.py`): wartości `19`, `32` i `4B` (25/50/75 %) przez
  2 min działały jak `64`, pompa pracowała bez przerwy. Każda wartość różna od zera = pompa wolna,
  przynajmniej w tej skali czasu.
- **Bajt 5 = nocne obniżenie temperatury kotła w °C.** Panel z obniżeniem −9 wysłał `09` o
  północy i `00` o 7:00. Po zmianie w panelu na −7 przyszło `07`. Działa od razu: moc spadła
  z 48 % do 0 % przy 57 °C (zadana 60 − 7). Sterownik odejmuje je wewnętrznie: moc liczy względem obniżonej zadanej,
  a `d9` (zadana) się nie zmienia. Sprawdzone z komputera: `b5=05` przy 58 °C od razu dało moc
  0 %, przy 55 °C 4 %. `b5=07` przy 52 °C dało 24 % zamiast 100 %. Obniżenia nie widać w żadnym
  bajcie danych (także str.0 d8/d9), więc odczytać je można tylko z zachowania mocy.
- Obniżenia temperatury pokojowej panel nie wysyła. Liczy sam i przekazuje tylko wynik w bajcie 2.
- Powyżej ok. 70 °C sterownik włącza pompę CO mimo blokady (bajt 2 = `00`). To ochrona przed
  przegrzaniem. W `d7` zapala się bit `0x20`. Po spadku poniżej ok. 70 °C wraca „r.p”.
- **Bajt 3, bit `0x40` = blokada pompy CWU** (nocna blokada CWU w panelu). Przykładowa ramka
  `0D 80 00 40 FF 09 48`. Na ekranie, w polu pompy CWU, pojawia się „r.p”, a w `d7` gaśnie bit
  `0x40`. Bajt 3 to więc nie tylko kod klawisza: w młodszych bitach jest klawisz (`01`–`04`),
  a w starszych flagi. Bit `0x80` wysyła ETH, panel nie (patrz niżej: ramka jak ETH wyłącza obsługę regulatora).
- Linia 2 ekranu głównego: pole 1 dmuchawa (`DM.`/`---`), pole 2 pompa CO (`C.O`/`r.p`/`---`),
  pole 3 pompa CWU (`CWU`/`r.p`/`---`), pole 4 podajnik (`POD`/`---`). Stan dmuchawy (`DM.`) nie ma
  osobnego bitu w `d7`.
- **Zanik komunikacji:** po odłączeniu zasilania panelu przy aktywnej blokadzie pompy sterownik
  po ok. 9–10 s bez zapytań pokazuje `*` na końcu górnej linii i zdejmuje blokadę (pompa CO rusza).
  Polecenia regulatora pokojowego obowiązują tylko, dopóki ktoś odpytuje sterownik. Wpis z forum
  „zostaje jak zerwało” dotyczył zerwania internetu, a nie magistrali: BET dalej odpytywał
  sterownik i powtarzał ostatnie polecenie.
- Po ponownym podłączeniu panel najpierw wysłał ramkę bez obniżenia (`00 00 FF 00`), a ok. 4 s
  później właściwą (`00 00 FF 07`). Blokada wróciła od razu.
- Sterownik przyjmuje blokadę pompy (bajt 2) i obniżenie (bajt 5) z ramki wysłanej z komputera
  tak samo jak od panelu.
- Na stole bez podajnika tłokowego sterownik zgłaszał ER13 („ZABLOKOWANY PODAJNIK”) i czasem
  odpowiadał z opóźnieniem albo wcale przez kilka–kilkadziesiąt sekund.
- Szukanie polecenia wyłączenia (z komputera, po 10–15 s na wartość, bez efektu): bajt 3 kody
  `05`–`0F` i `85`–`8F`, bity `0x08`/`0x10`/`0x20`, bajt 4 `00`–`08`. Sterownik reaguje tylko na
  klawisze `01`–`04`. Zapytania z klawiszem `04` co 0,1 s to szybkie pojedyncze naciśnięcia, a nie
  przytrzymanie, także w formacie panelu.
- „REG. POKOJOWY” (ustawienia przy włączaniu) ma wartości PPX, „ZWARTY = POMPA WŁ” (styk termostatu) i BRAK;
  według forum BET wymaga PPX. Testy na stole były przy PPX. Na kotle (inny egzemplarz sterownika)
  blokada CO z ESP (wtedy ramka jak ETH) przy 50 °C nie dała „r.p”.
- **Ramka jak ETH wyłącza obsługę regulatora.** Przy `b3` z bitem `0x80` i `b4 = 00`
  (`0D 80 00 80 00 00 80`) blokada pompy nie działa, a po przejściu na ramkę panelu (`b4 = FF`,
  `b3` bez `0x80`) „r.p” pojawia się od razu. Sprawdzone na stole z odłączonym panelem.
  (Wcześniejszy wniosek, że `0x80` nie przeszkadza, pochodził z testu z nadającym panelem.)
  Z logu skanu bajtu 4 (stół, b2 = 00) wynika, że decyduje **bajt 4**: przy `b4 = 00` w polu C.O
  było `---` (regulator ignorowany), przy `b4 = 01` od razu `r.p`, przy `FF` też działa.
  Bit `0x80` w bajcie 3 osobno nie był sprawdzony. ESP wysyła ramkę jak panel (`b4 = FF`).
- **Kasowanie alarmu:** z panelu ER13 kasuje zarówno **▼** (`0D 80 64 02 FF 07 6C`), jak i **kredka**
  (`0D 80 64 03 FF 07 6D`), sprawdzone podsłuchem; pierwsze naciśnięcie na panelu tylko go wybudza.
  Na kotle kredka z ESP w formacie panelu przy ER14 tylko piszczała (w formacie ETH wcześniej
  kasowała). Przyczyna do ustalenia; ESP kasuje teraz strzałką ▼.
- Bajt 4: `00` wyłącza obsługę poleceń regulatora, wartości `01`–`08` i `FF` ją włączają (patrz wyżej). Do sprawdzenia: cykle pompy CO.
