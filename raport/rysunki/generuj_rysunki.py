"""Rysunki do części teoretycznej raportu (zapis do raport/rysunki/).

Uruchomienie z folderu projektu:
    python raport/rysunki/generuj_rysunki.py
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU.parent.parent / "src"))
from obiekt import ObiektFOPDT, odpowiedz_skokowa  # noqa: E402

plt.rcParams.update({"font.size": 11, "figure.dpi": 150})
NIEB, POM, SZ = "#1b62b3", "#d95f02", "#333333"


def strzalka(ax, a, b, tekst=None, poz=None, **kw):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, lw=1.4, color=SZ, **kw))
    if tekst:
        ax.text(*poz, tekst, ha="center", va="bottom", fontsize=11)


def blok(ax, x, y, w, h, tekst, kolor="#e8f0fb"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=kolor, ec=SZ, lw=1.3))
    ax.text(x + w / 2, y + h / 2, tekst, ha="center", va="center", fontsize=11)


def schemat_ukladu():
    fig, ax = plt.subplots(figsize=(8.6, 2.9))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 3.2)
    ax.axis("off")
    ax.add_patch(Circle((1.6, 2.0), 0.18, fc="white", ec=SZ, lw=1.3))
    ax.text(1.32, 2.28, "+", fontsize=11)
    ax.text(1.66, 1.55, "−", fontsize=13)
    blok(ax, 2.6, 1.55, 2.0, 0.9, "Regulator PID\n$C(s)$")
    blok(ax, 5.9, 1.55, 1.4, 0.9, "Nasycenie\n$[0,\\,1]$", "#f3f3f3")
    blok(ax, 8.0, 1.55, 1.9, 0.9, "Obiekt FOPDT\n$G(s)$", "#fdeedd")
    strzalka(ax, (0.2, 2.0), (1.42, 2.0), "$r(t)$", (0.7, 2.08))
    strzalka(ax, (1.78, 2.0), (2.6, 2.0), "$e(t)$", (2.18, 2.08))
    strzalka(ax, (4.6, 2.0), (5.9, 2.0), "$u_{PID}$", (5.25, 2.08))
    strzalka(ax, (7.3, 2.0), (8.0, 2.0), "$u(t)$", (7.65, 2.08))
    ax.plot([9.9, 10.3], [2.0, 2.0], color=SZ, lw=1.4)
    strzalka(ax, (10.3, 2.0), (10.55, 2.0))
    ax.text(10.25, 2.12, "$y(t)$", ha="center", fontsize=11)
    ax.plot([10.3, 10.3, 1.6], [2.0, 0.6, 0.6], color=SZ, lw=1.4)
    strzalka(ax, (1.6, 0.6), (1.6, 1.82))
    ax.text(5.9, 0.68, "pomiar wyjścia (sprzężenie zwrotne)", ha="center", fontsize=10, color="#555555")
    fig.tight_layout()
    fig.savefig(TU / "schemat_ukladu.png")
    plt.close(fig)


def odpowiedz_obiektu():
    ob = ObiektFOPDT()
    t, y = odpowiedz_skokowa(ob, czas=120.0, dt=0.05)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(t, y, color=NIEB, lw=2.2, label="odpowiedź obiektu $y(t)$")
    ax.axhline(ob.k, color="#2e7d32", ls="--", lw=1.2)
    ax.text(104, ob.k + 0.04, "$k = 2$", color="#2e7d32")
    ax.axvline(ob.T0, color=POM, ls="--", lw=1.2)
    ax.text(ob.T0 + 1, 0.15, "$T_0 = 4$ s", color=POM)
    y63 = 0.632 * ob.k
    ax.plot([0, ob.T0 + ob.T], [y63, y63], color="#7b1fa2", ls=":", lw=1.2)
    ax.plot([ob.T0 + ob.T] * 2, [0, y63], color="#7b1fa2", ls=":", lw=1.2)
    ax.plot(ob.T0 + ob.T, y63, "o", color="#7b1fa2")
    ax.text(ob.T0 + ob.T + 2, y63 - 0.12, "63,2% po $T_0 + T = 24$ s", color="#7b1fa2")
    ax.set_xlabel("czas [s]")
    ax.set_ylabel("wyjście $y$")
    ax.set_title("Odpowiedź skokowa obiektu ($u$ = 1, bez regulatora)")
    ax.set_ylim(-0.05, 2.25)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(TU / "odpowiedz_obiektu.png")
    plt.close(fig)


def schemat_ga():
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    kroki = [
        (0.3, 4.5, "1. Losowa populacja\n50 × [$K_p, K_i, K_d$]", "#e8f0fb"),
        (3.7, 4.5, "2. Ocena: symulacja\nukładu i wartość $J$", "#ede7f6"),
        (7.1, 4.5, "3. Selekcja\nturniejowa (k = 3)", "#fff8e1"),
        (7.1, 2.3, "4. Krzyżowanie\nBLX-α (p = 0,8)", "#fdeedd"),
        (3.7, 2.3, "5. Mutacja gaussowska\n(p = 0,1 na gen)", "#fde7ea"),
        (0.3, 2.3, "6. Elitaryzm: 2 najlepsze\nprzechodzą bez zmian", "#e8f5e9"),
    ]
    for x, y, t, k in kroki:
        blok(ax, x, y, 2.6, 1.0, t, k)
    strzalka(ax, (2.9, 5.0), (3.7, 5.0))
    strzalka(ax, (6.3, 5.0), (7.1, 5.0))
    strzalka(ax, (8.4, 4.5), (8.4, 3.3))
    strzalka(ax, (7.1, 2.8), (6.3, 2.8))
    strzalka(ax, (3.7, 2.8), (2.9, 2.8))
    ax.add_patch(FancyArrowPatch((1.6, 3.3), (3.9, 4.5), connectionstyle="arc3,rad=-0.25",
                                 arrowstyle="-|>", mutation_scale=14, lw=1.4, color=SZ))
    ax.text(2.0, 3.65, "nowe pokolenie", fontsize=10, color="#555555", rotation=0)
    blok(ax, 2.2, 0.35, 5.6, 0.9, "Po 60 pokoleniach: najlepszy osobnik = nastawy regulatora", "#f3f3f3")
    strzalka(ax, (1.6, 2.3), (2.6, 1.25))
    fig.tight_layout()
    fig.savefig(TU / "schemat_ga.png")
    plt.close(fig)


if __name__ == "__main__":
    schemat_ukladu()
    odpowiedz_obiektu()
    schemat_ga()
    print("zapisano: schemat_ukladu.png, odpowiedz_obiektu.png, schemat_ga.png")
