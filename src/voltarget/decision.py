"""La décision du gérant : traduire une prévision de vol en exposition, puis la juger.

Règle de vol cible : exposition_t = vol_cible / vol_prévue_t, bornée par les garde-fous.
L'exposition décidée à la clôture de t s'applique au rendement de t+1.
Hypothèses simplificatrices (limites assumées) : le cash rapporte 0 %, pas de frais de transaction.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def exposition(vol_prevue_pct: pd.Series, vol_cible: float, levier_min: float, levier_max: float) -> pd.Series:
    """Exposition au S&P 500 (1.0 = 100 %) à partir d'une vol prévue annualisée en %."""
    w = (100 * vol_cible) / vol_prevue_pct
    return w.clip(lower=levier_min, upper=levier_max).rename("exposition")


def rendements_portefeuille(w: pd.Series, rendement_simple: pd.Series) -> pd.Series:
    """Rendement du fonds : exposition de la veille × rendement du jour (le reste en cash à 0 %)."""
    return (w.shift(1) * rendement_simple).dropna().rename("rendement_fonds")


def vol_glissante(rendements: pd.Series, fenetre: int = 21, annualisation: int = 252) -> pd.Series:
    """Vol réalisée glissante annualisée, en %."""
    return 100 * rendements.rolling(fenetre).std() * np.sqrt(annualisation)


def bilan(rendements: pd.Series, vol_cible: float, limite_mandat: float, encours_eur: float,
          annualisation: int = 252) -> dict:
    """Ce que lit le gérant : écart à la cible, dépassements de mandat, pire perte en euros."""
    vol_mois = (
        rendements.groupby(rendements.index.to_period("M")).std() * np.sqrt(annualisation)
    )
    richesse = (1 + rendements).cumprod()
    drawdown = richesse / richesse.cummax() - 1
    return {
        "vol_realisee_pct": round(100 * rendements.std() * np.sqrt(annualisation), 2),
        "ecart_moyen_cible_pts": round(100 * float((vol_mois - vol_cible).abs().mean()), 2),
        "mois_hors_mandat_pct": round(100 * float((vol_mois > limite_mandat).mean()), 1),
        "perte_max_pct": round(100 * float(drawdown.min()), 1),
        "perte_max_eur_M": round(float(drawdown.min()) * encours_eur / 1e6, 1),
    }
