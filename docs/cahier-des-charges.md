# Cahier des charges : piloter un fonds à volatilité cible

> **Équipe** : Julien Pavassier, Antonin Cazals · **Catégorie** : Finance · **Jalon 1**, version du 14 décembre 2026
> Toute modification de ce document passe par une pull request et une entrée dans [`DECISIONS.md`](../DECISIONS.md).

## La question

**Chaque soir de bourse, la gérante du fonds « MQP Vol Cible 10 » doit-elle augmenter ou réduire son exposition au S&P 500, entre 0 % et 150 %, pour que la volatilité réalisée du fonds reste au plus près de 10 % par an, mesurée par l'écart absolu moyen entre la volatilité mensuelle et la cible sur 2015-2018 ?**

| Repère | Dans la question |
|---|---|
| Décision | augmenter ou réduire l'exposition au S&P 500, chaque soir, entre 0 % et 150 % |
| Mesure | l'écart absolu moyen entre la vol mensuelle réalisée du fonds et 10 % |
| Périmètre | l'indice S&P 500, en séances journalières, jugé sur 2015-2018 (période de test) |
| Responsable | la gérante du fonds, sous la validation du directeur des risques |

Le modèle ne prévoit pas le sens du marché. Il prévoit **l'amplitude** des mouvements des 5 prochaines séances. L'exposition s'en déduit : `exposition = 10 % / vol prévue`, bornée par les garde-fous.

![Ce qui est en jeu](figures/03_enjeu_de_la_decision.png)

---

## Les six lignes

### 1. Décision

