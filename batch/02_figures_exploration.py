"""Étape 2 : figures d'exploration, dans docs/figures/.

N'utilise que l'entraînement et la validation (1999-2014). Le test 2015-2018 reste
verrouillé : il est masqué sur les figures.

    python batch/02_figures_exploration.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from statsmodels.tsa.stattools import acf  # noqa: E402

from voltarget import style  # noqa: E402
from voltarget.config import RACINE, charger_config, chemin  # noqa: E402
from voltarget.data import charger_brut  # noqa: E402
from voltarget.decision import exposition, rendements_portefeuille, vol_glissante  # noqa: E402
from voltarget.models import prevision_naive  # noqa: E402

FIG = RACINE / "docs" / "figures"
SOURCE = "Source : S&P 500 journalier, Yahoo Finance via le paquet Python arch (1999-2018). Calculs de l'équipe."

EPISODES = [
    ("2000-03-24", "2002-10-09", "Bulle\ninternet"),
    ("2007-10-09", "2009-03-09", "Crise\nfinancière"),
    ("2011-07-22", "2011-10-03", "Dette\neuro"),
]


def masquer_test(ax, debut_test, fin_test, y_texte):
    ax.axvspan(pd.Timestamp(debut_test), pd.Timestamp(fin_test), facecolor=TEST_FOND, hatch="///",
               edgecolor="#bdbdbd", linewidth=0)
    if y_texte is not None:
        ax.text(pd.Timestamp(debut_test) + pd.Timedelta(days=730), y_texte, "Test 2015-2018\nverrouillé",
                ha="center", va="top", fontsize=9, color=style.TEXTE_2)


TEST_FOND = "#f5f5f5"


def fig1_prix_et_vol(jeu, prix, cfg):
    d_test, f_test = cfg["decoupage"]["test"]
    visible = jeu.loc[: cfg["decoupage"]["validation"][1]]
    prix_v = prix.loc[: cfg["decoupage"]["validation"][1]]
    vol = np.sqrt(visible["rv_m"])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 1.25], "hspace": 0.12})
    for a in (ax1, ax2):
        for d, f, _ in EPISODES:
            a.axvspan(pd.Timestamp(d), pd.Timestamp(f), color=style.ZONE, zorder=0)
        masquer_test(a, d_test, f_test, None)

    ax1.plot(prix_v.index, prix_v, color=style.BLEU)
    ax1.set_yscale("log")
    ax1.set_yticks([700, 1000, 1500, 2000])
    ax1.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", " ")))
    ax1.minorticks_off()
    ax1.set_ylabel("points (échelle log)")
    ax1.set_title("Le S&P 500 et sa volatilité, 1999-2014", pad=22)
    ax1.text(0, 1.02, "La volatilité n'est jamais à 10 % longtemps : elle reste basse des années, puis explose en quelques semaines.",
             transform=ax1.transAxes, fontsize=9.5, color=style.TEXTE_2)
    for d, f, nom in EPISODES:
        milieu = pd.Timestamp(d) + (pd.Timestamp(f) - pd.Timestamp(d)) / 2
        ax1.text(milieu, 2150, nom, ha="center", va="top", fontsize=8.5, color=style.TEXTE_2)
    ax1.set_ylim(600, 2300)
    ax1.text(pd.Timestamp("2017-01-01"), 1100, "Test 2015-2018\nverrouillé", ha="center", fontsize=9, color=style.TEXTE_2)

    ax2.plot(vol.index, vol, color=style.BLEU, linewidth=1.1)
    ax2.axhline(100 * cfg["decision"]["vol_cible"], color=style.TEXTE, linewidth=1, linestyle="--")
    ax2.text(pd.Timestamp("2005-06-01"), 3.0, "cible du fonds : 10 %", fontsize=9, color=style.TEXTE, ha="center")
    ax2.annotate("", xy=(pd.Timestamp("2005-06-01"), 9.6), xytext=(pd.Timestamp("2005-06-01"), 5.2),
                 arrowprops={"arrowstyle": "-|>", "color": style.TEXTE, "lw": 0.8})
    pic = vol.idxmax()
    ax2.annotate(f"{vol.max():.0f} % le {pic:%d/%m/%Y}", xy=(pic, vol.max()), xytext=(pic + pd.Timedelta(days=500), 72),
                 fontsize=9, color=style.TEXTE, arrowprops={"arrowstyle": "-", "color": style.TEXTE_2, "lw": 0.8})
    ax2.set_ylabel("vol réalisée sur 22 séances\n(% annualisé)")
    ax2.set_ylim(0, 85)
    ax2.set_xlim(pd.Timestamp("1999-01-01"), pd.Timestamp(f_test))
    style.source(fig, SOURCE)
    style.fermer(fig, FIG / "01_prix_et_volatilite.png")


def fig2_clustering(jeu, cfg):
    entr = jeu[jeu["bloc"] == "entrainement"]
    r = entr["r"]
    n = len(r)
    lags = np.arange(1, 61)
    acf_r = acf(r, nlags=60, fft=True)[1:]
    acf_abs = acf(r.abs(), nlags=60, fft=True)[1:]
    borne = 1.96 / np.sqrt(n)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, valeurs, titre, couleur in (
        (axes[0], acf_r, "Rendements r(t)", style.BLEU),
        (axes[1], acf_abs, "Amplitude |r(t)|", style.ORANGE),
    ):
        ax.bar(lags, valeurs, width=0.6, color=couleur)
        ax.axhspan(-borne, borne, color=style.ZONE, zorder=0)
        ax.axhline(0, color=style.TEXTE_2, linewidth=0.8)
        ax.set_title(titre, fontsize=11)
        ax.set_xlabel("décalage (séances)")
        ax.set_ylim(-0.12, 0.5)
    axes[0].set_ylabel("autocorrélation")
    axes[0].text(30, 0.40, "le sens du marché\nne se prévoit pas", ha="center", fontsize=9, color=style.TEXTE_2)
    axes[1].text(30, 0.47, "son amplitude, si : la vol d'hier\nannonce celle de demain, sur des mois", ha="center",
                 fontsize=9, color=style.TEXTE_2)
    fig.subplots_adjust(top=0.78, wspace=0.08)
    fig.text(0.01, 0.97, "Pourquoi prévoir la volatilité est raisonnable (et le rendement, non)",
             fontsize=12, fontweight="bold", va="top")
    fig.text(0.01, 0.89, f"Autocorrélations sur l'entraînement 1999-2010 ({n} séances). Zone grise : bande de non-significativité à 95 %.",
             fontsize=9, color=style.TEXTE_2)
    style.source(fig, SOURCE)
    style.fermer(fig, FIG / "02_memoire_de_la_volatilite.png")


def fig3_enjeu(jeu, cfg):
    dec = cfg["decision"]
    visible = jeu[jeu["bloc"].isin(["entrainement", "validation", "purge"])]
    w = exposition(np.sqrt(prevision_naive(visible)), dec["vol_cible"], dec["levier_min"], dec["levier_max"])
    fonds = rendements_portefeuille(w, visible["rendement_simple"])
    bh = visible["rendement_simple"].loc[fonds.index]
    v_bh = vol_glissante(bh, 63)
    v_f = vol_glissante(fonds, 63)

    fig, (ax, axw) = plt.subplots(2, 1, figsize=(10, 6), sharex=True,
                                  gridspec_kw={"height_ratios": [2, 1], "hspace": 0.12})
    ax.axhspan(0, 100 * dec["limite_mandat"], color="#f7fbff", zorder=0)
    ax.plot(v_bh.index, v_bh, color=style.BLEU, linewidth=1.1)
    ax.plot(v_f.index, v_f, color=style.ORANGE, linewidth=1.3)
    ax.axhline(100 * dec["vol_cible"], color=style.TEXTE, linestyle="--", linewidth=1)
    ax.axhline(100 * dec["limite_mandat"], color=style.TEXTE_2, linestyle=":", linewidth=1)
    from matplotlib.transforms import blended_transform_factory
    tr = blended_transform_factory(ax.transAxes, ax.transData)
    ax.text(1.005, 10, "cible\n10 %", transform=tr, va="center", fontsize=9)
    ax.text(1.005, 15.5, "limite du\nmandat 15 %", transform=tr, va="bottom", fontsize=9, color=style.TEXTE_2)
    ax.text(pd.Timestamp("2008-03-01"), 58, "S&P 500 détenu à 100 %", color=style.TEXTE, fontsize=9.5, ha="right")
    ax.plot([pd.Timestamp("2008-03-15"), pd.Timestamp("2008-09-01")], [58, 50], color=style.BLEU, lw=0.8)
    ax.text(pd.Timestamp("2004-06-01"), 30, "fonds piloté avec la prévision naïve", fontsize=9.5)
    ax.plot([pd.Timestamp("2006-06-01"), pd.Timestamp("2008-11-15")], [28.5, 14.2], color=style.ORANGE, lw=0.8)
    ax.set_ylabel("vol réalisée sur 3 mois (%)")
    ax.set_ylim(0, 70)
    ax.set_title("Ce qui est en jeu : piloter l'exposition tient la vol du fonds près de 10 %", pad=22)
    ax.text(0, 1.02, "S&P 500 nu : de 7 % à 73 % de vol. Fonds piloté avec la prévision naïve : de 8 % à 14 %. Le modèle doit battre ce naïf, surtout dans les chocs.",
            transform=ax.transAxes, fontsize=9.5, color=style.TEXTE_2)

    axw.fill_between(w.index, 100 * w, step="post", color=style.ORANGE, alpha=0.25, linewidth=0)
    axw.plot(w.index, 100 * w, color=style.ORANGE, linewidth=0.8, drawstyle="steps-post")
    axw.axhline(100, color=style.TEXTE_2, linewidth=0.8)
    axw.axhline(100 * dec["levier_max"], color=style.TEXTE_2, linewidth=0.8, linestyle=":")
    axw.text(pd.Timestamp("1999-02-01"), 153, "plafond 150 %", fontsize=8.5, color=style.TEXTE_2)
    axw.set_ylabel("exposition (%)")
    axw.set_ylim(0, 175)
    style.source(fig, SOURCE + " Entraînement et validation seulement (1999-2014).")
    style.fermer(fig, FIG / "03_enjeu_de_la_decision.png")


def fig4_decoupage(jeu, cfg):
    blocs = cfg["decoupage"]
    vol = np.sqrt(jeu["rv_m"])
    fig, ax = plt.subplots(figsize=(10, 2.9))
    couleurs = {"entrainement": style.BLEU, "validation": style.AQUA, "test": "#ededed"}
    noms = {"entrainement": "Entraînement", "validation": "Validation", "test": "Test\nverrouillé"}
    for nom in ("entrainement", "validation", "test"):
        d, f = map(pd.Timestamp, blocs[nom])
        n = int((jeu["bloc"] == nom).sum())
        ax.barh(0, (f - d).days, left=d, height=0.5, color=couleurs[nom], linewidth=0)
        if nom == "test":
            ax.barh(0, (f - d).days, left=d, height=0.5, facecolor="none", hatch="///", edgecolor="#c4c4c4", linewidth=0)
        ax.text(d + (f - d) / 2, 0, noms[nom], ha="center", va="center",
                color=style.TEXTE if nom == "test" else "white", fontsize=10, fontweight="bold",
                bbox={"facecolor": "#ededed", "edgecolor": "none", "pad": 2} if nom == "test" else None)
        ax.text(d + (f - d) / 2, -0.33, f"{d.year}-{f.year}\n{n:,} séances".replace(",", " "), ha="center", va="top",
                color=style.TEXTE_2, fontsize=9)
    for frontiere in (blocs["entrainement"][1], blocs["validation"][1]):
        ax.annotate(f"purge de {blocs['purge_jours']} séances", xy=(pd.Timestamp(frontiere), 0.27),
                    xytext=(pd.Timestamp(frontiere), 0.55), ha="center", fontsize=8.5, color=style.TEXTE_2,
                    arrowprops={"arrowstyle": "-|>", "color": style.TEXTE_2, "lw": 0.8})
    ax.set_ylim(-0.75, 0.75)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(pd.Timestamp("1998-10-01"), pd.Timestamp("2019-03-01"))
    ax.set_title("Découpage chronologique : on apprend sur le passé, on juge sur l'avenir", pad=22)
    ax.text(0, 1.04, "Jamais de mélange aléatoire. La cible regarde 5 séances devant : on retire 5 séances à chaque frontière pour qu'aucune cible ne déborde sur le bloc suivant.",
            transform=ax.transAxes, fontsize=9, color=style.TEXTE_2)
    style.fermer(fig, FIG / "04_decoupage_temporel.png")
    return vol


def fig5_asymetrie():
    ratio = np.logspace(np.log10(0.25), np.log10(4), 400)  # prévision / réalité
    v_sur_h = 1 / ratio
    q = v_sur_h - np.log(v_sur_h) - 1
    m = np.log(ratio) ** 2
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ratio, q, color=style.ORANGE, linewidth=2)
    ax.plot(ratio, m, color=style.BLEU, linewidth=2)
    ax.set_xscale("log")
    ax.set_xticks([0.25, 0.5, 1, 2, 4])
    ax.set_xticklabels(["÷4", "÷2", "juste", "×2", "×4"])
    ax.minorticks_off()
    ax.set_ylim(0, 2.3)
    ax.axvline(1, color=style.TEXTE_2, linewidth=0.8)
    ax.text(4.15, q[-1], "QLIKE\n(asymétrique)", color=style.TEXTE, fontsize=9.5, va="center", clip_on=False)
    ax.text(4.15, m[-1], "erreur quadratique\nsur le log (symétrique)", color=style.TEXTE, fontsize=9.5, va="center",
            clip_on=False)
    ax.text(0.62, 1.15, "variance sous-estimée :\nle fonds est surexposé", ha="center", fontsize=9, color=style.TEXTE_2)
    ax.text(1.6, 1.15, "variance surestimée :\nle fonds est sous-exposé", ha="center", fontsize=9, color=style.TEXTE_2)
    ax.set_xlabel("variance prévue rapportée à la variance réalisée")
    ax.set_ylabel("perte")
    ax.set_title("Pourquoi QLIKE : elle punit plus fort l'erreur qui coûte le plus au gérant", pad=22)
    ax.text(0, 1.03, "Avec QLIKE, prévoir la moitié de la vraie variance coûte 1,6 fois plus que prévoir le double. L'erreur quadratique les traite pareil.",
            transform=ax.transAxes, fontsize=9.5, color=style.TEXTE_2)
    style.fermer(fig, FIG / "05_metrique_asymetrique.png")


def main() -> None:
    style.appliquer()
    FIG.mkdir(parents=True, exist_ok=True)
    cfg = charger_config()
    jeu = pd.read_csv(chemin(cfg["donnees"]["fichier_prepare"]), index_col="date", parse_dates=True)
    prix = charger_brut()["Adj Close"]
    fig1_prix_et_vol(jeu, prix, cfg)
    fig2_clustering(jeu, cfg)
    fig3_enjeu(jeu, cfg)
    fig4_decoupage(jeu, cfg)
    fig5_asymetrie()
    print("Figures écrites dans", FIG)


if __name__ == "__main__":
    main()
