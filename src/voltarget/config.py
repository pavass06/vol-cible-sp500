"""Lecture de config.yaml et chemins du projet."""

from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[2]


def charger_config(chemin: Path | None = None) -> dict:
    chemin = chemin or RACINE / "config.yaml"
    with open(chemin, encoding="utf-8") as f:
        return yaml.safe_load(f)


def chemin(relatif: str) -> Path:
    """Chemin absolu d'un fichier du projet à partir de son chemin relatif dans config.yaml."""
    return RACINE / relatif
