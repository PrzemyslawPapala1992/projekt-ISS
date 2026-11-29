"""Eksperymenty E1–E5 z PLAN.md. Wykresy PNG i tabele CSV trafiają do wyniki/.

Uruchomienie (z folderu projektu):
    python src/eksperymenty.py            wszystkie eksperymenty
    python src/eksperymenty.py E1 E3      wybrane
    python src/eksperymenty.py --szybko   mniej pokoleń, do szybkiego sprawdzenia
"""
import argparse
import csv
import json
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import metryki
from cel import KRYTERIA, granice_wokol, zrob_funkcje_celu
from czestotliwosc import zapasy
from ga import ParametryGA, optymalizuj
from obiekt import ObiektFOPDT
from symulacja import symuluj
from ziegler_nichols import nastawy_zn

WYNIKI = Path(__file__).resolve().parent.parent / "wyniki"
OBIEKT = ObiektFOPDT()
ZIARNO = 0
KOLOR = {"ZN": "#d95f02", "GA": "#1b62b3"}

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})


# ---------- pomocnicze ----------

def zapisz_csv(nazwa: str, wiersze: list[dict]):
    with open(WYNIKI / nazwa, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(wiersze[0].keys()))
        w.writeheader()
        for wiersz in wiersze:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in wiersz.items()})


def zapisz_wykres(fig, nazwa: str):
    fig.tight_layout()
    fig.savefig(WYNIKI / nazwa)
    plt.close(fig)
    print(f"     zapisano wyniki/{nazwa}")


def sek(x: float) -> str:
    """Czas do wypisania: 'brak', gdy przebieg nie ustalił się w horyzoncie symulacji."""
    return "brak" if np.isnan(x) else f"{x:.1f} s"


def nastawy_slownik(n) -> dict:
    return {"Kp": float(n[0]), "Ki": float(n[1]), "Kd": float(n[2])}


def uruchom_ga(obiekt, kryterium, parametry, ziarno):
    zn = nastawy_zn(obiekt)
    f = zrob_funkcje_celu(obiekt, kryterium)
    return optymalizuj(f, granice_wokol(zn), parametry, ziarno), f


def wykres_odpowiedzi(przebiegi: dict, tytul: str, nazwa: str, zaklocenie_t=None):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True, height_ratios=[2, 1])
    for etykieta, (p, kolor) in przebiegi.items():
        ax1.plot(p.t, p.y, color=kolor, label=etykieta)
        ax2.plot(p.t, p.u, color=kolor)
    ax1.axhline(p.r, color="k", ls="--", lw=1, label="wartość zadana")
    if zaklocenie_t is not None:
        for ax in (ax1, ax2):
            ax.axvline(zaklocenie_t, color="gray", ls=":", lw=1)
    ax1.set_ylabel("wyjście y")
    ax1.set_title(tytul)
    ax1.legend()
    ax2.set_ylabel("sterowanie u")
    ax2.set_xlabel("czas [s]")
    zapisz_wykres(fig, nazwa)


# ---------- eksperymenty ----------

