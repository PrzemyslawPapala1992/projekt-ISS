# Literatura: do czego służy każde źródło

Wpisy BibTeX są w `bibliografia.bib`.

**Ile źródeł?** Zasady zaliczenia nie podają liczby. Przy projekcie studenckim tego typu 8–12 pozycji to rozsądny poziom. Mamy 10 i to wystarczy, jeśli każda jest faktycznie cytowana w raporcie. Lepiej mniej, ale cytowanych w konkretnym miejscu, niż długa lista „do ozdoby”.

**Weryfikacja:** 7 wpisów z DOI pobrano z CrossRef i sprawdzono skillem `citation-management` (wszystkie DOI działają). Książek Åström i Hägglund oraz Goldberg nie ma w CrossRef. Ich istnienie potwierdza OpenAlex, ale ISBN trzeba sprawdzić w katalogu biblioteki. Podręcznik Mazurka pochodzi z listy literatury z wykładu 1 i nie ma jeszcze ISBN. Imię drugiego autora zapisujemy samym inicjałem „H.”, bo listy literatury uczelni podają tylko inicjał (pełnego imienia nie potwierdziliśmy). O'Dwyera (książka, bez DOI) dodał Rafał, uzgodnione 29.11.

## PID i klasyczne strojenie

| Klucz | Źródło | Gdzie w projekcie |
|---|---|---|
| `Ziegler1942optimum` | Ziegler, Nichols (1942), oryginalna praca o strojeniu PID | wzory ZN w `ziegler_nichols.py` i rozdział 3.2 planu, punkt odniesienia dla GA |
| `Astrom2006advanced` | Åström, Hägglund (2006), *Advanced PID Control* | praktyczne elementy PID: człon D od wyjścia z filtrem, anti-windup, ograniczenia metody ZN (mały zapas stabilności) |
| `Mazurek2002podstawy` | Mazurek, Vogt, Żydanowicz (2002), *Podstawy automatyki* | podstawy po polsku: transmitancja, człon inercyjny i opóźniający, charakterystyki częstotliwościowe, zapas wzmocnienia |
| `ODwyer2009handbook` | O'Dwyer (2009), *Handbook of PI and PID Controller Tuning Rules*, wyd. 3 | FOPDT jako standardowy model procesu, reguły strojenia dla FOPDT (postać wzorów ZN), Cohen-Coon w dalszych pracach |
| `Graham1953synthesis` | Graham, Lathrop (1953), kryteria całkowe | uzasadnienie kryterium ITAE w funkcji celu (`cel.py`) |

## Algorytmy genetyczne

| Klucz | Źródło | Gdzie w projekcie |
|---|---|---|
| `Goldberg1989genetic` | Goldberg (1989), klasyczny podręcznik GA | opis GA: populacja, selekcja turniejowa, krzyżowanie, mutacja, elitaryzm |
| `Eshelman1993real` | Eshelman, Schaffer (1993), kodowanie rzeczywiste | krzyżowanie BLX-α użyte w `ga.py` |

## Strojenie PID algorytmami genetycznymi

| Klucz | Źródło | Gdzie w projekcie |
|---|---|---|
| `Krohling2001design` | Krohling, Rey (2001), GA do PID z tłumieniem zakłóceń | najważniejsza praca porównawcza. Optymalizuje tłumienie zakłóceń, a my skok wartości zadanej, co wyjaśnia wynik E2 (nasz GA tłumi zakłócenie gorzej niż ZN) |
| `Jayachitra2014genetic` | Jayachitra, Vinodha (2014), GA do PID dla reaktora CSTR | przykład zastosowania na obiekcie procesowym, porównanie z klasycznymi metodami (dostęp otwarty) |
| `Joseph2022metaheuristic` | Joseph i in. (2022), przegląd metaheurystyk do strojenia PID | kontekst we wstępie: GA na tle PSO i innych metod, otwarte problemy (dostęp otwarty) |

## Do zrobienia

- [ ] Sprawdzić ISBN książek Åström i Hägglund, Goldberg oraz O'Dwyer w katalogu biblioteki, dopisać ISBN Mazurka.
- [ ] Przeczytać przynajmniej Krohling i Rey (5 stron), przegląd Joseph i in. (sekcje o GA) oraz Jayachitra i Vinodha, bo to najbliższe naszemu tematowi. Raport opisuje je ostrożnie, na podstawie tytułów i streszczeń.
- [ ] Ustalić z prowadzącą styl cytowania w raporcie (numerowany [1] czy autor–rok).
