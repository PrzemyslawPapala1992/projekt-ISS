# Plan projektu: strojenie regulatora PID algorytmem genetycznym

**Przedmiot:** Wstęp do informatycznych systemów sterowania (projekt, dr inż. Joanna Chwał)
**Autorzy:** Przemysław Papała, Rafał Siwy
**Temat (nr 3 z listy):** Zastosowanie algorytmu genetycznego do strojenia regulatora PID

**Ocena:** projekt 70% + prezentacja 30%. Obecność na wszystkich spotkaniach jest warunkiem zaliczenia.

---

## 1. Cel i pytanie badawcze

Cel: zaprojektować i porównać regulator PID strojony algorytmem genetycznym (GA) z regulatorem strojonym klasyczną metodą Zieglera–Nicholsa (ZN) dla obiektu z opóźnieniem.

Pytania, na które odpowiada projekt:

1. Czy nastawy z GA dają lepszą jakość regulacji (przeregulowanie, czas ustalania, IAE/ITAE) niż nastawy ZN?
2. Jak nastawy z GA zachowują się przy niepewności parametrów obiektu (np. błąd k o 10%)?
3. Jak wybór funkcji celu wpływa na znalezione nastawy?
4. Czy wynik GA jest powtarzalny (kilka uruchomień z różnym ziarnem losowania)?

## 2. Obiekt sterowania

Projekt dotyczy tylko tematu 3, więc obiekt jest ogólnym, standardowym modelem testowym, a nie osobnym układem fizycznym. Używamy członu inercyjnego I rzędu z opóźnieniem transportowym (model FOPDT, oba człony z wykładu 2):

```
G(s) = k · e^(−s·T0) / (Ts + 1)
```

To typowy model procesów przemysłowych i właśnie dla niego zdefiniowano metodę Zieglera–Nicholsa, więc porównanie jest uczciwe. Opóźnienie utrudnia strojenie, więc GA ma co poprawiać.

Parametry nominalne do ustalenia na etapie metodologii, robocza propozycja: k = 2, T = 20 s, T0 = 4 s. Stosunek T0/T = 0,2 to typowy przypadek dla PID. Opcjonalnie drugi zestaw z dużym opóźnieniem (T0/T = 0,5), żeby sprawdzić, kiedy ZN zawodzi.

Elementy realistyczne, które trzeba uwzględnić w symulacji:

- **nasycenie sterowania:** sygnał u ograniczony do zakresu [0, u_max],
- **anti-windup** w części całkującej (inaczej nasycenie psuje odpowiedź),
- **różniczkowanie z filtrem** i liczone od wyjścia, a nie od uchybu (bez „kopnięcia” przy skoku wartości zadanej).

## 3. Metodologia

### 3.1 Symulacja

- Dokładna dyskretyzacja (ZOH) członu inercyjnego, krok dt = 0,1 s, horyzont 150 s.
- Opóźnienie T0 jako bufor (kolejka) o długości T0/dt próbek.
- Regulator PID w postaci równoległej: u = Kp·e + Ki·∫e dt + Kd·de/dt.

### 3.2 Strojenie Zieglerem–Nicholsem (punkt odniesienia)

Metoda odpowiedzi skokowej (krzywej reakcji) dla modelu FOPDT:

| Regulator | Kp | Ti | Td |
|---|---|---|---|
| PID | 1,2·T / (k·T0) | 2·T0 | 0,5·T0 |

Ki = Kp/Ti, Kd = Kp·Td. Opcjonalnie dla porównania Cohen–Coon.

### 3.3 Algorytm genetyczny

| Element | Wybór |
|---|---|
| Chromosom | wektor rzeczywisty [Kp, Ki, Kd] |
| Zakresy | ustalone wokół nastaw ZN (np. od 0 do 3× ZN) |
| Populacja | 40–60 osobników |
| Liczba pokoleń | 50–100 albo zatrzymanie po braku poprawy |
| Selekcja | turniejowa (rozmiar 3) |
| Krzyżowanie | arytmetyczne lub BLX-α, prawdopodobieństwo około 0,8 |
| Mutacja | gaussowska, prawdopodobieństwo około 0,1, z przycięciem do zakresów |
| Elitaryzm | 1–2 najlepsze osobniki przechodzą bez zmian |

