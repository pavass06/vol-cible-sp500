# Journal des décisions

Chaque choix qui change le projet est consigné ici avec sa date, ses alternatives et sa raison. On ajoute en bas, on ne réécrit pas l'historique.

---

### D1 · 14/12/2026 · Sujet : la volatilité cible sur le S&P 500

- **Alternatives étudiées** :
  - prévoir un pic de stress (VIX en hausse de plus de 30 % sur 5 jours) pour déclencher une couverture ;
  - prévoir la vol du taux américain à 10 ans pour un desk d'options de taux ;
  - prévoir le sens du marché.
- **Choix** : la vol cible.
  - La décision est réelle (des fonds de vol cible existent, voir Harvey et al., 2018).
  - La cible est prévisible : la mémoire de la volatilité se voit sur la figure 2.
  - Le modèle de référence (HAR) est une OLS, ce qui tombe exactement sur le jalon 2.
  - Le sujet colle à nos deux profils, orientés marchés.
- **Écarté** :
  - le sens du marché, faute de signal (figure 2, panneau de gauche) ;
  - les pics de VIX, car l'événement est rare et le jalon 2 aurait été fragile ;
  - la vol des taux, gardée en extension possible.

### D2 · 14/12/2026 · Données : `arch.data.sp500` (1999-2018)

- **Alternatives** : `yfinance` (jusqu'à aujourd'hui), FRED, données intrajournalières (Oxford-Man, réalisées à 5 minutes).
- **Choix** : le jeu livré avec le paquet `arch`. Il s'installe par `pip` et ne dépend d'aucun site tiers ni d'aucune clé, ce qui garantit un `make reproduce` sur une machine propre. L'empreinte SHA-256 est figée dans `config.yaml`.
- **Prix payé** : pas de données après 2018 (voir `data/README.md`). L'extension par `yfinance` est le repli prévu.

### D3 · 14/12/2026 · Cible : variance des 5 séances suivantes, de clôture à clôture

- **Horizon de 5 jours** : une semaine de bourse. C'est assez long pour lisser le bruit d'un seul jour et assez court pour que la décision quotidienne ait un sens.
- **Clôture à clôture seulement** : l'ouverture vaut la clôture de la veille sur 40 % des séances, donc les estimateurs à fourchette sont écartés.
- **On modélise le log de la variance** : il est plus proche d'une loi normale et la prévision reste positive.

### D4 · 14/12/2026 · Découpage chronologique avec purge, test verrouillé

- **Découpage** : entraînement 1999-2010, validation 2011-2014, test 2015-2018.
- **Purge** : 5 séances retirées à chaque frontière, parce que la cible regarde 5 jours devant.
- **Test verrouillé** : il est masqué sur toutes les figures et n'est utilisé dans aucun réglage. Son ouverture, unique, sera consignée ici avec la date et le commit.

### D5 · 14/12/2026 · Métriques : QLIKE pour choisir, écart à la cible pour décider

- **QLIKE pour choisir** (Patton, 2011). Elle reste juste malgré un proxy de variance bruité, et elle est asymétrique comme le coût du gérant.
- **Écart à la cible pour décider** : écart absolu moyen de la vol mensuelle à 10 %, mois hors mandat, pire perte en M€.
- **Écarté** : le R² seul. Il récompense les bonnes prévisions dans le calme et dit peu des chocs.

### D6 · 14/12/2026 · Garde-fous de risque

- **Bornes d'exposition** : de 0 % à 150 %, sans vente à découvert.
- **Escalade** : une variation de plus de 50 points en une séance remonte au directeur des risques.
- **Critère d'arrêt écrit avant l'entraînement** : si le modèle ne bat pas le naïf en validation, on ne le déploie pas.

### D7 · 14/12/2026 · Barre naïve mesurée

En validation 2011-2014, la prévision naïve (vol du dernier mois) donne :

| QLIKE | Écart moyen à la cible | Mois hors mandat |
|---|---|---|
| 0,572 | 2,49 pts | 4,2 % |

Ce sont les seuils d'utilité du cahier des charges (`reports/reference_naive.md`).
