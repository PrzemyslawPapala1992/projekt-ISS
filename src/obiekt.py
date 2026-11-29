"""Obiekt sterowania: człon inercyjny I rzędu z opóźnieniem transportowym (FOPDT).

    G(s) = k * exp(-s*T0) / (T*s + 1)
"""
from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class ObiektFOPDT:
    k: float = 2.0       # współczynnik wzmocnienia
    T: float = 20.0      # stała czasowa [s]
    T0: float = 4.0      # opóźnienie transportowe [s]
    u_min: float = 0.0   # ograniczenia sygnału sterującego (nasycenie elementu wykonawczego)
    u_max: float = 1.0

    def dyskretyzacja(self, dt: float):
        """Dokładna dyskretyzacja (ZOH) członu inercyjnego.

        y[n+1] = a*y[n] + b*u[n - d]
        Zwraca (a, b, d), gdzie d to opóźnienie w próbkach.
        """
        a = np.exp(-dt / self.T)
        b = self.k * (1.0 - a)
        d = int(round(self.T0 / dt))
        return a, b, d

    def zmien(self, **zmiany) -> "ObiektFOPDT":
        """Kopia obiektu ze zmienionymi parametrami (do testów odporności)."""
        return replace(self, **zmiany)

    def opis(self) -> str:
        return f"k={self.k:g}, T={self.T:g} s, T0={self.T0:g} s"


def odpowiedz_skokowa(obiekt: ObiektFOPDT, czas: float = 150.0, dt: float = 0.1, amplituda: float = 1.0):
    """Odpowiedź skokowa obiektu w układzie otwartym (bez regulatora i bez nasycenia)."""
    a, b, d = obiekt.dyskretyzacja(dt)
    n = int(round(czas / dt)) + 1
    t = np.arange(n) * dt
    u = np.full(n, amplituda)
    y = np.zeros(n)
    for i in range(n - 1):
        u_op = u[i - d] if i - d >= 0 else 0.0
        y[i + 1] = a * y[i] + b * u_op
    return t, y