def e1(parametry) -> np.ndarray:
    """Skok wartości zadanej, obiekt nominalny: ZN kontra GA."""
    print("E1: porównanie ZN i GA na obiekcie nominalnym")
    zn = np.array(nastawy_zn(OBIEKT))
    t0 = time.perf_counter()
    wynik, f = uruchom_ga(OBIEKT, "ITAE+kary", parametry, ZIARNO)
    czas_ga = time.perf_counter() - t0
    ga = wynik.najlepszy

    p_zn = symuluj(*zn, OBIEKT)
    p_ga = symuluj(*ga, OBIEKT)
    wiersze = []
    for nazwa, n, p in (("ZN", zn, p_zn), ("GA", ga, p_ga)):
        wiersze.append({"regulator": nazwa, **nastawy_slownik(n), "J": float(f(n[None, :])[0]), **metryki.wszystkie(p)})
        print(f"     {nazwa}: Kp={n[0]:.3f} Ki={n[1]:.4f} Kd={n[2]:.3f}  "
              f"przeregulowanie={wiersze[-1]['przeregulowanie_%']:.1f}%  "
              f"t_ust={sek(wiersze[-1]['czas_ustalania_s'])}  ITAE={wiersze[-1]['ITAE']:.1f}")
    print(f"     czas działania GA: {czas_ga:.1f} s")
    zapisz_csv("e1_wskazniki.csv", wiersze)

    wykres_odpowiedzi({"Ziegler–Nichols": (p_zn, KOLOR["ZN"]), "algorytm genetyczny": (p_ga, KOLOR["GA"])},
                      f"E1: odpowiedź na skok wartości zadanej ({OBIEKT.opis()})", "e1_odpowiedz.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    pok = np.arange(len(wynik.historia_najlepszy))
    ax.plot(pok, wynik.historia_najlepszy, color=KOLOR["GA"], label="najlepszy osobnik")
    ax.plot(pok, wynik.historia_srednia, color="gray", ls="--", label="mediana populacji")
    ax.axhline(wiersze[0]["J"], color=KOLOR["ZN"], ls=":", label="nastawy ZN")
    ax.set_yscale("log")
    ax.set_xlabel("pokolenie")
    ax.set_ylabel("funkcja celu J (ITAE + kary)")
    ax.set_title("E1: zbieżność algorytmu genetycznego")
    ax.legend()
    zapisz_wykres(fig, "e1_zbieznosc.png")

    with open(WYNIKI / "nastawy.json", "w", encoding="utf-8") as fp:
        json.dump({"obiekt": OBIEKT.opis(), "ZN": nastawy_slownik(zn), "GA": nastawy_slownik(ga)}, fp, indent=2)
    return ga


def e2(ga: np.ndarray):
    """Skok zakłócenia na wejściu obiektu w stanie ustalonym."""
    print("E2: tłumienie zakłócenia")
    t_z, d = 100.0, -0.2
    zn = np.array(nastawy_zn(OBIEKT))
    przebiegi, wiersze = {}, []
    for nazwa, n in (("ZN", zn), ("GA", ga)):
        p = symuluj(*n, OBIEKT, czas=220.0, zaklocenie=(t_z, d))
        po = p.t >= t_z
        odchyl = np.abs(p.e[po])
        powrot = np.flatnonzero(odchyl > 0.02)
        wiersze.append({
            "regulator": nazwa,
            "max_odchylenie": float(odchyl.max()),
            "IAE_po_zakloceniu": float(np.trapezoid(odchyl, p.t[po])),
            "czas_powrotu_s": float(p.t[po][powrot[-1] + 1] - t_z) if len(powrot) else 0.0,
        })
        print(f"     {nazwa}: max odchylenie={wiersze[-1]['max_odchylenie']:.3f}  "
              f"powrót do ±2% po {wiersze[-1]['czas_powrotu_s']:.1f} s")
        przebiegi["Ziegler–Nichols" if nazwa == "ZN" else "algorytm genetyczny"] = (p, KOLOR[nazwa])
    zapisz_csv("e2_zaklocenie.csv", wiersze)
    wykres_odpowiedzi(przebiegi, f"E2: skok zakłócenia {d:+g} na wejściu obiektu w t = {t_z:g} s",
                      "e2_zaklocenie.png", zaklocenie_t=t_z)


def e3(ga: np.ndarray):
    """Odporność: nastawy dobrane dla obiektu nominalnego, obiekt z błędnymi parametrami."""
    print("E3: odporność na niedokładny model")
    warianty = {
        "nominalny": OBIEKT,
        "k −10%": OBIEKT.zmien(k=OBIEKT.k * 0.9),
        "k +10%": OBIEKT.zmien(k=OBIEKT.k * 1.1),
        "T −20%": OBIEKT.zmien(T=OBIEKT.T * 0.8),
        "T +20%": OBIEKT.zmien(T=OBIEKT.T * 1.2),
        "T0 +50%": OBIEKT.zmien(T0=OBIEKT.T0 * 1.5),
    }
    zn = np.array(nastawy_zn(OBIEKT))
    fig, osie = plt.subplots(2, 3, figsize=(11, 6), sharex=True, sharey=True)
    wiersze = []
    for ax, (nazwa, ob) in zip(osie.flat, warianty.items()):
        for reg, n in (("ZN", zn), ("GA", ga)):
            p = symuluj(*n, ob)
            m = metryki.wszystkie(p)
            z = zapasy(*n, ob)
            wiersze.append({"wariant": nazwa, "regulator": reg, "przeregulowanie_%": m["przeregulowanie_%"],
                            "czas_ustalania_s": m["czas_ustalania_s"], "IAE": m["IAE"], "ITAE": m["ITAE"],
                            "zapas_wzmocnienia": z["zapas_wzmocnienia"], "zapas_fazy_deg": z["zapas_fazy_deg"]})
            ax.plot(p.t, p.y, color=KOLOR[reg], label=reg)
        ax.axhline(1.0, color="k", ls="--", lw=1)
        ax.set_title(f"{nazwa} ({ob.opis()})", fontsize=9)
    for ax in osie[1]:
        ax.set_xlabel("czas [s]")
    for ax in osie[:, 0]:
        ax.set_ylabel("wyjście y")
    osie[0, 0].legend()
    fig.suptitle("E3: odporność nastaw na błąd modelu obiektu")
    zapisz_wykres(fig, "e3_odpornosc.png")
    zapisz_csv("e3_odpornosc.csv", wiersze)
    for w in wiersze:
        print(f"     {w['wariant']:10s} {w['regulator']}: przeregulowanie={w['przeregulowanie_%']:5.1f}%  "
              f"t_ust={sek(w['czas_ustalania_s']):>8s}  IAE={w['IAE']:5.2f}  "
              f"zapas wzm.={w['zapas_wzmocnienia']:.2f}  zapas fazy={w['zapas_fazy_deg']:.0f}°")


def e4(parametry):
    """Wpływ funkcji celu na znalezione nastawy."""
    print("E4: różne funkcje celu")
    kolory = dict(zip(KRYTERIA, ["#7570b3", "#e7298a", "#66a61e", KOLOR["GA"]]))
    przebiegi, wiersze = {}, []
    for kryt in KRYTERIA:
        wynik, _ = uruchom_ga(OBIEKT, kryt, parametry, ZIARNO)
        n = wynik.najlepszy
        p = symuluj(*n, OBIEKT)
        m = metryki.wszystkie(p)
        wiersze.append({"kryterium": kryt, **nastawy_slownik(n), **m})
        przebiegi[f"GA, {kryt}"] = (p, kolory[kryt])
        print(f"     {kryt:10s}: Kp={n[0]:.3f} Ki={n[1]:.4f} Kd={n[2]:.3f}  "
              f"przeregulowanie={m['przeregulowanie_%']:.1f}%  t_ust={sek(m['czas_ustalania_s'])}")
    zapisz_csv("e4_funkcje_celu.csv", wiersze)
    wykres_odpowiedzi(przebiegi, "E4: nastawy z GA dla różnych funkcji celu", "e4_funkcje_celu.png")


def e5(parametry, ile: int = 10):
    """Powtarzalność: GA uruchomiony z różnymi ziarnami losowania."""
    print(f"E5: powtarzalność ({ile} uruchomień GA)")
    wiersze, historie = [], []
    for z in range(ile):
        wynik, _ = uruchom_ga(OBIEKT, "ITAE+kary", parametry, z)
        wiersze.append({"ziarno": z, **nastawy_slownik(wynik.najlepszy), "J": wynik.J_najlepszy})
        historie.append(wynik.historia_najlepszy)
    tab = np.array([[w["Kp"], w["Ki"], w["Kd"], w["J"]] for w in wiersze])
    sr, od = tab.mean(axis=0), tab.std(axis=0, ddof=1)
    for nazwa, s, o in zip(("Kp", "Ki", "Kd", "J"), sr, od):
        print(f"     {nazwa}: średnia={s:.4f}  odchylenie={o:.4f}  (wsp. zmienności {o / s * 100:.1f}%)")
    zapisz_csv("e5_powtarzalnosc.csv", wiersze + [
        {"ziarno": "średnia", "Kp": sr[0], "Ki": sr[1], "Kd": sr[2], "J": sr[3]},
        {"ziarno": "odchylenie", "Kp": od[0], "Ki": od[1], "Kd": od[2], "J": od[3]},
    ])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
    for h in historie:
        ax1.plot(h, color=KOLOR["GA"], alpha=0.5)
    ax1.set_yscale("log")
    ax1.set_xlabel("pokolenie")
    ax1.set_ylabel("najlepsze J")
    ax1.set_title("zbieżność w kolejnych uruchomieniach")
    for p in symuluj(tab[:, 0], tab[:, 1], tab[:, 2], OBIEKT).y.T:
        ax2.plot(np.arange(len(p)) * 0.1, p, color=KOLOR["GA"], alpha=0.5)
    ax2.axhline(1.0, color="k", ls="--", lw=1)
    ax2.set_xlabel("czas [s]")
    ax2.set_ylabel("wyjście y")
    ax2.set_title("odpowiedzi skokowe dla nastaw z każdego uruchomienia")
    fig.suptitle(f"E5: powtarzalność algorytmu genetycznego ({ile} ziaren)")
    zapisz_wykres(fig, "e5_powtarzalnosc.png")


# ---------- uruchomienie ----------

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("eksperymenty", nargs="*", default=["E1", "E2", "E3", "E4", "E5"])
    parser.add_argument("--szybko", action="store_true", help="20 pokoleń zamiast 60")
    args = parser.parse_args()
    wybrane = {e.upper() for e in args.eksperymenty}

    WYNIKI.mkdir(exist_ok=True)
    parametry = ParametryGA(pokolenia=20) if args.szybko else ParametryGA()
    print(f"Obiekt: {OBIEKT.opis()}, GA: populacja {parametry.populacja}, pokolenia {parametry.pokolenia}\n")

    ga = None
    if wybrane & {"E1", "E2", "E3"}:
        ga = e1(parametry)
    if "E2" in wybrane:
        e2(ga)
    if "E3" in wybrane:
        e3(ga)
    if "E4" in wybrane:
        e4(parametry)
    if "E5" in wybrane:
        e5(parametry)


if __name__ == "__main__":
    main()
