"""Style commun des figures : une seule palette, des marques fines, des libellés directs."""

import matplotlib as mpl
import matplotlib.pyplot as plt

BLEU = "#257de0"     # série 1 : S&P 500 / buy & hold / entraînement
ORANGE = "#f47230"   # série 2 : fonds piloté / QLIKE
AQUA = "#00b894"     # série 3 : validation
TEXTE = "#191919"
TEXTE_2 = "#666666"
GRILLE = "#e6e6e6"
ZONE = "#f1f1f1"     # épisodes de crise
TEST = "#d9d9d9"     # période de test verrouillée


def appliquer() -> None:
    mpl.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": TEXTE_2,
        "axes.edgecolor": GRILLE,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRILLE,
        "grid.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": TEXTE_2,
        "ytick.color": TEXTE_2,
        "text.color": TEXTE,
        "lines.linewidth": 1.4,
        "legend.frameon": False,
    })


def source(fig, texte: str) -> None:
    """Note de source en bas à gauche de chaque figure."""
    fig.text(0.01, -0.02, texte, fontsize=8, color=TEXTE_2, ha="left", va="top")


def fermer(fig, chemin) -> None:
    fig.savefig(chemin)
    plt.close(fig)
