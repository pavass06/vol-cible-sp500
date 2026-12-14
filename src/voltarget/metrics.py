"""Métriques de prévision de volatilité.

QLIKE (Patton, 2011) est la perte de référence pour comparer des prévisions de variance
quand la vraie variance n'est observée qu'à travers un proxy bruité. Elle est asymétrique :
sous-estimer la variance coûte plus cher que la surestimer. C'est exactement l'asymétrie
du gérant : une vol sous-estimée le rend surexposé au pire moment.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def qlike(var_vraie, var_prevue) -> float:
    """QLIKE normalisée : moyenne de v/h - log(v/h) - 1. Vaut 0 pour une prévision parfaite."""
    ratio = np.asarray(var_vraie, dtype=float) / np.asarray(var_prevue, dtype=float)
    return float(np.mean(ratio - np.log(ratio) - 1))


def mse_log(var_vraie, var_prevue) -> float:
    """Erreur quadratique moyenne sur le log de la variance."""
    d = np.log(np.asarray(var_vraie, dtype=float)) - np.log(np.asarray(var_prevue, dtype=float))
    return float(np.mean(d**2))


def mae_vol(var_vraie, var_prevue) -> float:
    """Erreur absolue moyenne sur la vol, en points de vol (lisible par le gérant)."""
    return float(np.mean(np.abs(np.sqrt(np.asarray(var_vraie, dtype=float))
                                - np.sqrt(np.asarray(var_prevue, dtype=float)))))


def tableau(var_vraie: pd.Series, previsions: dict[str, pd.Series]) -> pd.DataFrame:
    lignes = {}
    for nom, h in previsions.items():
        h = h.reindex(var_vraie.index)
        lignes[nom] = {
            "QLIKE": qlike(var_vraie, h),
            "MSE log-variance": mse_log(var_vraie, h),
            "MAE vol (pts)": mae_vol(var_vraie, h),
        }
    return pd.DataFrame(lignes).T
