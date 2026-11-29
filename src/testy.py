"""Testy poprawności. Uruchomienie: python src/testy.py (albo pytest src/testy.py)."""
import numpy as np

import metryki
from cel import zrob_funkcje_celu
from ga import ParametryGA, optymalizuj
from obiekt import ObiektFOPDT, odpowiedz_skokowa
from symulacja import symuluj
from ziegler_nichols import nastawy_zn

OBIEKT = ObiektFOPDT()


def test_odpowiedz_skokowa_obiektu():
    """Po czasie T0 + T wyjście osiąga 63,2% wartości ustalonej k, a przed T0 stoi w zerze."""
    t, y = odpowiedz_skokowa(OBIEKT, czas=200.0)
    i_T0 = int(round(OBIEKT.T0 / 0.1))
    i_T = int(round((OBIEKT.T0 + OBIEKT.T) / 0.1))
    assert np.allclose(y[: i_T0 + 1], 0.0)
    assert abs(y[i_T] - 0.632 * OBIEKT.k) < 0.01
    assert abs(y[-1] - OBIEKT.k) < 0.01


def test_nastawy_zn():
    Kp, Ki, Kd = nastawy_zn(OBIEKT)
    assert np.allclose([Kp, Ki, Kd], [3.0, 0.375, 6.0])


def test_symulacja_wektorowa_rowna_skalarnej():
    Kp = np.array([1.0, 2.0, 0.5])
    Ki = np.array([0.1, 0.2, 0.05])
    Kd = np.array([2.0, 0.0, 1.0])
    razem = symuluj(Kp, Ki, Kd, OBIEKT)
    for j in range(3):
        osobno = symuluj(Kp[j], Ki[j], Kd[j], OBIEKT)
        assert np.allclose(razem.y[:, j], osobno.y)
        assert np.allclose(razem.u[:, j], osobno.u)


def test_brak_uchybu_ustalonego_i_nasycenie():
    p = symuluj(*nastawy_zn(OBIEKT), OBIEKT)
    assert metryki.uchyb_ustalony(p) < 1e-3          # człon I usuwa uchyb ustalony
    assert p.u.min() >= OBIEKT.u_min - 1e-12          # sterowanie w granicach
    assert p.u.max() <= OBIEKT.u_max + 1e-12


def test_zaklocenie_jest_kompensowane():
    p = symuluj(*nastawy_zn(OBIEKT), OBIEKT, czas=250.0, zaklocenie=(150.0, -0.2))
    assert metryki.uchyb_ustalony(p) < 1e-3


def test_metryki_na_znanym_przebiegu():
    from symulacja import Przebieg
    t = np.linspace(0, 10, 1001)
    y = np.where(t < 1, 0.0, 1.0)   # idealny skok w chwili 1 s
    p = Przebieg(t, y, np.zeros_like(t), 1.0 - y, 1.0)
    assert abs(metryki.iae(p) - 1.0) < 0.01
    assert metryki.przeregulowanie(p) == 0.0
    assert abs(metryki.czas_ustalania(p) - 1.0) < 0.02


def test_ga_znajduje_minimum():
    cel_xy = np.array([1.0, -2.0, 0.5])
    f = lambda pop: ((pop - cel_xy) ** 2).sum(axis=1)
    wynik = optymalizuj(f, np.array([[-5, 5]] * 3), ParametryGA(pokolenia=80), ziarno=1)
    assert np.allclose(wynik.najlepszy, cel_xy, atol=0.05)
    assert all(np.diff(wynik.historia_najlepszy) <= 1e-12)   # elitaryzm: najlepszy nie pogarsza się


def test_ga_poprawia_zn():
    f = zrob_funkcje_celu(OBIEKT)
    zn = np.array([nastawy_zn(OBIEKT)])
    from cel import granice_wokol
    wynik = optymalizuj(f, granice_wokol(nastawy_zn(OBIEKT)), ParametryGA(pokolenia=20), ziarno=0)
    assert wynik.J_najlepszy < f(zn)[0]


def test_zapas_wzmocnienia_zgodny_z_symulacja():
    """Zapas wzmocnienia ~1 (granica stabilności) daje w symulacji niegasnące drgania
    o okresie zgodnym z okresem krytycznym z charakterystyki częstotliwościowej."""
    from czestotliwosc import zapasy
    ob = OBIEKT.zmien(T=16.0)
    zn = nastawy_zn(OBIEKT)
    z = zapasy(*zn, ob)
    assert abs(z["zapas_wzmocnienia"] - 1.0) < 0.05

    p = symuluj(*zn, ob, czas=300.0)
    koniec = p.t > 150
    e = p.e[koniec]
    zera = np.flatnonzero(np.diff(np.sign(e)) != 0)
    okres = 2 * np.mean(np.diff(p.t[koniec][zera]))
    assert abs(okres - z["okres_drgan_krytycznych_s"]) < 1.0
    assert np.abs(e).max() > 0.01   # drgania nie wygasły


if __name__ == "__main__":
    testy = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for nazwa, test in testy:
        test()
        print(f"OK   {nazwa}")
    print(f"\nWszystkie testy przeszły ({len(testy)}).")
