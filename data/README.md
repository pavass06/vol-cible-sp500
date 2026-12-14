# Fiche de données

## Provenance

| | |
|---|---|
| Jeu | S&P 500, cours journaliers |
| Origine | Yahoo Finance (symbole `^GSPC`), via le jeu `sp500` du paquet Python [`arch`](https://github.com/bashtage/arch) de Kevin Sheppard |
| Licence | paquet `arch` sous licence NCSA. Les données d'origine relèvent des conditions d'utilisation de Yahoo Finance. Usage pédagogique ; le fichier n'est pas versionné ici, il est régénéré par `make donnees` |
| Période | 04/01/1999 au 31/12/2018 |
| Granularité | une ligne par séance de bourse américaine |
| Empreinte | `data/raw/sp500.csv` : SHA-256 `2a9ee58ce8cb6244819e9c23e2fdaf83090f14491147ac6c630ebda163343fe4`, vérifiée à chaque exécution (`config.yaml`) |

## Fichiers produits

`data/raw/sp500.csv` : 5 031 lignes brutes.

| Colonne | Unité | Sens |
|---|---|---|
| `date` | AAAA-MM-JJ | séance |
| `Open`, `High`, `Low`, `Close` | points d'indice | ouverture, plus haut, plus bas, clôture |
| `Adj Close` | points d'indice | clôture ajustée, identique à `Close` pour un indice |
| `Volume` | nombre de titres | volume échangé |

`data/processed/dataset.csv` : 5 004 lignes. Les 22 premières séances servent à amorcer les moyennes mobiles et les 5 dernières n'ont pas de cible.

| Colonne | Connue à | Rôle | Définition |
|---|---|---|---|
| `r` | clôture de t | variable | rendement log de clôture à clôture, en % |
| `rv_j` | clôture de t | variable | 252 × r(t)², variance du jour annualisée (%²) |
| `rv_s` | clôture de t | variable | 252 × moyenne de r² sur 5 séances (t-4 … t) |
| `rv_m` | clôture de t | variable, et prévision naïve | 252 × moyenne de r² sur 22 séances (t-21 … t) |
| `r_neg` | clôture de t | variable | min(r(t), 0) : effet de levier, une baisse fait monter la vol |
| `var_fwd` | **clôture de t+5** | **cible** | 252/5 × Σ r(t+k)² pour k = 1 … 5 |
| `vol_fwd` | clôture de t+5 | cible lisible | √var_fwd, vol des 5 prochaines séances, en % annualisé |
| `log_var_fwd` | clôture de t+5 | cible du modèle | log(var_fwd) |
| `rendement_simple` | clôture de t | backtest | rendement simple du jour, pour calculer le rendement du fonds |
| `bloc` | n/a | découpage | entrainement / validation / test / purge |

## Carte des fuites

| Information | Moment de connaissance | Usage autorisé | Raison |
|---|---|---|---|
| clôtures jusqu'à t | soir de t | variables | disponibles au moment de décider |
| clôtures de t+1 à t+5 | soir de t+5 | **cible seulement** | c'est ce qu'on prévoit |
| ouverture de t+1 | matin de t+1 | interdit | postérieure à la décision du soir |
| VIX de t | soir de t | autorisé plus tard | non inclus dans ce jeu (voir lacunes) |
| statistiques calculées sur tout l'historique (moyenne, écart-type global) | n/a | interdit | elles verraient le test ; toute normalisation est apprise sur l'entraînement seul |

## Contrôles qualité (`voltarget.data.controler`)

- dates triées, sans doublon ni valeur manquante ;
- plus bas ≤ clôture ≤ plus haut sur chaque séance ;
- prix strictement positifs ;
- plus forte baisse sur une séance : −9,47 % (15/10/2008) ; plus forte hausse : +10,96 % (13/10/2008).

## Lacunes connues

1. **Le jeu s'arrête fin 2018** : ni le Covid (2020) ni 2022. Le test 2015-2018 contient tout de même deux chocs, le yuan en août 2015 et le Volmageddon en février 2018.
2. **L'indice est hors dividendes** : le rendement du fonds est sous-estimé d'environ 2 % par an, sans effet sur la volatilité.
3. **Ouvertures peu fiables** : sur 40 % des séances, surtout avant 2010, l'ouverture est égale à la clôture de la veille. On n'utilise donc ni les estimateurs à fourchette (Parkinson, Garman-Klass) ni le gap d'ouverture.
4. **Pas d'intrajournalier** : la variance réalisée est approchée par les rendements journaliers au carré, un proxy bruité. QLIKE est choisie pour rester juste malgré ce bruit.
