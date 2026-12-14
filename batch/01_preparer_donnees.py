"""Étape 1 : données brutes -> contrôles -> jeu préparé (variables, cible, bloc).

    python batch/01_preparer_donnees.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voltarget.config import RACINE, charger_config, chemin  # noqa: E402
from voltarget.data import charger_brut, controler, ecrire_brut  # noqa: E402
from voltarget.features import construire_jeu  # noqa: E402
from voltarget.split import etiqueter  # noqa: E402


def main() -> None:
    cfg = charger_config()
    brut = charger_brut()
    bilan = controler(brut)

    empreinte = ecrire_brut(brut, chemin(cfg["donnees"]["fichier_brut"]))
    attendue = cfg["donnees"]["sha256"]
    if attendue and empreinte != attendue:
        raise SystemExit(f"Empreinte inattendue : {empreinte} au lieu de {attendue}. Le jeu brut a changé.")
    bilan["sha256"] = empreinte

    jeu = construire_jeu(brut, cfg["cible"]["horizon_jours"], cfg["cible"]["annualisation"])
    jeu["bloc"] = etiqueter(jeu, cfg["decoupage"])
    sortie = chemin(cfg["donnees"]["fichier_prepare"])
    sortie.parent.mkdir(parents=True, exist_ok=True)
    jeu.to_csv(sortie, float_format="%.8f", lineterminator="\n")

    bilan["lignes_preparees"] = len(jeu)
    bilan["lignes_par_bloc"] = jeu["bloc"].value_counts().to_dict()
    (RACINE / "reports").mkdir(exist_ok=True)
    with open(RACINE / "reports" / "bilan_donnees.json", "w", encoding="utf-8") as f:
        json.dump(bilan, f, indent=2, ensure_ascii=False)
    print(json.dumps(bilan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
