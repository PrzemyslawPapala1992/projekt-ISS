"""Algorytm genetyczny z kodowaniem rzeczywistym (minimalizacja).

- selekcja turniejowa,
- krzyżowanie BLX-alfa,
- mutacja gaussowska z przycięciem do granic,
- elitaryzm.

Funkcja celu dostaje całą populację naraz (macierz N x liczba_genów)
i zwraca wektor N wartości, więc ocena pokolenia to jedna symulacja wektorowa.
"""
from dataclasses import dataclass, field
from typing import Callable

import numpy as np


@dataclass
class ParametryGA:
    populacja: int = 50
    pokolenia: int = 60
    p_krzyzowania: float = 0.8
    p_mutacji: float = 0.1
    sigma_mutacji: float = 0.1     # odchylenie mutacji jako ułamek szerokości zakresu genu
    alfa_blx: float = 0.5
    turniej: int = 3
    elita: int = 2


@dataclass
class WynikGA:
    najlepszy: np.ndarray
    J_najlepszy: float
    historia_najlepszy: list = field(default_factory=list)   # najlepsze J w kolejnych pokoleniach
    historia_srednia: list = field(default_factory=list)     # mediana J w pokoleniu
    najlepsi_w_pokoleniach: list = field(default_factory=list)


def optymalizuj(funkcja_celu: Callable[[np.ndarray], np.ndarray], granice: np.ndarray,
                parametry: ParametryGA = ParametryGA(), ziarno: int | None = None) -> WynikGA:
    """granice: macierz (liczba_genów, 2) z [min, max] dla każdego genu."""
    rng = np.random.default_rng(ziarno)
    granice = np.asarray(granice, dtype=float)
    dol, gora = granice[:, 0], granice[:, 1]
    szer = gora - dol
    P = parametry
    n_genow = len(granice)

    pop = dol + rng.random((P.populacja, n_genow)) * szer
    J = funkcja_celu(pop)
    wynik = WynikGA(najlepszy=pop[J.argmin()].copy(), J_najlepszy=float(J.min()))

    for _ in range(P.pokolenia):
        kolejnosc = np.argsort(J)
        wynik.historia_najlepszy.append(float(J[kolejnosc[0]]))
        wynik.historia_srednia.append(float(np.median(J)))
        wynik.najlepsi_w_pokoleniach.append(pop[kolejnosc[0]].copy())

        elita = pop[kolejnosc[:P.elita]]
        n_dzieci = P.populacja - P.elita

        rodzice1 = pop[_turniej(J, n_dzieci, P.turniej, rng)]
        rodzice2 = pop[_turniej(J, n_dzieci, P.turniej, rng)]

        dzieci = rodzice1.copy()
        krzyzuj = rng.random(n_dzieci) < P.p_krzyzowania
        lo = np.minimum(rodzice1, rodzice2)
        hi = np.maximum(rodzice1, rodzice2)
        zakres = hi - lo
        blx = lo - P.alfa_blx * zakres + rng.random(lo.shape) * (1 + 2 * P.alfa_blx) * zakres
        dzieci[krzyzuj] = blx[krzyzuj]

        mutuj = rng.random(dzieci.shape) < P.p_mutacji
        dzieci = dzieci + mutuj * rng.normal(0.0, P.sigma_mutacji, dzieci.shape) * szer
        dzieci = np.clip(dzieci, dol, gora)

        pop = np.vstack([elita, dzieci])
        J = np.concatenate([J[kolejnosc[:P.elita]], funkcja_celu(dzieci)])

        if J.min() < wynik.J_najlepszy:
            wynik.J_najlepszy = float(J.min())
            wynik.najlepszy = pop[J.argmin()].copy()

    wynik.historia_najlepszy.append(float(J.min()))
    wynik.historia_srednia.append(float(np.median(J)))
    wynik.najlepsi_w_pokoleniach.append(pop[J.argmin()].copy())
    return wynik


def _turniej(J: np.ndarray, ile: int, rozmiar: int, rng) -> np.ndarray:
    """Indeksy zwycięzców ile turniejów, każdy między rozmiar losowymi osobnikami."""
    uczestnicy = rng.integers(0, len(J), size=(ile, rozmiar))
    return uczestnicy[np.arange(ile), J[uczestnicy].argmin(axis=1)]
