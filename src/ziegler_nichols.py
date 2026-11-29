"""Nastawy PID metodą Zieglera–Nicholsa (odpowiedź skokowa, model FOPDT).

    Kp = 1.2 * T / (k * T0),   Ti = 2 * T0,   Td = 0.5 * T0
    Ki = Kp / Ti,              Kd = Kp * Td
"""
from obiekt import ObiektFOPDT


def nastawy_zn(obiekt: ObiektFOPDT) -> tuple[float, float, float]:
    Kp = 1.2 * obiekt.T / (obiekt.k * obiekt.T0)
    Ti = 2.0 * obiekt.T0
    Td = 0.5 * obiekt.T0
    return Kp, Kp / Ti, Kp * Td
