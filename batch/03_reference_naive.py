"""Étape 3 : la barre à battre. Modèle naïf et absence de pilotage, sur entraînement et validation.

Ces chiffres fixent le seuil d'utilité du cahier des charges : un modèle qui ne fait pas
mieux que le naïf en validation n'a pas sa place dans le fonds.
Le test 2015-2018 n'est pas touché.

    python batch/03_reference_naive.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from voltarget.config import RACINE, charger_config, chemin  # noqa: E402
from voltarget.decision import bilan, exposition, rendements_portefeuille  # noqa: E402
from voltarget.metrics import tableau  # noqa: E402
from voltarget.models import prevision_naive  # noqa: E402


def main() -> None:
    cfg = charger_config()
    dec = cfg["decision"]
    jeu = pd.read_csv(chemin(cfg["donnees"]["fichier_prepare"]), index_col="date", parse_dates=True)
    resultats = {}
    lignes_md = []

    for bloc in ("entrainement", "validation"):
        j = jeu[jeu["bloc"] == bloc]
        previsions = {"naïf (vol du dernier mois)": prevision_naive(j)}
        t = tableau(j["var_fwd"], previsions)

        w = exposition(np.sqrt(prevision_naive(j)), dec["vol_cible"], dec["levier_min"], dec["levier_max"])
        fonds = rendements_portefeuille(w, j["rendement_simple"])
        sp = j["rendement_simple"].loc[fonds.index]
        b_fonds = bilan(fonds, dec["vol_cible"], dec["limite_mandat"], dec["encours_eur"])
        b_sp = bilan(sp, dec["vol_cible"], dec["limite_mandat"], dec["encours_eur"])
        escalades = int((w.diff().abs() > dec["seuil_escalade"]).sum())

        resultats[bloc] = {
            "prevision": t.round(4).to_dict(orient="index"),
            "fonds_pilote_naif": b_fonds | {"escalades_risk_manager": escalades},
            "sp500_detenu_100pct": b_sp,
        }
        lignes_md += [
            f"### {bloc.capitalize()} ({j.index.min():%Y}-{j.index.max():%Y}, {len(j)} séances)",
            "",
            "Qualité de la prévision (plus bas = mieux) :",
            "",
            t.round(3).to_markdown(),
            "",
            "Ce que lit le gérant :",
            "",
            pd.DataFrame({"S&P 500 détenu à 100 %": b_sp, "Fonds piloté, prévision naïve": b_fonds}).to_markdown(),
            "",
            f"Variations d'exposition de plus de {int(100 * dec['seuil_escalade'])} points en un jour "
            f"(remontées au directeur des risques) : {escalades}.",
            "",
        ]

    (RACINE / "reports").mkdir(exist_ok=True)
    with open(RACINE / "reports" / "reference_naive.json", "w", encoding="utf-8") as f:
        json.dump(resultats, f, indent=2, ensure_ascii=False)
    entete = [
        "# La barre à battre : le modèle naïf",
        "",
        "Fichier généré par `batch/03_reference_naive.py`. Ne pas éditer à la main.",
        "",
        "Lecture des colonnes : `ecart_moyen_cible_pts` = écart absolu moyen entre la vol mensuelle réalisée et 10 %, "
        "en points de vol ; `mois_hors_mandat_pct` = part des mois au-dessus de 15 % ; "
        "`perte_max_eur_M` = pire perte depuis un sommet, en millions d'euros pour 100 M€ gérés.",
        "",
    ]
    (RACINE / "reports" / "reference_naive.md").write_text("\n".join(entete + lignes_md), encoding="utf-8")
    print("\n".join(lignes_md))


if __name__ == "__main__":
    main()
