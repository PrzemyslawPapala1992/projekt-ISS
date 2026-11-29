"""Zapasy stabilności z charakterystyki częstotliwościowej układu otwartego (wykład 4).

    L(jω) = C(jω) * G(jω),   C(s) = Kp + Ki/s + Kd*s/(Tf*s + 1)

Zapas wzmocnienia: 1/|L| przy fazie −180°. Wartość < 1 oznacza układ zamknięty niestabilny.
Zapas fazy: 180° + arg L przy |L| = 1.
Liczone dla układu liniowego (bez nasycenia), więc opisują zachowanie przy małych odchyleniach.
"""
import numpy as np

from obiekt import ObiektFOPDT
from pid import PID

_OMEGI = np.logspace(-3, 1.5, 40000)


def transmitancja_otwarta(w, Kp, Ki, Kd, obiekt: ObiektFOPDT, Tf: float = None):
    Tf = PID.TF_DOMYSLNE if Tf is None else Tf
    s = 1j * w
    C = Kp + Ki / s + Kd * s / (Tf * s + 1)
    G = obiekt.k * np.exp(-s * obiekt.T0) / (obiekt.T * s + 1)
    return C * G


def zapasy(Kp, Ki, Kd, obiekt: ObiektFOPDT) -> dict:
    L = transmitancja_otwarta(_OMEGI, Kp, Ki, Kd, obiekt)
    faza = np.unwrap(np.angle(L))
    modul = np.abs(L)

    i180 = np.flatnonzero(faza < -np.pi)
    zw = 1.0 / modul[i180[0]] if len(i180) else np.inf
    w180 = _OMEGI[i180[0]] if len(i180) else np.nan

    i1 = np.flatnonzero(modul < 1.0)
    zf = np.degrees(np.pi + faza[i1[0]]) if len(i1) else np.inf

    return {
        "zapas_wzmocnienia": float(zw),
        "zapas_wzmocnienia_dB": float(20 * np.log10(zw)),
        "zapas_fazy_deg": float(zf),
        "okres_drgan_krytycznych_s": float(2 * np.pi / w180),
    }
