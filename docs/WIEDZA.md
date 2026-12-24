# Bolecki SPP v1, BET i PPX: zebrana wiedza

Praktyczne informacje o sterowniku **Bolecki SPP v1** (niebieski wyświetlacz 2×16), bramce
internetowej **BET** i panelu pokojowym **PPX**. Źródła:

- **[sprawdzone]**: nasze testy na sterowniku na stole i na kotle;
- **[forum]**: wypowiedzi producenta i użytkowników na starym forum Bolecki
  (`oldforum.bolecki.pl`), streszczone własnymi słowami. To porady, nie dokumentacja, i mogą
  różnić się między wersjami oprogramowania.

Szczegóły protokołu RS-485 są w [PROTOKOL.md](PROTOKOL.md).

## Spis treści

1. [Co to za urządzenia](#co-to-za-urządzenia)
2. [Jak SPP prowadzi kocioł](#jak-spp-prowadzi-kocioł)
3. [Menu główne](#menu-główne)
4. [Ukryty ekran PID](#ukryty-ekran-pid)
5. [Ustawienia przy włączaniu](#ustawienia-przy-włączaniu)
6. [Strojenie: porady producenta](#strojenie-porady-producenta)
7. [Pompy CO i CWU](#pompy-co-i-cwu)
8. [Regulator pokojowy, PPX, „r.p”](#regulator-pokojowy-ppx-rp)
9. [Bramka BET i ekotlownia.pl](#bramka-bet-i-ekotlowniapl)
10. [Błędy i awarie](#błędy-i-awarie)
11. [Licznik opału](#licznik-opału)
12. [Magistrala RS-485 w skrócie](#magistrala-rs-485-w-skrócie)

## Co to za urządzenia

- **SPP v1**: sterownik kotła z podajnikiem (tłokowym lub ślimakowym), dmuchawą, pompą CO i pompą
  CWU. Ma gniazdo RS-485 na panel PPX lub bramkę BET. **[forum]** Nie jest już produkowany;
  następcą jest SPP v2.
- **BET**: bramka Ethernet. Wysyłała dane sterownika na serwer ekotlownia.pl i pozwalała zmieniać
  nastawy przez WWW. **[forum]** Też nie jest już produkowana, a serwis WWW działał niestabilnie.
  To główny powód, dla którego powstał ten projekt.
- **PPX**: panel pokojowy z czujnikiem temperatury. Pełni rolę regulatora pokojowego i pilota
  sterownika. Ma kilka wersji (PPX, PPXv2). **[forum]** Do jednego sterownika można podłączyć
  kilka paneli z różnymi adresami.

## Jak SPP prowadzi kocioł

- Moc kotła (0–100%) wynika z różnicy między temperaturą zadaną a temperaturą kotła. Podajnik
  pracuje cyklami: **dawka + przerwa**. Im mniejsza moc, tym dłuższa przerwa. **[forum]** Nawet
  przy 0% sterownik co jakiś czas podaje małą dawkę, żeby uzupełnić straty na postoju.
- **[forum]** Producent podkreślał, że algorytm to nie klasyczny PID, choć ekran nastaw tak się
  nazywa.
- **Dawkowanie** (menu „DAWKOWANIE WĘGLA”):
  - tłok: liczba cykli i przerwa, np. „1cykl / 270sek.”;
  - ślimak: czas pracy i przerwa, np. „5sek./ 30sek.”. **[forum]** W SPP przerwa liczy się
    razem z podawaniem.

  Ustawiona przerwa dotyczy pełnej mocy.

  **[sprawdzone]** Tłok: **odstęp między podaniami ≈ ustawiona przerwa ÷ moc**. Przy przerwie 270 s
  i średniej mocy ok. 57% licznik podań dał jedno podanie co ok. 470 s (z wzoru 474 s). Dla 270 s
  wychodzi więc 4,5 min przy 100%, 9 min przy 50%, a przy 10% już 45 min. Przy kilku procentach
  mocy opał trafia na ruszt tak rzadko, że ogień może przygasnąć.
- **Przepalanie** **[forum]**: przy bardzo małej mocy (w starszych wersjach poniżej ~7%, w
  testowych nawet poniżej 80%) sterownik co pewien czas na chwilę „przedmuchuje” palenisko, żeby
  nie zgasło. Przerwa musi zmieścić się w cyklu przepalania, bo inaczej przepalanie nie poda
  opału. Przydaje się latem.

## Menu główne

Klawisze od lewej: **kredka** (edycja/zatwierdzenie), **▼**, **▲**, **menu** (czerwony).

- Kredka na ekranie głównym: edycja temperatury zadanej. Kredka, a potem menu: „PODAJ WSAD”
  (ręczne podanie). **[sprawdzone]**
- Pierwsza pozycja menu to „NOWY ZBIORNIK?”: po dosypaniu opału zatwierdź ▼, żeby licznik wrócił
  do pełnego zbiornika. **[sprawdzone]**
- Ekran dmuchawy: `OBR. DMUCHAWY`, `ROZR.` i `TŁO`. **[forum]**
  - **OBR. DMUCHAWY**: nominalne obroty, w %.
  - **ROZR. (rozruch)**: krótki „kopniak” na pełnych obrotach przed każdym startem dmuchawy,
    żeby szybko osiągnęła nominalne obroty. Słabe dmuchawy (~30 W) potrzebują dużej wartości,
    mocne (~60 W) zwykle 1–2. W nowszych wersjach skala ma 6 kroków.
  - **TŁO**: co robi dmuchawa w przerwie (patrz niżej).
- Ekran CWU: `ZBIORNIK CWU xx°` i `PRIORYTET WYŁ./+n°C`. **[sprawdzone]**
- Wyłączanie i włączanie: przytrzymanie klawisza przez ok. 4 s (naklejka na sterowniku).
  Wyłączony sterownik pokazuje „PIEC WYŁĄCZONY”. **[sprawdzone]**

### Tło **[forum]**

- `WYŁ`: dmuchawa staje w przerwie.
- `POD`: dmuchawa rusza razem z podajnikiem.
- Liczba: dmuchawa w przerwie kręci się z tymi obrotami.

**[sprawdzone]** Na naszym SPP v1 ekran ma tylko `OBR. DMUCHAWY:20` / `ROZR.:3  TŁO:  7`, bez progu.
W nowszych wersjach jest też **PRÓG**: tło działa tylko wtedy, gdy moc spadnie poniżej progu i
utrzyma się tam przez kilkadziesiąt sekund. Tło ustawione wyżej niż obroty nominalne nie ma
sensu. Producent radził albo wyłączyć tło, albo ustawić je blisko obrotów nominalnych. Przy
włączonym ŚW tło lepiej wyłączyć albo ustawić na `POD`.

## Ukryty ekran PID

**Wejście:** na ekranie głównym (z temperaturą i mocą) przytrzymaj **2. klawisz (▼)** i naciśnij
**4. klawisz (menu)**. Nie trzymaj ▼ za długo. Przez magistralę tego nie da się zrobić.
**[sprawdzone]**

**[sprawdzone]** Na ekranie widać:
- linia 1: `P… I… S… T<temp>`;
- linia 2: `<czas od włączenia hh:mm> <ŚW> <kg/h>`.

Strzałka `→` oznacza tryb edycji i wtedy widać nastawy. Bez strzałki pola pokazują bieżący stan
regulatora. Kredka przechodzi między polami.

Fabryczne nastawy: **P=2, I=20, S=20, ŚW wyłączone**.

- **P**: wzmocnienie, czyli o ile zmienia się moc na stopień różnicy. **[sprawdzone]** Przy P=2
  na stole około 20%/°C. Większe P daje gwałtowniejsze zmiany mocy, ale stabilniejszą
  temperaturę wyjścia. Mniejsze P łagodzi zmiany mocy. **[forum]** Skrajne „P=9, I=0” daje
  praktycznie same przedmuchy (pracę dwustanową).
- **I**: człon całkujący, czyli powolne dokładanie lub odejmowanie mocy. **[forum]** I=0 bywa
  zalecane przy kłopotach ze stabilnością (wtedy po zmianie trzeba wyłączyć i włączyć
  sterownik). Jedni chwalili, inni mieli przy tym duże bujanie.
- **S**: **[forum]** wpływa na ilość opału podawanego w pracy z tłem. Gdy z palnika mocno ubywa
  albo opał się przesypuje, poprawia się to parametrem S.
- **ŚW (SW)**: **[forum]** dodatkowe dmuchanie przez zadany czas po każdym podaniu, żeby rozpalić
  świeżą dawkę. Polecane przy tłoku zamiast tła. W jednym z testów było ok. 40–60 s.
  **[sprawdzone]** Na dość obszernym kotle z tłokiem około 1/3 przerwy.
- `kg/h` to chwilowe spalanie liczone z dawek (przy pracy 0/100% mocno skacze).

**[sprawdzone]** Przykład ekranu w edycji I: `P  1I→ 0S20T51.1` / ` 5:59   0 1.2Kg/h`
(P=1, I=0, S=20, temp. 51,1 °C, 5 h 59 min od włączenia, ŚW=0, 1,2 kg/h).

## Ustawienia przy włączaniu

**Wejście:** włącz zasilanie i, gdy sterownik pokazuje wersję oprogramowania, naciśnij kredkę.
Po ostatniej pozycji sterownik zapisuje ustawienia i startuje.

**[sprawdzone]** Przez cały czas pobytu w tym menu sterownik **nie odpowiada na magistrali**
(u nas ponad 4 minuty), więc nie pracuje. Rób to tylko przy kotle.

Pozycje **[sprawdzone, SPP v1]**:

1. **PIEC WYGASŁ**: czas, po którym przy braku wzrostu temperatury zgłaszany jest ER5.
   **[forum]** Odliczanie zaczyna się, gdy kocioł idzie na 100%, a temperatura nie rośnie.
2. **REG. POKOJOWY**: `PPX` / `ZWARTY = POMPA WŁ` / `BRAK`. **[forum]** BET również wymaga `PPX`.
3. **TYP PODAJNIKA**: tłok albo ślimak. Zmienia znaczenie ekranu dawkowania.
4. **CYKL**: czas jednego cyklu podajnika tłokowego (np. 14 s).
5. **WAGA**: masa jednej dawki (cyklu), z której liczone jest zużycie.
6. **ZASOBNIK**: pojemność kosza w kg.
7. **ALARM PODAJNIKA**: temperatura podajnika, przy której włącza się alarm (cofnięcie żaru).
8. **CZAS PRACY PODAJNIKA PRZY ALARMIE**: ile minut podajnik pracuje, żeby wypchnąć żar.

Wartości tych ustawień nie są przesyłane po magistrali. **[sprawdzone]**

## Strojenie: porady producenta

Zebrane z wielu wątków **[forum]**:

- **Najpierw spalanie, potem regulacja.** Ustaw dawkę i dmuchawę tak, żeby palenisko spalało
  równo, dopiero potem ruszaj PID. Zmieniaj po jednym parametrze i oceniaj efekt po dobie, a nie
  po kwadransie.
- Nastawy z ukrytego ekranu wpływają na regulator temperatury, a nie na to, co dzieje się na
  palenisku.
- **Oscylacje (bujanie) najczęściej biorą się z instalacji:** nierówne lub szybko zmieniające się
  przepływy, zawory termostatyczne, mieszacze, regulatory pokojowe. Parametrami spalania się tego
  nie naprawi, co najwyżej da się złagodzić w PID.
- **Przewymiarowany kocioł** i tak będzie pracował dwustanowo, nawet z najlepszym algorytmem.
  Pomaga cieplejszy kocioł (wyższa zadana), dłuższe pozwolenie na odstawki z przepalaniem,
  zmniejszenie dawki tam, gdzie to możliwe.
- **Tłok:**
  - dawka jest stała (ziarno musi przejść), więc nie da się jej zmniejszać w nieskończoność;
  - pomaga ŚW, a tło `POD` albo wyłączone;
  - na niestabilną pracę tłoka producent radził m.in. ustawić P=1.
- Za mocny opał też daje przestrzały.
- Na sadzę i dymienie przy tłoku: szybkie rozpalenie świeżej dawki (ŚW, tło `POD`) i zwężenie
  paleniska nad strefą spalania, żeby nic nie uciekało górą.
- **[sprawdzone]** Na przewymiarowanym kotle 25 kW z tłokiem: zmiana I=0 dała niewiele, kocioł
  pracuje 0/100% z wahaniem ok. 18 °C. Mniejszy ruszt skrócił cykl z ~90 do ~45 min, ale
  amplituda została podobna. Mniejsze obroty dmuchawy dawały dymienie po rozpaleniu.
- **[sprawdzone]** Na tym samym kotle najwięcej dało **wydłużenie przerwy**, czyli przycięcie mocy
  maksymalnej do potrzeb domu. Przy 150 s kocioł ruszał i stawał (0/100%). Przy 270 s po kilku
  godzinach przeszedł na ciągłą pracę 45–73%, z temperaturą 48–51 °C. To obserwacja z jednej nocy,
  przy łagodnej pogodzie; w mróz przerwę trzeba będzie skrócić. Zmiany tła (6–10) nie było widać
  na wykresie.
- **Dobór przerwy z wykresu:** nowa przerwa = obecna × moc docelowa ÷ średnia moc. Np. przy 150 s
  i średniej mocy 30%, żeby kocioł pracował ok. 60%: 150 × 60 ÷ 30 = 300 s. Jeśli moc długo stoi na
  100%, a temperatura spada, przerwa jest za długa.
- Przy P=1, I=0 moc rośnie o ok. 10% na każdy stopień poniżej zadanej, więc kocioł ustala się kilka
  stopni pod nią (np. 50 °C przy 55 °C i mocy ok. 50%).

## Pompy CO i CWU

- **[forum]** Pompa CO pracuje cały czas, chyba że:
  - temperatura kotła spadnie poniżej progu;
  - zablokuje ją regulator pokojowy („r.p”);
  - zablokuje ją priorytet CWU („cwu” w polu CO).
- **[forum]** Pompa CWU wyłącza się, gdy różnica temperatur kocioł–zbiornik spadnie poniżej ok.
  3 °C, nawet przy wyższej zadanej CWU. Aby pracowała ciągle, ustaw zadaną CWU kilka stopni
  wyżej niż kotła, z wyłączonym priorytetem.
- **Priorytet CWU +n °C** **[forum]**: przy grzaniu zbiornika sterownik wyłącza pompę CO i
  podnosi temperaturę kotła o n °C ponad zadaną CWU. Przy małym zbiorniku zwykle zbędne.
- **[sprawdzone]** Powyżej ok. 70 °C sterownik włącza pompę CO nawet przy blokadzie
  (zabezpieczenie przed przegrzaniem).
- **[forum]** Pompy działają także przy ER5 (wygaśnięcie).

## Regulator pokojowy, PPX, „r.p”

- „r.p” w polu pompy CO lub CWU oznacza, że pompę blokuje regulator pokojowy. **[sprawdzone]**
- **[forum]** Blokada od regulatora to nie tylko zatrzymanie pompy, ale też zmiana trybu pracy
  sterownika. Dlatego zwykły przekaźnik, który odcina pompę bez wiedzy sterownika, rozbuja
  kocioł.
- **PPX wysyła sterownikowi gotowe polecenia** **[sprawdzone]**:
  - zgoda na pompę CO;
  - blokada pompy CWU;
  - obniżenie temperatury kotła w °C.

  Obniżenie, które sterownik wylicza, jest niewidoczne: na ekranie zadana się nie zmienia. Cykle
  pompy (np. „2 min na 5 min”) panel realizuje, włączając i zdejmując blokadę.
- **[sprawdzone]** Sterownik słucha tych poleceń **tylko od urządzenia, które wysyła ramki w
  formacie panelu**. Ramki w formacie ETH/BET nie blokują pomp. Po ok. 10 s bez zapytań
  sterownik pokazuje `*` i porzuca polecenia regulatora (wraca do normalnej pracy).
- **[forum]** Ukryty ekran PPX: przytrzymaj ▲ i naciśnij menu. Widać adres panelu (1, 2…) i
  licznik błędów ramek „DirEr”. Kolejne panele muszą mieć różne adresy.
- **[forum]** Jeśli REG. POKOJOWY = PPX, a nic nie jest podłączone, sterownik miga ikoną
  komunikacji. Wtedy ustaw `BRAK`.

## Bramka BET i ekotlownia.pl

- **[forum]** Rejestracja na ekotlownia.pl wymagała numeru bramki (zaczyna się od `004`). Odczytuje
  się go programem **DSC** z paczki producenta albo z ekranu ustawień sieci. Bramka pobiera adres
  z DHCP. Migająca ikona „komputera” na sterowniku oznacza brak połączenia z serwerem.
- **[forum]** Strefy czasowe i regulator pokojowy BET liczył **serwer**. Bez internetu sterownik
  zostawał przy ostatnim poleceniu. Aby BET nie blokował pompy, na stronie trzeba było zaznaczyć
  sterowanie pompą z WWW i wyłączyć blokowanie przez bramkę albo włączyć usługę stref.
- **[forum]** Przez BET dało się zdalnie wyłączyć kocioł („PIEC WYŁĄCZONY”). Ramki tego polecenia
  nie znamy. **[sprawdzone]** Wśród prostych wartości bajtów zapytania takiego polecenia nie ma.
- **[forum]** Odpytywanie serwisu częściej niż co ~30 s groziło blokadą. Ten projekt
  ([README](../README.md)) zastępuje BET lokalnie: ESP8266 + RS-485 + Home Assistant.

## Błędy i awarie

Tabela kodów ER jest w [PROTOKOL.md](PROTOKOL.md#kody-błędów-d1--0x7f). Ze wskazówek
producenta **[forum]**:

- **ER4 (pamięć):** czujnik kotła jest na tych samych liniach co pamięć ustawień. Jeśli z odpiętą
  kostką czujników sterownik wstaje bez ER4, to padł czujnik kotła. Po ER4 kredka uruchamia
  sterownik na odczytanych (możliwe, że błędnych) ustawieniach. Każdy inny klawisz przywraca
  ustawienia fabryczne, więc kasuje też ustawienia PPX/BET.
- **ER5 (wygaśnięcie):** często to nie wygaśnięcie, a zapaść temperatury po otwarciu dużego
  obiegu. Czas zgłoszenia ustawia się w „PIEC WYGASŁ”.
- **ER13:** zablokowany podajnik (krańcówka tłoka). **[sprawdzone]** Pojawia się ok. 13 s po
  starcie podajnika bez sygnału krańcówki.
- **ER14 (mało opału):** kasuje się przez „NOWY ZBIORNIK?” w menu. **[sprawdzone]** Z panelu PPX
  ER13 kasuje ▼ albo kredka. Kasowanie ER14 w formacie panelu do sprawdzenia.
- **„stb”:** zadziałał termik bezpieczeństwa.

## Licznik opału

- Zużycie jest **wyliczane** z liczby dawek i wpisanej wagi dawki, a nie mierzone. Warto zważyć
  kilka dawek. **[forum]**
- „SPALIŁ X kg” to zużycie z poprzedniej zamkniętej doby, liczonej od włączenia lub resetu.
  Przez pierwsze 24 h pokazuje 0. **[sprawdzone]**
- Prognoza zapasu liczy się ze zużycia z ostatniej godziny, więc mocno skacze. Poniżej doby
  podawana jest w godzinach („20h”). **[sprawdzone]**
- **[forum]** Latem realne jest ok. 2–4 kg/dobę na samo podtrzymanie paleniska.

## Magistrala RS-485 w skrócie

**[sprawdzone]** Pełny opis jest w [PROTOKOL.md](PROTOKOL.md).

- Parametry: 57600 8N1. Na magistrali może być **tylko jeden master**: PPX, BET albo ESP. Dwa
  nadające urządzenia dają zderzenia ramek i przypadkowe polecenia.
- Master co ~0,5 s wysyła 7-bajtowe zapytanie, a sterownik odpowiada tekstem obu linii
  wyświetlacza i 14 bajtami danych.
- Przytrzymania klawisza nie da się przesłać (szybkie powtórki to osobne naciśnięcia), więc
  wyłączanie, ukryty ekran PID i ustawienia przy włączaniu są dostępne tylko z klawiatury.
- Niedostępne w danych:
  - stan dmuchawy;
  - typ podajnika;
  - nastawy PID;
  - ustawienia przy włączaniu;
  - priorytet CWU;
  - ROZR. i TŁO.
