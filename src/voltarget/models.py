"""Les trois modèles du plan. Seul le naïf est implémenté au jalon 1.

1. Naïf : la variance du dernier mois reconduite (ce que fait un gérant sans modèle).
2. Meilleur raisonnable (jalon 2) : HAR estimé par OLS sur le log de la variance.
3. Lourd (rendu final) : gradient boosting sur les mêmes variables, pour vérifier que la complexité paie.
"""

from __future__ import annotations

import pandas as pd


def prevision_naive(jeu: pd.DataFrame) -> pd.Series:
    """Variance annualisée prévue pour t+1..t+5 = variance moyenne des 22 dernières séances."""
    return jeu["rv_m"].rename("naif")
