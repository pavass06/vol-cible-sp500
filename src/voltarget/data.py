"""Chargement et contrôle des données brutes.

Source : le jeu `sp500` livré avec le paquet Python `arch` (Kevin Sheppard, licence NCSA).
Il contient les cours journaliers OHLC du S&P 500 du 04/01/1999 au 31/12/2018,
issus de Yahoo Finance. On le choisit parce qu'il s'installe avec `pip` sur n'importe
quelle machine : la reproduction ne dépend d'aucun site tiers.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

COLONNES = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]


def charger_brut() -> pd.DataFrame:
    """Charge le S&P 500 journalier depuis le paquet arch."""
    from arch.data import sp500

    df = sp500.load()
    df.index = pd.to_datetime(df.index)
    df.index.name = "date"
    return df[COLONNES].sort_index()


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 16), b""):
            h.update(bloc)
    return h.hexdigest()


def ecrire_brut(df: pd.DataFrame, chemin: Path) -> str:
    """Écrit le fichier brut de façon déterministe et renvoie son empreinte SHA-256."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(chemin, float_format="%.6f", lineterminator="\n")
    return sha256_fichier(chemin)


def controler(df: pd.DataFrame) -> dict:
    """Contrôles qualité. Lève une erreur si une règle dure est violée, renvoie un bilan sinon."""
    assert df.index.is_monotonic_increasing, "dates non triées"
    assert not df.index.duplicated().any(), "dates en double"
    assert df[COLONNES].notna().all().all(), "valeurs manquantes"
    assert (df["High"] >= df["Low"]).all(), "plus haut < plus bas"
    assert (df["Close"] <= df["High"] + 1e-6).all() and (df["Close"] >= df["Low"] - 1e-6).all(), \
        "clôture hors de la fourchette du jour"
    assert (df["Adj Close"] > 0).all(), "prix non positif"
    ouverture_egale_cloture_veille = float((df["Open"] == df["Close"].shift()).mean())
    return {
        "lignes": len(df),
        "debut": df.index.min().date().isoformat(),
        "fin": df.index.max().date().isoformat(),
        "part_open_egal_cloture_veille": round(ouverture_egale_cloture_veille, 3),
        "plus_forte_baisse_jour_pct": round(float(rendements_pct(df).min()), 2),
        "plus_forte_hausse_jour_pct": round(float(rendements_pct(df).max()), 2),
    }


def rendements_pct(df: pd.DataFrame) -> pd.Series:
    """Rendement logarithmique journalier de clôture à clôture, en pourcentage."""
    r = 100 * np.log(df["Adj Close"]).diff()
    r.name = "r"
    return r.dropna()
