"""Cible et variables explicatives.

Convention de temps : une ligne datée t est construite à la clôture du jour t.
- Les variables explicatives n'utilisent que les rendements jusqu'à t inclus.
- La cible utilise les rendements de t+1 à t+5 : elle n'est connue qu'à la clôture de t+5.

Les variables reprennent le modèle HAR de Corsi (2009) : la variance du jour,
de la semaine (5 jours) et du mois (22 jours). C'est le modèle de référence de la
littérature pour prévoir la volatilité, et c'est une simple régression linéaire (OLS).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def variance_jour(r: pd.Series) -> pd.Series:
    """Proxy de la variance journalière : le rendement au carré (en %²)."""
    return r**2


def cible(r: pd.Series, horizon: int = 5, annualisation: int = 252) -> pd.DataFrame:
    """Variance réalisée des `horizon` prochaines séances, annualisée.

    vol_fwd_t = sqrt( annualisation / horizon * sum_{k=1..horizon} r_{t+k}^2 ), en %.
    Renvoie aussi le log de la variance, que la régression prévoira.
    """
    rv = variance_jour(r)
    somme_future = sum(rv.shift(-k) for k in range(1, horizon + 1))
    var_fwd = annualisation / horizon * somme_future
    return pd.DataFrame({
        "var_fwd": var_fwd,
        "vol_fwd": np.sqrt(var_fwd),
        "log_var_fwd": np.log(var_fwd),
    })


def variables_har(r: pd.Series, annualisation: int = 252) -> pd.DataFrame:
    """Variables HAR à la clôture de t : variances jour, semaine, mois (annualisées)."""
    rv = variance_jour(r)
    x = pd.DataFrame({
        "rv_j": annualisation * rv,
        "rv_s": annualisation * rv.rolling(5).mean(),
        "rv_m": annualisation * rv.rolling(22).mean(),
        # effet de levier : une baisse fait monter la vol plus qu'une hausse du même montant
        "r_neg": r.clip(upper=0),
    })
    return x


def construire_jeu(df: pd.DataFrame, horizon: int = 5, annualisation: int = 252) -> pd.DataFrame:
    """Assemble rendements, variables (passé) et cible (futur) sur une même ligne datée t."""
    from .data import rendements_pct

    r = rendements_pct(df)
    jeu = pd.concat(
        [r, variables_har(r, annualisation), cible(r, horizon, annualisation)], axis=1
    )
    jeu["rendement_simple"] = df["Adj Close"].pct_change().reindex(jeu.index)
    return jeu.dropna()
