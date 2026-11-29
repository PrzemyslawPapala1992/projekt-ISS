# Strojenie regulatora PID algorytmem genetycznym

Projekt z przedmiotu Wstęp do informatycznych systemów sterowania.
Autorzy: Przemysław Papała, Rafał Siwy. Plan projektu jest w [PLAN.md](PLAN.md).

## Uruchomienie

```
pip install -r requirements.txt
python src/testy.py
python src/eksperymenty.py
```

- `python src/eksperymenty.py` uruchamia E1–E5 (około 50 s) i zapisuje wykresy PNG oraz tabele CSV do `wyniki/`.
- `python src/eksperymenty.py E1 E3` uruchamia tylko wybrane eksperymenty.
- `python src/eksperymenty.py --szybko` liczy 20 pokoleń zamiast 60 (do szybkiego sprawdzenia).

## Raport (`raport/`)

Raport z projektu (zgodnie z zasadami zaliczenia): `raport/raport.docx` (oraz `raport/raport.pdf`). Treść jest w `raport/raport.md`, literatura w `literatura/bibliografia.bib`.

```
cd raport
npm install                 # raz, instaluje bibliotekę docx
node generuj_docx.js        # raport.md -> raport.docx
python rysunki/generuj_rysunki.py   # (z folderu projektu) rysunki do części teoretycznej
```

## Moduły (`src/`)

| Plik | Zawartość |
|---|---|
| `obiekt.py` | obiekt FOPDT k·e^(−sT0)/(Ts+1), dokładna dyskretyzacja, odpowiedź skokowa w układzie otwartym |
| `pid.py` | dyskretny PID: D od wyjścia z filtrem, anti-windup przez warunkowe całkowanie |
| `symulacja.py` | pętla zamknięta, wspólny interfejs `symuluj(Kp, Ki, Kd, obiekt) -> Przebieg(t, y, u, e)` |
| `metryki.py` | przeregulowanie, czas narastania i ustalania, uchyb ustalony, IAE, ISE, ITAE, wysiłek sterowania |
| `czestotliwosc.py` | zapas wzmocnienia i fazy z charakterystyki częstotliwościowej układu otwartego |
| `ziegler_nichols.py` | nastawy metodą Zieglera–Nicholsa (odpowiedź skokowa) |
| `ga.py` | algorytm genetyczny: turniej, krzyżowanie BLX-α, mutacja gaussowska, elitaryzm |
| `cel.py` | funkcje celu: IAE, ISE, ITAE, ITAE z karą za przeregulowanie |
| `eksperymenty.py` | eksperymenty E1–E5 |
| `testy.py` | testy poprawności (9 testów) |

Symulacja jest wektorowa: `symuluj` przyjmuje wektory nastaw i liczy całą populację GA w jednym przebiegu pętli czasu. Dzięki temu jedno uruchomienie GA (50 osobników, 60 pokoleń) trwa około 3 s.

## Pierwsze wyniki (obiekt k = 2, T = 20 s, T0 = 4 s, u w zakresie [0, 1])

| | Kp | Ki | Kd | przeregulowanie | czas ustalania (2%) | ITAE | zapas wzmocnienia |
|---|---|---|---|---|---|---|---|
| Ziegler–Nichols | 3,000 | 0,375 | 6,000 | 4,2% | 33,4 s | 76,8 | 1,25 |
| algorytm genetyczny | 2,578 | 0,282 | 2,955 | 0,5% | 18,9 s | 62,2 | 1,65 |

- **E1:** GA skraca czas ustalania o 43% i zmniejsza ITAE o 19%.
- **E2:** zakłócenie GA tłumi trochę gorzej niż ZN (odchylenie 0,086 wobec 0,079, powrót po 12,2 s wobec 9,7 s), bo funkcja celu oceniała tylko skok wartości zadanej.
- **E3:** GA ma większy zapas wzmocnienia, więc lepiej znosi błąd modelu. Przy T −20% ZN jest na granicy stabilności (zapas 1,01, niegasnące drgania), a przy T0 +50% traci stabilność (0,99). GA przy T0 +50% ma zapas 1,06 i drgania gasną powoli.
- **E4:** IAE, ITAE i ITAE z karami dają prawie te same nastawy. ISE daje regulator bardziej agresywny i słabiej tłumiony.
- **E5:** 10 uruchomień z różnymi ziarnami: rozrzut J to 0,5%, a nastaw 4–8%. Algorytm zbiega w około 10 pokoleniach.

**Uwaga do interpretacji:** przez pierwsze ~10 s sterowanie stoi na nasyceniu u = 1 (dwa razy więcej niż wartość ustalona 0,5). W tej fazie narastanie jest takie samo dla obu regulatorów, a różnice widać dopiero przy dochodzeniu do wartości zadanej. Nasycenie łagodzi też typowe dla ZN duże przeregulowanie. Ograniczenie u ≤ 1 jest świadomym założeniem projektu: rzeczywisty element wykonawczy ma skończony zakres.
