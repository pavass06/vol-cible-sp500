"""Découpage chronologique avec purge.

La cible de la date t regarde les 5 séances suivantes. Sans précaution, les 5 dernières
lignes de l'entraînement auraient une cible calculée avec des rendements de la
validation : c'est une fuite. On retire donc `purge_jours` lignes à la fin de chaque bloc.
"""

from __future__ import annotations

import pandas as pd


def decouper(jeu: pd.DataFrame, cfg_decoupage: dict) -> dict[str, pd.DataFrame]:
    purge = int(cfg_decoupage["purge_jours"])
    blocs = {}
    for nom in ("entrainement", "validation", "test"):
        debut, fin = cfg_decoupage[nom]
        bloc = jeu.loc[debut:fin]
        if nom != "test":
            bloc = bloc.iloc[:-purge] if purge > 0 else bloc
        else:
            # le test s'arrête là où la cible n'est plus calculable : construire_jeu l'a déjà fait
            pass
        blocs[nom] = bloc
    return blocs


def etiqueter(jeu: pd.DataFrame, cfg_decoupage: dict) -> pd.Series:
    """Une colonne 'bloc' (entrainement / validation / test / purge) pour chaque date."""
    blocs = decouper(jeu, cfg_decoupage)
    etiquette = pd.Series("purge", index=jeu.index, name="bloc")
    for nom, bloc in blocs.items():
        etiquette.loc[bloc.index] = nom
    return etiquette