GA piszę samodzielnie (bez gotowej biblioteki), bo to jest istota projektu i łatwiej to obronić.

### 3.4 Funkcja celu (minimalizowana)

```
J = ITAE + w1 · max(0, przeregulowanie − 5%) + w2 · ∫u² dt
```

- ITAE = ∫ t·|e(t)| dt karze błąd, który utrzymuje się długo,
- kara za przeregulowanie powyżej 5%,
- opcjonalny koszt energii sterowania,
- układ niestabilny lub rozbiegany dostaje bardzo duże J.

W eksperymencie E4 porównuję warianty: IAE, ISE, ITAE i ITAE z karami.

### 3.5 Wskaźniki jakości

Przeregulowanie [%], czas narastania, czas ustalania (pas 2%), uchyb ustalony, IAE, ISE, ITAE, wysiłek sterowania ∫u² dt.

## 4. Eksperymenty

| Nr | Eksperyment | Co pokazuje |
|---|---|---|
| E1 | Skok wartości zadanej, obiekt nominalny, ZN kontra GA | główne porównanie jakości |
| E2 | Skok zakłócenia na wejściu obiektu w stanie ustalonym | tłumienie zakłóceń |
| E3 | Odporność: k ±10%, T ±20%, T0 +50% przy nastawach z obiektu nominalnego, z zapasem wzmocnienia i fazy (Nyquist, Bode, wykład 4) | co się dzieje, gdy model jest niedokładny |
| E4 | Różne funkcje celu (IAE, ISE, ITAE, ITAE z karami) | wpływ kryterium na nastawy |
| E5 | 10 uruchomień GA z różnymi ziarnami | powtarzalność (średnia i odchylenie J oraz nastaw) |

Wynik każdego eksperymentu: tabela wskaźników i wykres odpowiedzi (y oraz u). Dla GA dodatkowo krzywa zbieżności (najlepsze i średnie J w kolejnych pokoleniach).

## 5. Etapy i rezultaty

Etapy odpowiadają planowi z zasad zaliczenia. Terminy uzupełnić po pierwszym spotkaniu.

### Etap 1. Temat i literatura (termin: ____)

- [ ] Zgłosić prowadzącej temat 3 i skład pary.
- [x] Zebrać źródła (10 pozycji w `literatura/bibliografia.bib`, opis w `literatura/notatki.md`):
  - Ziegler, Nichols (1942), oryginalna praca o strojeniu PID,
  - Åström, Hägglund, książka o regulatorach PID,
  - 2–3 artykuły o strojeniu PID algorytmami genetycznymi,
  - książka o algorytmach genetycznych (np. Goldberg),
  - polski podręcznik z listy z wykładu (np. Mazurek, Vogt, Żydanowicz, *Podstawy automatyki*).
- [x] Zweryfikować bibliografię skillem `citation-management` (0 błędów, DOI działają).
- [ ] Sprawdzić ISBN książek w katalogu biblioteki.
- **Rezultat:** `literatura/bibliografia.bib` i krótka notatka, co z każdego źródła wynika.

### Etap 2. Metodologia (termin: ____)

- [ ] Ustalić parametry obiektu (k, T, T0) i uzasadnić wybór stosunku T0/T.
- [ ] Ustalić funkcję celu, zakresy nastaw i parametry GA.
- [ ] Spisać plan eksperymentów E1–E5.
- **Rezultat:** rozdział „Metodologia” w raporcie, do pokazania prowadzącej.

### Etap 3. Prototyp (termin: ____)

- [x] `src/obiekt.py`: model FOPDT z opóźnieniem i nasyceniem.
- [x] `src/pid.py`: PID z anti-windupem i filtrowanym członem D.
- [x] `src/symulacja.py`: pętla zamknięta, zwraca przebiegi t, y, u, e.
- [x] `src/metryki.py`: wskaźniki jakości z punktu 3.5.
- [x] `src/czestotliwosc.py`: zapas wzmocnienia i fazy.
- [x] `src/ziegler_nichols.py`: nastawy ZN.
- [x] `src/ga.py` i `src/cel.py`: algorytm genetyczny i funkcje celu.
- [x] `src/eksperymenty.py`: uruchamia E1–E5 i zapisuje wykresy oraz tabele do `wyniki/`.
- [x] `src/testy.py`: 9 testów, m.in. 63,2% wartości ustalonej po czasie T0 + T i zgodność okresu drgań w symulacji z zapasem wzmocnienia.
- [ ] Przejrzeć kod we dwóch (każdy czyta moduły, których nie pisał).
- [x] Nasycenie sterowania: zostajemy przy u w zakresie [0, 1], czyli dwukrotnym zapasie ponad wartość ustaloną 0,5. Opisać w raporcie jako założenie realistycznego elementu wykonawczego.
- [ ] Pokazać prototyp i pierwsze wyniki prowadzącej.
- **Rezultat:** działający kod i pierwsze wykresy (zrobione, wyniki w README).

