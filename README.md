# Volatilité cible sur le S&P 500

**Prévoir la volatilité des 5 prochaines séances pour piloter, chaque soir, l'exposition d'un fonds qui promet 10 % de vol par an.**

Projet du cours de machine learning de Sitraka Forler, Centrale Méditerranée, option DDEFI, 2026-2027.
Équipe : Julien Pavassier et Antonin Cazals, catégorie Finance.

> **La question.** Chaque soir de bourse, la gérante du fonds « MQP Vol Cible 10 » doit-elle augmenter ou réduire son exposition au S&P 500, entre 0 % et 150 %, pour que la volatilité réalisée du fonds reste au plus près de 10 % par an, mesurée par l'écart absolu moyen entre la volatilité mensuelle et la cible sur 2015-2018 ?

![Ce qui est en jeu](docs/figures/03_enjeu_de_la_decision.png)

Sans pilotage, la vol du S&P 500 passe de 7 % à plus de 70 %. Avec une simple prévision naïve, la vol du dernier mois, le fonds reste entre 8 % et 14 %. **Notre travail est de faire mieux que ce naïf, surtout dans les chocs, là où il réagit trop tard.**

## Où en est le projet

| Jalon | Contenu | État |
|---|---|---|
| **1. Problématique** (10 %) | [cahier des charges](docs/cahier-des-charges.md), données reproductibles, garde-fous testés, barre naïve mesurée | ✅ rendu le 14/12/2026 |
| 2. OLS (25 %) | modèle HAR en OLS contre le naïf, en validation | à venir |
| 3. Rendu final (50 %) | gradient boosting, ouverture unique du test, API, mémo client | à venir |

## Consignes du cours

Source : la page du cours, https://ecofinlearning.com/centrale-marseille, et l'annonce de l'enseignant.

| Évaluation | Poids | Échéance |
|---|---|---|
| Jalon 1 : le projet et sa problématique | 10 % | bonifié avant le 15/12/2026, au plus tard le 16/12/2026 à 23 h 59 (le dernier commit poussé fait foi) |
| Devoir sur table (45 min, seul, sans IA ni documents) | 15 % | 16/12/2026 |
| Jalon 2 : une OLS ou une classification simple sur le projet | 25 % | fin janvier 2027 |
| Présentation finale avec le code | 50 % | dernier bloc de cours (date à confirmer) |

**Ce qui est attendu au jalon 1**, dans `docs/cahier-des-charges.md`, noté sur 5 :

- **1 point** : la question en une phrase, avec quatre repères : une décision, une mesure, un périmètre, un responsable.
- **5 points possibles, un par ligne** (le total reste plafonné à 5) : les lignes 1 à 5 du gabarit, à savoir la décision, la cible, la métrique, les garde-fous et les données. Chaque ligne doit être complète et propre au projet.
- **Obligatoire mais non noté** :
  - la ligne 6, le plan ;
  - « Qui nous sommes » : la persona incarnée par l'équipe, puis pour chaque membre son parcours, le métier visé, pourquoi ce track et ses centres d'intérêt.
  - Sans ces deux parties, le jalon n'est pas accepté.
- **Un mail à l'enseignant** pour présenter le projet et l'équipe.

L'esprit du projet : il ne s'agit pas d'aligner du code, mais de mener un projet data, de la problématique jusqu'au bout.

## Lire le projet en 5 minutes

1. [**Le cahier des charges**](docs/cahier-des-charges.md) : la question, les six lignes, qui nous sommes.
2. [**La barre à battre**](reports/reference_naive.md) : les chiffres du modèle naïf en entraînement et en validation.
3. [**Le journal des décisions**](DECISIONS.md) : chaque choix, sa date, sa raison.
4. [**La fiche de données**](data/README.md) : la source, la licence, les colonnes et les lacunes.
5. [**Les garde-fous testés**](tests/test_garde_fous.py) : 13 tests, dont l'absence de fuite vers le futur.

## Reproduire

Il faut Python 3.10 ou plus. Aucun compte ni clé d'API : les données viennent du paquet `arch`, installé par `pip`.

```sh
git clone <url-du-depot> && cd vol-cible-sp500
python3 -m venv .venv && source .venv/bin/activate
make setup        # installe les dépendances
make reproduce    # données (empreinte vérifiée) -> figures -> barre naïve -> tests
```

Le résultat attendu se termine par `13 passed` puis `OK : tout est reconstruit et les garde-fous passent.` Les chiffres de `reports/` sont régénérés à l'identique. Les figures de `docs/figures/` aussi, au rendu près selon la version de matplotlib.

## Organisation du dépôt

| Dossier | Rôle |
|---|---|
| `src/voltarget/` | toute la logique : données, variables, découpage, décision, métriques, modèles |
| `batch/` | les étapes numérotées, qui appellent `src/` sans copier de code |
| `tests/` | les garde-fous du cahier des charges, vérifiés par le code |
| `config.yaml` | la seule source des paramètres : graine, cible, levier, dates de découpage, empreinte des données |
| `docs/` | cahier des charges, figures, annexe IA |
| `data/` | fiche de données. Les fichiers sont régénérés et non versionnés |
| `reports/` | chiffres produits par `batch/`, ne pas éditer à la main |
| `app/`, `slides/` | API, interface et support de soutenance (rendu final) |

## Les cinq figures

| | |
|---|---|
| ![](docs/figures/01_prix_et_volatilite.png) | ![](docs/figures/02_memoire_de_la_volatilite.png) |
| Calme pendant des années, la vol peut quadrupler en quelques semaines. Le test 2015-2018 est masqué. | Le sens du marché ne se prévoit pas, son amplitude si : c'est ce qui rend le projet faisable. |
| ![](docs/figures/04_decoupage_temporel.png) | ![](docs/figures/05_metrique_asymetrique.png) |
| Découpage chronologique avec une purge de 5 séances aux frontières. | QLIKE punit plus fort la sous-estimation, l'erreur qui coûte le plus au gérant. |

## Usage de l'IA

Voir l'[annexe IA](docs/annexe-ia.md).

## Licence

Code sous licence MIT. Les données ne sont pas redistribuées : voir [`data/README.md`](data/README.md).
