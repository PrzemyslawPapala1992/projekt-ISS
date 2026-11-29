---
uczelnia: AKADEMIA ŚLĄSKA
kierunek: Kierunek: Informatyka, specjalność: Aplikacje Mobilne i Platformy Internetowe
tryb: Studia I stopnia, niestacjonarne
rodzaj: RAPORT Z PROJEKTU
przedmiot: Informatyczne systemy sterowania
tytul: Strojenie regulatora PID algorytmem genetycznym
autorzy: Przemysław Papała; Rafał Siwy
prowadzacy: Prowadząca: dr inż. Joanna Chwał
miejsce: Katowice 2027
nowa_strona_rozdzial: nie
---

# Cel projektu

Celem projektu było porównanie dwóch sposobów doboru nastaw regulatora PID dla obiektu inercyjnego pierwszego rzędu z opóźnieniem: klasycznej metody Zieglera-Nicholsa (ZN) [@Ziegler1942optimum] i optymalizacji algorytmem genetycznym (GA) [@Goldberg1989genetic]. Metoda ZN jest szybka, ale daje zwykle regulację słabo tłumioną i z małym zapasem stabilności [@Astrom2006advanced]. Strojenie metodami metaheurystycznymi, w tym algorytmami genetycznymi, jest szeroko opisane w literaturze [@Joseph2022metaheuristic; @Krohling2001design; @Jayachitra2014genetic].

Chcieliśmy odpowiedzieć na cztery pytania:

1. Czy nastawy z GA dają lepszą jakość regulacji niż nastawy ZN?
2. Jak oba regulatory znoszą sytuację, w której obiekt różni się od modelu?
3. Jak wybór funkcji celu wpływa na wynik GA?
4. Czy wynik GA, który jest metodą losową, jest powtarzalny?

Badania są symulacyjne. Kod (Python, NumPy) i wyniki są w repozytorium projektu.

# Obiekt, regulator i symulacja

## Obiekt

Przyjęliśmy standardowy model procesu przemysłowego, człon inercyjny z opóźnieniem transportowym (FOPDT) [@ODwyer2009handbook; @Mazurek2002podstawy]:

