"""Symulacja zamkniętego układu regulacji: PID + obiekt FOPDT.

Wspólny interfejs projektu:

    symuluj(Kp, Ki, Kd, obiekt) -> Przebieg(t, y, u, e)

Kp, Ki, Kd mogą być liczbami albo wektorami o długości N (np. cała populacja GA).
Wtedy y, u, e mają kształt (liczba_próbek, N) i wszystkie warianty liczą się naraz.
"""
from dataclasses import dataclass

import numpy as np

from obiekt import ObiektFOPDT
from pid import PID

DT = 0.1        # krok symulacji [s]
CZAS = 150.0    # horyzont symulacji [s]


@dataclass
class Przebieg:
    t: np.ndarray
    y: np.ndarray   # wyjście obiektu
    u: np.ndarray   # sygnał sterujący (po nasyceniu)
    e: np.ndarray   # uchyb r - y
    r: float        # wartość zadana

    def kolumna(self, i: int) -> "Przebieg":
        """Przebieg dla jednego zestawu nastaw z symulacji wektorowej."""
        if self.y.ndim == 1:
            return self
        return Przebieg(self.t, self.y[:, i], self.u[:, i], self.e[:, i], self.r)


def symuluj(Kp, Ki, Kd, obiekt: ObiektFOPDT, czas: float = CZAS, dt: float = DT,
            r: float = 1.0, zaklocenie: tuple[float, float] | None = None) -> Przebieg:
    """Odpowiedź układu zamkniętego na skok wartości zadanej r w chwili t = 0.

    zaklocenie = (t_z, wartosc): skok zakłócenia na wejściu obiektu od chwili t_z
    (np. wartosc < 0 to dodatkowy odpływ, który regulator musi skompensować).
    """
    a, b, d = obiekt.dyskretyzacja(dt)
    pid = PID(Kp, Ki, Kd, dt, obiekt.u_min, obiekt.u_max)
    N = pid.calka.shape[0]
    n = int(round(czas / dt)) + 1
    t = np.arange(n) * dt

    y = np.zeros((n, N))
    u = np.zeros((n, N))
    bufor = np.zeros((max(d, 1), N))   # opóźnienie transportowe jako bufor cykliczny

    for i in range(n):
        u[i] = pid.krok(r, y[i])
        if d > 0:
            u_op = bufor[i % d].copy()   # sterowanie sprzed d próbek
            bufor[i % d] = u[i]
        else:
            u_op = u[i]
        if zaklocenie is not None and t[i] >= zaklocenie[0]:
            u_op = u_op + zaklocenie[1]
        if i + 1 < n:
            y[i + 1] = a * y[i] + b * u_op

    e = r - y
    skalar = np.ndim(Kp) == 0 and np.ndim(Ki) == 0 and np.ndim(Kd) == 0
    if skalar:
        y, u, e = y[:, 0], u[:, 0], e[:, 0]
    return Przebieg(t, y, u, e, r)