- **Qui** : la gérante du fonds. Le directeur des risques fixe et signe les bornes (plafond, plancher, seuil d'escalade).
- **Quand** : chaque soir après la clôture de New York. L'exposition décidée s'applique à la séance suivante.
- **Entre quoi** : une exposition au S&P 500 de 0 % à 150 %. Le reste est en cash. Ce n'est pas un choix binaire : c'est une quantité, déduite de la vol prévue.
- **Le prix de chaque erreur** (ordres de grandeur pour 100 M€, calculs illustratifs) :

| Erreur | Ce qui se passe | Coût typique |
|---|---|---|
| **Vol sous-estimée** (prévue 10 %, réalisée 20 %) | le fonds est investi à 100 % au lieu de 50 %, il tourne à 20 % de vol | sur une mauvaise semaine (2 écarts-types), on perd environ **5,5 M€ au lieu de 2,8 M€** : 2,7 M€ de trop, et un dépassement de mandat à déclarer au client |
| **Vol surestimée** (prévue 20 %, réalisée 10 %) | le fonds est investi à 50 % au lieu de 100 % | on renonce à la prime de risque actions sur 50 M€ : avec 6 % par an, environ **60 k€ par semaine** |

Sous-estimer coûte des millions en une semaine, surestimer coûte des dizaines de milliers. Cette asymétrie guide le choix de la métrique (ligne 3) et du plafond de levier (ligne 4).

### 2. Cible

- **Colonne** : `var_fwd`, la variance réalisée des **5 séances suivantes**, annualisée : `var_fwd(t) = 252/5 × Σ r(t+k)²` pour k = 1 à 5, où `r` est le rendement logarithmique de clôture à clôture (en %). Le modèle prévoit son logarithme. La vol cible s'en déduit : `vol_fwd = √var_fwd`.
- **Horizon et date de connaissance** : la ligne datée t est construite à la clôture de t. Sa cible n'est connue qu'à la clôture de **t+5**. Tout ce qui est postérieur à la clôture de t est interdit en entrée (test automatique, voir ligne 4).
- **Ce que la colonne ne capture pas** :
  - les mouvements à l'intérieur de la journée : on n'a que des clôtures, donc un proxy plus bruité qu'une variance intrajournalière à 5 minutes ;
  - les sauts du week-end au-delà de la clôture du vendredi ;
  - la vol implicite (le VIX) : c'est une variable possible plus tard, pas la cible.

### 3. Métrique

- **Pour le décideur, en unités qu'il lit** :
  - l'**écart absolu moyen à la cible**, en points de vol : la moyenne de |vol mensuelle réalisée − 10 %| ;
  - la **part des mois hors mandat**, au-dessus de 15 % de vol ;
  - la **pire perte depuis un sommet**, en M€ pour 100 M€.
- **Pour choisir le modèle en validation** : **QLIKE**, `moyenne de v/h − log(v/h) − 1`, où v est la variance réalisée et h la variance prévue (Patton, 2011).
  - Elle est robuste au bruit du proxy de variance : le classement des modèles reste juste même si la « vraie » variance n'est pas observée.
  - Elle est **asymétrique**, comme le coût du gérant : sous-estimer la variance de moitié coûte 1,6 fois plus que la surestimer du double (figure ci-dessous).
  - L'erreur quadratique sur le log de la variance est rapportée en second.
- **Seuil d'utilité**, mesuré en validation 2011-2014 par [`batch/03_reference_naive.py`](../batch/03_reference_naive.py) :

| | S&P 500 détenu à 100 % | Fonds piloté, prévision naïve | **À battre** |
|---|---|---|---|
| QLIKE | n/a | 0,572 | **< 0,572** |
| Écart moyen à la cible | 4,8 pts | 2,5 pts | **< 2,5 pts** |
| Mois hors mandat | 27 % | 4,2 % | **≤ 4,2 %** |
| Pire perte (100 M€) | −19,4 M€ | −12,9 M€ | à surveiller |

Un modèle qui ne bat pas la prévision naïve sur QLIKE **et** sur l'écart à la cible n'entre pas dans le fonds. On garde alors la règle naïve, plus simple à expliquer.

![Pourquoi QLIKE](figures/05_metrique_asymetrique.png)

### 4. Garde-fous

Ce que le modèle ne doit jamais faire, même s'il score mieux. Chaque garde-fou est vérifié dans le code ([`tests/test_garde_fous.py`](../tests/test_garde_fous.py)) ou dans la configuration ([`config.yaml`](../config.yaml)).

| Famille | Garde-fou | Où c'est vérifié |
|---|---|---|
| Fuite | aucune variable postérieure à la clôture de t. Un krach inventé à t+1 ne change pas les variables de t | `test_variables_ignorent_le_futur`, `test_variables_insensibles_a_un_choc_futur` |
| Fuite | découpage chronologique, jamais aléatoire, avec une **purge de 5 séances** à chaque frontière, car la cible regarde 5 jours devant | `test_decoupage_chronologique_et_purge` |
| Fuite | le test 2015-2018 est **verrouillé** : il n'apparaît dans aucune figure ni aucun réglage, et il est ouvert une seule fois au rendu final | `test_test_reste_2015_2018`, journal `DECISIONS.md` |
| Risque | exposition **plafonnée à 150 %** et **jamais négative** (pas de vente à découvert), même si la vol prévue est très basse | `test_exposition_bornee`, `config.yaml` |
| Risque | une variation d'exposition de **plus de 50 points en une séance** est remontée au directeur des risques, qui valide avant exécution | `seuil_escalade` dans `config.yaml`, compté par `03_reference_naive.py` |
| Personnes | aucune donnée personnelle : le modèle ne décide rien sur des personnes physiques. Il n'est pas dans l'annexe III de l'AI Act (le scoring de crédit, lui, y est). Le dépôt documente tout de même le modèle (fiche de modèle, fiche de données) | `data/README.md` |
| Arrêt | critère écrit avant l'entraînement : si le modèle ne bat pas le naïf en validation (ligne 3), on ne le déploie pas | ce document |

### 5. Données

| | |
|---|---|
| **Source** | cours journaliers du S&P 500 (ouverture, plus haut, plus bas, clôture, volume), d'origine Yahoo Finance, distribués dans le paquet Python [`arch`](https://github.com/bashtage/arch) (`arch.data.sp500`) |
| **Licence** | paquet `arch` sous licence NCSA (open source). Les données d'origine relèvent des conditions de Yahoo Finance : usage pédagogique, fichier non redistribué dans le dépôt, régénéré par `make donnees` |
| **Accès** | ouvrable aujourd'hui sur toute machine avec `pip install arch`, sans compte ni clé d'API. Empreinte SHA-256 vérifiée à chaque exécution |
| **Période** | du 4 janvier 1999 au 31 décembre 2018 |
| **Lignes** | 5 031 séances brutes, 5 004 après calcul des variables et de la cible |
| **Lacunes connues** | (1) le jeu s'arrête fin 2018, donc ni le Covid ni 2022 ; (2) l'indice est hors dividendes ; (3) l'ouverture est égale à la clôture de la veille sur 40 % des séances anciennes, donc on n'utilise que les clôtures ; (4) pas de données intrajournalières |
| **Repli** | si `arch` cessait de livrer ce jeu : le même indice via `yfinance` (symbole `^GSPC`), même format, nouvelle empreinte consignée dans `DECISIONS.md`. Extension possible à 2019-2026 par la même voie |

Détail colonne par colonne : [`data/README.md`](../data/README.md).

![Prix et volatilité](figures/01_prix_et_volatilite.png)

### 6. Plan

**Trois modèles, comparés sur la validation, puis une seule fois sur le test :**

| | Modèle | Pourquoi |
|---|---|---|
| **Naïf** | la variance des 22 dernières séances, reconduite | ce que fait un gérant sans modèle. C'est la barre à battre, déjà mesurée |
| **Meilleur raisonnable** | **HAR** (Corsi, 2009) : régression **OLS** du log de la variance future sur le log des variances du jour, de la semaine et du mois | la référence de la littérature. Elle tient en trois coefficients interprétables et c'est notre OLS du jalon 2 |
| **Lourd** | gradient boosting sur les mêmes variables, plus les rendements négatifs (effet de levier) et des retards supplémentaires | vérifier que la complexité paie vraiment. Sinon, on garde le HAR |

Une prévision de vol est prévisible là où le rendement ne l'est pas : l'amplitude d'hier annonce celle de demain sur des mois.

![Mémoire de la volatilité](figures/02_memoire_de_la_volatilite.png)

**Jalons :**

| Date | Livrable |
|---|---|
| 14/12/2026 | Jalon 1 : ce cahier des charges, le dépôt reproductible, la barre naïve mesurée |
| fin janvier 2027 (date selon l'annonce de l'enseignant) | Jalon 2 : HAR en OLS, coefficients et diagnostic des résidus, QLIKE en validation contre le naïf, limites écrites |
| veille de la soutenance | Rendu final : modèle lourd, ouverture unique du test, API FastAPI (`/health`, `/predict`, `/version`), mémo client d'une page en euros, fiche de modèle, analyse AI Act |

**Qui fait quoi** (les rôles tournent à chaque jalon, chaque PR est relue par l'autre) :

| Rôle | Jalon 1 | Jalon 2 | Rendu final |
|---|---|---|---|
| Données et décision (pipeline, backtest, mémo) | Julien | Antonin | Julien |
| Modèle et validation | Antonin | Julien | Antonin |
| Revue (relit, relance `make reproduce`) | l'autre | l'autre | l'autre |

![Découpage](figures/04_decoupage_temporel.png)

---

## Qui nous sommes

### La persona

**Massilia Quant Partners** (société de gestion **fictive**, Marseille) gère le fonds **« MQP Vol Cible 10 »** : 100 M€ investis sur le S&P 500 avec une promesse au client, une volatilité de 10 % par an.

- **Nous** : la cellule quantitative de MQP.
- **Notre interlocutrice** : la gérante du fonds. Elle prend la décision chaque soir et lit le mémo client.
- **Le signataire** : le directeur des risques. Il valide le plafond de levier, le seuil d'escalade et la mise en production du modèle.
- **Le client final** : le comité d'investissement des porteurs de parts, qui reçoit chaque mois la vol réalisée du fonds.

### Les vraies personnes

*Chaque ligne est écrite par la personne elle-même.*

**Julien Pavassier** : élève de dernière année à Centrale Méditerranée, filière DDEFI (économie et finance), après une année de césure. J'ai fait un échange de recherche à Imperial College London (modèles multi-agents et Monte Carlo en C++ et Python), puis des expériences sur les dérivés : vente de dérivés actions chez HSBC, puis calibration SVI et stratégies d'options auprès d'un desk d'options de taux. **Métier visé** : trader quantitatif, en prop trading ou en hedge fund. **Pourquoi ce track** : le machine learning, c'est apprendre à décider sous incertitude avec des coûts asymétriques, et c'est le quotidien d'un trader. **Centres d'intérêt** : échecs, basket, surf, photographie.

**Antonin Cazals** : après une prépa MP, j'ai intégré Centrale Marseille puis suivi le M2 Probabilités et Finance (Damien Lamberton). J'ai fait un stage de quant chez EY. **Métier visé** : quant en finance de marché. **Pourquoi ce track** : le machine learning et la modélisation probabiliste sont devenus le cœur du métier de quant ; ce projet est l'occasion de les appliquer à une vraie décision de marché. **Centres d'intérêt** : la pêche (surtout la chasse sous-marine), la course à pied, les sports de combat et la lecture.

---

## Références

- Corsi, F. (2009). A Simple Approximate Long-Memory Model of Realized Volatility. *Journal of Financial Econometrics*, 7(2), 174-196.
- Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. *Journal of Econometrics*, 160(1), 246-256.
- Moreira, A. et Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4), 1611-1644.
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. et Van Hemert, O. (2018). The Impact of Volatility Targeting. *Journal of Portfolio Management*, 45(1), 14-33.
- Sheppard, K. *arch* : ARCH models in Python (jeu de données `sp500`). https://github.com/bashtage/arch