$$ G(s) = k·exp(−sT~0~) / (Ts + 1),   k = 2,   T = 20 s,   T~0~ = 4 s $$ {#wz:fopdt}

Stosunek T~0~/T = 0,2 to typowy przypadek, dla którego regulator PID i metoda ZN mają sens. Sygnał sterujący ograniczyliśmy do przedziału u ∈ [0, 1]. W stanie ustalonym dla wartości zadanej r = 1 potrzeba u = 0,5, więc element wykonawczy ma dwukrotny zapas. Jest to świadome założenie: rzeczywisty element wykonawczy ma skończony zakres. Schemat układu pokazano na {rys:schemat}.

Model jest ogólny, a wielkości są bezwymiarowe, ale łatwo go zinterpretować na przykładzie podgrzewacza wody. Sterowanie u to moc grzałki jako ułamek mocy maksymalnej (0-1), a wyjście y to przyrost temperatury wody ponad temperaturę początkową. Jeśli przyjąć, że jednostka wyjścia odpowiada 10°C, to pełna moc grzałki podgrzałaby wodę o 20°C (k = 2), a zadanie regulatora polega na podgrzaniu jej o 10°C (r = 1), na przykład z 25°C do 35°C, i utrzymaniu tej temperatury. Opóźnienie T~0~ = 4 s to czas przepływu wody od grzałki do czujnika temperatury, stała T = 20 s opisuje bezwładność cieplną, a zakłócenie z eksperymentu E2 odpowiada na przykład nagłemu dopływowi zimniejszej wody. Interpretacja jest poglądowa i nie zmienia żadnych obliczeń ani wyników.

![Schemat układu regulacji](rysunki/schemat_ukladu.png){#rys:schemat width=15}

## Regulator PID

Regulator działa w postaci równoległej:

$$ u(t) = K~p~·e(t) + K~i~·∫e(τ)dτ + K~d~·de(t)/dt $$ {#wz:pid}

Zastosowaliśmy trzy praktyczne modyfikacje [@Astrom2006advanced]: człon różniczkujący liczony od wyjścia obiektu (brak skoku sterowania przy zmianie wartości zadanej), filtr członu różniczkującego o stałej T~f~ = 0,4 s oraz zabezpieczenie przed nasyceniem całki (anti-windup) przez warunkowe całkowanie.

## Symulacja i testy

Obiekt zdyskretyzowaliśmy dokładnie (ekstrapolator zerowego rzędu) z krokiem 0,1 s na horyzoncie 150 s, a opóźnienie odwzorowaliśmy buforem 40 próbek. Symulacja jest wektorowa: liczy całą populację GA w jednym przebiegu, dzięki czemu pełne strojenie trwa około 3 s^[Czas zmierzony na komputerze jednego z autorów. Wszystkie eksperymenty E1-E5 trwają łącznie około 50 s.]. Poprawność sprawdza 9 testów automatycznych, między innymi zgodność odpowiedzi obiektu z teorią (63,2% wartości ustalonej po czasie T~0~ + T) i zgodność symulacji wektorowej z pojedynczą.

# Metodologia

## Nastawy Zieglera-Nicholsa

Użyliśmy metody odpowiedzi skokowej, w której nastawy wynikają z parametrów modelu FOPDT^[Postać wzorów dla modelu FOPDT według [@ODwyer2009handbook].]:

$$ K~p~ = 1,2·T / (k·T~0~),   T~i~ = 2·T~0~,   T~d~ = 0,5·T~0~ $$ {#wz:zn}

Dla naszego obiektu daje to K~p~ = 3,0, K~i~ = K~p~/T~i~ = 0,375 i K~d~ = K~p~·T~d~ = 6,0.

## Algorytm genetyczny

Algorytm napisaliśmy samodzielnie. Jego parametry zestawiono w {tab:ga}. Zakres każdej nastawy to od zera do trzykrotności nastawy ZN.

Tabela: Parametry algorytmu genetycznego {#tab:ga}

| Element | Wartość |
|---|---|
| Osobnik | wektor [K~p~, K~i~, K~d~], K~p~ ∈ [0; 9], K~i~ ∈ [0; 1,125], K~d~ ∈ [0; 18] |
| Populacja i pokolenia | 50 osobników, 60 pokoleń |
| Selekcja | turniejowa, 3 osobniki |
| Krzyżowanie | BLX-α, α = 0,5, prawdopodobieństwo 0,8 [@Eshelman1993real] |
| Mutacja | gaussowska, prawdopodobieństwo 0,1 na gen, odchylenie 10% zakresu |
| Elitaryzm | 2 najlepsze osobniki przechodzą bez zmian |

## Funkcja celu i wskaźniki jakości

GA minimalizuje kryterium ITAE [@Graham1953synthesis] z karą za przeregulowanie powyżej 5%:

$$ J = ∫t·|e(t)|dt + w~1~·max(0, M~p~ − 5%) $$ {#wz:cel}

gdzie w~1~ = 10. Ocenialiśmy odpowiedź na skok wartości zadanej r = 1. Do porównania regulatorów używaliśmy wskaźników [@Mazurek2002podstawy]: przeregulowania M~p~, czasu narastania (10-90%), czasu ustalania (pasmo ±2%), wskaźników całkowych IAE, ISE i ITAE oraz zapasu wzmocnienia z charakterystyki częstotliwościowej (wartość poniżej 1 oznacza układ niestabilny).

## Plan eksperymentów

Tabela: Eksperymenty {#tab:plan}

| Nr | Co badamy | Jak |
|---|---|---|
| E1 | Skok wartości zadanej | obiekt nominalny, ZN kontra GA |
| E2 | Tłumienie zakłóceń | skok −0,2 na wejściu obiektu w t = 100 s |
| E3 | Odporność na błąd modelu | nastawy dla obiektu nominalnego, obiekt z k ±10%, T ±20%, T~0~ +50% |
| E4 | Wpływ funkcji celu | GA z kryteriami IAE, ISE, ITAE oraz ITAE z karą |
| E5 | Powtarzalność | 10 uruchomień GA z różnymi ziarnami losowania |

# Wyniki

## E1: skok wartości zadanej

Tabela: Wyniki eksperymentu E1 {#tab:e1}

| Wskaźnik | ZN | GA |
|---|---|---|
| K~p~ / K~i~ / K~d~ | 3,000 / 0,375 / 6,000 | 2,578 / 0,282 / 2,955 |
| Przeregulowanie | 4,2% | 0,5% |
| Czas narastania | 11,1 s | 11,1 s |
| Czas ustalania (±2%) | 33,4 s | 18,9 s |
| ITAE | 76,8 | 62,2 |
| Zapas wzmocnienia | 1,25 | 1,65 |

![Odpowiedź na skok wartości zadanej i sygnał sterujący](../wyniki/e1_odpowiedz.png){#rys:e1 width=13}

GA skrócił czas ustalania o 43% i zmniejszył ITAE o 19% ({tab:e1}, {rys:e1}). Czas narastania jest taki sam, bo przez pierwsze około 10 s oba sterowania są w nasyceniu (u = 1) i obiekt nie może rosnąć szybciej. Różnicę widać przy dochodzeniu do celu: ZN przestrzeliwuje i długo się uspokaja, a GA dochodzi do celu niemal bez przeregulowania. GA wybrał regulator łagodniejszy, przede wszystkim z dwa razy mniejszym K~d~.

Algorytm zbiega szybko ({rys:zbieznosc}): w losowej populacji startowej (pokolenie 0) najlepszy osobnik jest jeszcze gorszy od nastaw ZN, ale już w pokoleniu 1 je wyprzedza, a po około 6 pokoleniach praktycznie się nie zmienia.

![Zbieżność algorytmu genetycznego](../wyniki/e1_zbieznosc.png){#rys:zbieznosc width=13}

## E2: tłumienie zakłóceń

Tabela: Wyniki eksperymentu E2 {#tab:e2}

| Wskaźnik | ZN | GA |
|---|---|---|
| Maksymalne odchylenie wyjścia | 0,079 | 0,086 |
| Czas powrotu do pasma ±2% | 9,7 s | 12,2 s |

Tu ZN wypadł nieznacznie lepiej ({tab:e2}), bo ma większe wzmocnienia. Funkcja celu GA oceniała tylko skok wartości zadanej, więc tłumienia zakłóceń nie poprawiała. Krohling i Rey zwracają uwagę, że tłumienie zakłóceń trzeba osobno uwzględnić w zadaniu optymalizacji [@Krohling2001design].

## E3: odporność na błąd modelu

Tabela: Wyniki eksperymentu E3 („brak” oznacza, że przebieg nie ustalił się w 150 s) {#tab:e3}

| Wariant obiektu | Czas ustalania ZN | Czas ustalania GA | Zapas wzmocnienia ZN | Zapas wzmocnienia GA |
|---|---|---|---|---|
| nominalny | 33,4 s | 18,9 s | 1,25 | 1,65 |
| k −10% | 35,7 s | 21,7 s | 1,39 | 1,84 |
| k +10% | 31,6 s | 16,6 s | 1,14 | 1,50 |
| T −20% | brak | 26,1 s | 1,01 | 1,34 |
| T +20% | 37,0 s | 31,5 s | 1,50 | 1,97 |
| T~0~ +50% | brak | brak | 0,99 | 1,06 |

![Odpowiedzi dla obiektu nominalnego i obiektów o zmienionych parametrach](../wyniki/e3_odpornosc.png){#rys:e3 width=16}

We wszystkich wariantach GA ma większy zapas wzmocnienia, a we wszystkich, w których przebieg się ustalił, także krótszy czas ustalania ({tab:e3}, {rys:e3}). Przy T mniejszym o 20% regulator ZN jest na granicy stabilności (zapas 1,01) i jego drgania praktycznie nie gasną w ciągu 150 s. Przy opóźnieniu większym o 50% traci stabilność (zapas 0,99), a amplitudę drgań ogranicza tylko nasycenie. GA w tym wariancie pozostaje stabilny, choć drgania gasną wolno.

## E4 i E5: funkcja celu i powtarzalność

Tabela: Nastawy z GA dla różnych funkcji celu (E4) {#tab:e4}

| Funkcja celu | K~p~ | K~i~ | K~d~ | Przeregulowanie | Czas ustalania |
|---|---|---|---|---|---|
| IAE | 2,723 | 0,296 | 3,375 | 0,6% | 18,6 s |
| ISE | 3,306 | 0,408 | 4,553 | 1,5% | 18,1 s |
| ITAE | 2,612 | 0,284 | 3,076 | 0,5% | 18,8 s |
| ITAE z karą | 2,578 | 0,282 | 2,955 | 0,5% | 18,9 s |

Kryteria IAE, ITAE i ITAE z karą dają prawie te same nastawy ({tab:e4}). ISE daje regulator bardziej agresywny, bo kwadrat uchybu najmocniej karze duży błąd na początku przebiegu.

W E5 uruchomiliśmy GA dziesięć razy z różnymi ziarnami. Wartość funkcji celu różniła się o 0,5% (średnio 62,47 ± 0,29), a odchylenie standardowe nastaw wyniosło 4-8% ich średniej (najszerzej dla K~d~: od 2,95 do 3,72). Odpowiedzi skokowe są praktycznie nierozróżnialne, więc wynik jest powtarzalny.

# Wnioski i ograniczenia

Odpowiedzi na pytania z rozdziału 1:

1. GA daje lepszą odpowiedź na skok wartości zadanej: czas ustalania krótszy o 43%, ITAE mniejsze o 19%, przeregulowanie 0,5% zamiast 4,2%.
2. GA jest bardziej odporny na błąd modelu: zapas wzmocnienia 1,65 zamiast 1,25, stabilność zachowana przy opóźnieniu większym o 50%.
3. Funkcja celu decyduje o wyniku: GA poprawia tylko to, co ocenia. Dlatego tłumienie zakłóceń (E2) się nie poprawiło.
4. Wynik GA jest powtarzalny (rozrzut funkcji celu 0,5%), a strojenie trwa około 3 s.

Badanie ma kilka ograniczeń. Nasycenie u ∈ [0, 1] wyrównuje początek odpowiedzi i zmniejsza różnice w E1. Badaliśmy jeden obiekt i nie uwzględniliśmy szumu pomiarowego. Wyniki są wyłącznie symulacyjne. Naturalnym rozszerzeniem jest funkcja celu obejmująca jednocześnie skok wartości zadanej i zakłócenie oraz optymalizacja dla kilku wariantów obiektu naraz.

#! Bibliografia

[[BIBLIOGRAFIA]]
