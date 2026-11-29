"""Dyskretny regulator PID, liczony naraz dla wielu zestawów nastaw (wektorowo).

    u = Kp*e + Ki*całka(e) + Kd*d(-y)/dt

- człon D liczony od wyjścia y, a nie od uchybu e, więc skok wartości zadanej
  nie daje "kopnięcia" sterowania,
- człon D z filtrem inercyjnym o stałej Tf (dyskretyzacja wsteczna, stabilna dla każdego Tf),
- anti-windup przez warunkowe całkowanie: całka stoi, gdy sterowanie jest w nasyceniu
  i uchyb pcha je dalej w tę samą stronę.
"""
import numpy as np


class PID:
    TF_DOMYSLNE = 0.4   # stała czasowa filtru członu D [s]

    def __init__(self, Kp, Ki, Kd, dt: float, u_min: float, u_max: float, Tf: float = TF_DOMYSLNE):
        self.Kp = np.atleast_1d(np.asarray(Kp, dtype=float))
        self.Ki = np.atleast_1d(np.asarray(Ki, dtype=float))
        self.Kd = np.atleast_1d(np.asarray(Kd, dtype=float))
        self.dt = dt
        self.u_min = u_min
        self.u_max = u_max
        self.Tf = Tf
        n = np.broadcast(self.Kp, self.Ki, self.Kd).shape
        self.calka = np.zeros(n)
        self.D = np.zeros(n)
        self.y_poprz = None

    def krok(self, r: float, y: np.ndarray) -> np.ndarray:
        e = r - y
        P = self.Kp * e

        if self.y_poprz is None:
            self.y_poprz = y.copy()
        dy = y - self.y_poprz
        self.y_poprz = y.copy()
        self.D = (self.Tf * self.D - self.Kd * dy) / (self.Tf + self.dt)

        u_bez_ogr = P + self.Ki * self.calka + self.D
        u = np.clip(u_bez_ogr, self.u_min, self.u_max)

        nasycenie = ((u_bez_ogr > self.u_max) & (e > 0)) | ((u_bez_ogr < self.u_min) & (e < 0))
        self.calka = np.where(nasycenie, self.calka, self.calka + e * self.dt)
        return u
