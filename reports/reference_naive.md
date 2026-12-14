# La barre à battre : le modèle naïf

Fichier généré par `batch/03_reference_naive.py`. Ne pas éditer à la main.

Lecture des colonnes : `ecart_moyen_cible_pts` = écart absolu moyen entre la vol mensuelle réalisée et 10 %, en points de vol ; `mois_hors_mandat_pct` = part des mois au-dessus de 15 % ; `perte_max_eur_M` = pire perte depuis un sommet, en millions d'euros pour 100 M€ gérés.

### Entrainement (1999-2010, 2992 séances)

Qualité de la prévision (plus bas = mieux) :

|                            |   QLIKE |   MSE log-variance |   MAE vol (pts) |
|:---------------------------|--------:|-------------------:|----------------:|
| naïf (vol du dernier mois) |   0.337 |              0.723 |           5.733 |

Ce que lit le gérant :

|                       |   S&P 500 détenu à 100 % |   Fonds piloté, prévision naïve |
|:----------------------|-------------------------:|--------------------------------:|
| vol_realisee_pct      |                    21.61 |                           10.68 |
| ecart_moyen_cible_pts |                     9.3  |                            1.79 |
| mois_hors_mandat_pct  |                    60.8  |                            3.5  |
| perte_max_pct         |                   -56.8  |                          -35.9  |
| perte_max_eur_M       |                   -56.8  |                          -35.9  |

Variations d'exposition de plus de 50 points en un jour (remontées au directeur des risques) : 1.

### Validation (2011-2014, 1001 séances)

Qualité de la prévision (plus bas = mieux) :

|                            |   QLIKE |   MSE log-variance |   MAE vol (pts) |
|:---------------------------|--------:|-------------------:|----------------:|
| naïf (vol du dernier mois) |   0.572 |              1.188 |           5.098 |

Ce que lit le gérant :

|                       |   S&P 500 détenu à 100 % |   Fonds piloté, prévision naïve |
|:----------------------|-------------------------:|--------------------------------:|
| vol_realisee_pct      |                    15.48 |                           11.17 |
| ecart_moyen_cible_pts |                     4.8  |                            2.49 |
| mois_hors_mandat_pct  |                    27.1  |                            4.2  |
| perte_max_pct         |                   -19.4  |                          -12.9  |
| perte_max_eur_M       |                   -19.4  |                          -12.9  |

Variations d'exposition de plus de 50 points en un jour (remontées au directeur des risques) : 0.
