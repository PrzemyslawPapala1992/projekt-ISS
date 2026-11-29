"""Wskaźniki jakości regulacji dla odpowiedzi na skok wartości zadanej.

Każda funkcja przyjmuje Przebieg z jednym albo z N wariantami (wtedy zwraca wektor).
"""
import numpy as np

from symulacja import Przebieg


def _calka(f: np.ndarray, t: np.ndarray) -> np.ndarray:
    return np.trapezoid(f, t, axis=0)


def iae(p: Przebieg):
    return _calka(np.abs(p.e), p.t)


def ise(p: Przebieg):
    return _calka(p.e ** 2, p.t)


def itae(p: Przebieg):
    t = p.t if p.e.ndim == 1 else p.t[:, None]
    return _calka(t * np.abs(p.e), p.t)


def wysilek(p: Przebieg):
    """Energia sterowania: całka z u^2."""
    return _calka(p.u ** 2, p.t)


def przeregulowanie(p: Przebieg):
    """Przeregulowanie w % wartości zadanej (0, gdy go nie ma)."""
    return np.maximum(0.0, (p.y.max(axis=0) - p.r) / p.r * 100.0)


def uchyb_ustalony(p: Przebieg):
    """Średni |uchyb| z ostatnich 5% horyzontu."""
    n = max(1, len(p.t) // 20)
    return np.abs(p.e[-n:]).mean(axis=0)


def czas_narastania(p: Przebieg):
    """Czas od 10% do 90% wartości zadanej (nan, gdy nie osiągnięto)."""
    return _pierwsze_przekroczenie(p, 0.9) - _pierwsze_przekroczenie(p, 0.1)


def czas_ustalania(p: Przebieg, pas: float = 0.02):
    """Chwila, od której y zostaje w pasie ±pas wokół r (nan, gdy nie wchodzi do pasa)."""
    poza = np.abs(p.e) > pas * abs(p.r)
    if poza.ndim == 1:
        poza = poza[:, None]
    wynik = np.full(poza.shape[1], np.nan)
    for j in range(poza.shape[1]):
        idx = np.flatnonzero(poza[:, j])
        if len(idx) == 0:
            wynik[j] = 0.0
        elif idx[-1] < len(p.t) - 1:
            wynik[j] = p.t[idx[-1] + 1]
    return wynik[0] if p.e.ndim == 1 else wynik


def _pierwsze_przekroczenie(p: Przebieg, ulamek: float):
    y = p.y if p.y.ndim == 2 else p.y[:, None]
    ponad = y >= ulamek * p.r
    wynik = np.where(ponad.any(axis=0), p.t[ponad.argmax(axis=0)], np.nan)
    return wynik[0] if p.y.ndim == 1 else wynik


def wszystkie(p: Przebieg) -> dict:
    """Komplet wskaźników dla jednego przebiegu (do tabel)."""
    return {
        "przeregulowanie_%": float(przeregulowanie(p)),
        "czas_narastania_s": float(czas_narastania(p)),
        "czas_ustalania_s": float(czas_ustalania(p)),
        "uchyb_ustalony": float(uchyb_ustalony(p)),
        "IAE": float(iae(p)),
        "ISE": float(ise(p)),
        "ITAE": float(itae(p)),
        "wysilek": float(wysilek(p)),
    }
