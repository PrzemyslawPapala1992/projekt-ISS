"""Funkcje celu dla GA: oceniają nastawy PID na podstawie symulacji odpowiedzi skokowej.

Główna funkcja celu (z PLAN.md):

    J = ITAE + w1 * max(0, przeregulowanie - 5%) + w2 * całka(u^2)
"""
import numpy as np

import metryki
from obiekt import ObiektFOPDT
from symulacja import symuluj

W_PRZEREG = 10.0     # kara za każdy % przeregulowania ponad dopuszczalne
PRZEREG_DOP = 5.0    # dopuszczalne przeregulowanie [%]
W_WYSILEK = 0.0      # waga energii sterowania (0 = nie liczymy)

KRYTERIA = ("IAE", "ISE", "ITAE", "ITAE+kary")


def zrob_funkcje_celu(obiekt: ObiektFOPDT, kryterium: str = "ITAE+kary"):
    """Zwraca funkcję f(populacja N x 3) -> wektor J dla danego obiektu i kryterium."""
    if kryterium not in KRYTERIA:
        raise ValueError(f"nieznane kryterium {kryterium!r}, dostępne: {KRYTERIA}")

    def f(pop: np.ndarray) -> np.ndarray:
        p = symuluj(pop[:, 0], pop[:, 1], pop[:, 2], obiekt)
        if kryterium == "IAE":
            return metryki.iae(p)
        if kryterium == "ISE":
            return metryki.ise(p)
        J = metryki.itae(p)
        if kryterium == "ITAE+kary":
            J = J + W_PRZEREG * np.maximum(0.0, metryki.przeregulowanie(p) - PRZEREG_DOP)
            J = J + W_WYSILEK * metryki.wysilek(p)
        return J

    return f


def granice_wokol(nastawy: tuple[float, float, float], krotnosc: float = 3.0) -> np.ndarray:
    """Zakres przeszukiwania [0, krotnosc * nastawa] dla Kp, Ki, Kd."""
    return np.array([[0.0, krotnosc * x] for x in nastawy])