### Etap 4. Poprawki i raport (termin: ____)

- [ ] Uwzględnić uwagi prowadzącej do prototypu.
- [ ] Napisać `raport/RAPORT.md` i wygenerować PDF przez `md2pdf.py`.
- [ ] Struktura raportu: wstęp i cel, przegląd literatury, model obiektu, metodologia, eksperymenty i wyniki, dyskusja, wnioski, bibliografia.
- **Rezultat:** raport PDF.

### Etap 5. Prezentacja (termin: ____)

- [ ] 10–12 slajdów: problem, obiekt, idea GA, funkcja celu, wyniki E1 i E3, zbieżność, wnioski.
- [ ] Animacja lub GIF: odpowiedź skokowa najlepszego osobnika w kolejnych pokoleniach.
- [ ] Próba na czas.
- **Rezultat:** prezentacja (30% oceny).

## 6. Podział pracy (propozycja do uzgodnienia z Rafałem)

Projekt jest w parze, więc każda część ma właściciela, a druga osoba robi przegląd (review) jego pracy.

Prototyp jest już gotowy w całości, więc przy kodzie „właściciel” oznacza osobę, która rozumie dany moduł na tyle, żeby go obronić i rozwijać.

| Część | Przemysław | Rafał |
|---|---|---|
| Literatura | GA i strojenie PID algorytmami ewolucyjnymi | PID i metoda Zieglera–Nicholsa |
| Kod | `ga.py`, `cel.py`, `eksperymenty.py` | `obiekt.py`, `pid.py`, `symulacja.py`, `metryki.py`, `czestotliwosc.py`, `ziegler_nichols.py` |
| Eksperymenty | E4, E5 | E1, E2, E3 |
| Raport | metodologia GA, wyniki, wnioski | wstęp, literatura, model obiektu i PID |
| Prezentacja | GA i zbieżność | problem, obiekt, porównanie z ZN |

Kolejność ma znaczenie: symulacja i metryki (Rafał) muszą działać, zanim ruszy GA, bo GA wywołuje symulację w funkcji celu. Najpierw trzeba więc uzgodnić wspólny interfejs, np. `symuluj(Kp, Ki, Kd, obiekt) -> (t, y, u, e)`.

Wspólne repozytorium Git (np. GitHub) ułatwi pracę we dwóch.

## 7. Struktura folderu

```
projekt-pid-ga/
├── PLAN.md              ten plik
├── README.md            uruchomienie, opis modułów, pierwsze wyniki
├── requirements.txt
├── literatura/          bibliografia.bib i notatki
├── src/                 kod (Python 3.13, numpy, scipy, matplotlib)
├── wyniki/              wykresy PNG i tabele CSV z eksperymentów
├── raport/              RAPORT.md i PDF
└── prezentacja/         slajdy
```

## 8. Ryzyka

| Ryzyko | Co z tym zrobić |
|---|---|
| GA znajduje bardzo agresywne nastawy, które działają tylko w symulacji | nasycenie sterowania, kara za ∫u², test odporności E3 |
| Funkcja celu „oszukana” przez GA (dobre J, zły przebieg) | zawsze oglądać wykres, a nie tylko liczbę J |
| Wyniki GA są losowe | stałe ziarno do wykresów i 10 uruchomień w E5 |
| Wynik „GA trochę lepszy od ZN” to słaby wniosek | pokazać też, kiedy GA nie pomaga, oraz porównać koszty (czas obliczeń) |

## 9. Do ustalenia z prowadzącą

- Terminy etapów i forma oddania raportu (PDF, repozytorium z kodem?).
- Czy model FOPDT jako obiekt wystarczy, czy ma być konkretny układ.
- Czy w raporcie trzeba zaznaczyć, kto co zrobił.
