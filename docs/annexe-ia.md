# Annexe IA

Cette annexe dit ce qu'un assistant IA a fait dans ce projet, ce que l'équipe a fait, et comment nous avons vérifié. Elle est tenue à jour à chaque jalon.

## Jalon 1 (14/12/2026)

**Outil** : Claude (Anthropic), en conversation, avec accès à un terminal.

**Ce que l'assistant a fait** :
- relu les pages publiques du cours (gabarit en six lignes, checklist de rendu) et résumé les attentes du jalon ;
- proposé trois sujets adaptés à nos profils ;
- écrit un premier jet du code (`src/`, `batch/`, `tests/`), des figures et de ce cahier des charges.

**Ce que l'équipe a fait** :
- choisi le sujet parmi les propositions ;
- choisi la persona et les profils ;
- relu le cahier des charges ligne par ligne ;
- relancé `make reproduce` ;
- vérifié les chiffres repris dans le texte contre `reports/` ;
- assumé chaque décision du [journal](../DECISIONS.md).

**Comment nous avons vérifié** :
- les chiffres cités dans le cahier des charges sont produits par `batch/03_reference_naive.py` et non recopiés à la main ;
- les garde-fous sont des tests exécutables (`tests/test_garde_fous.py`) ;
- les références bibliographiques ont été contrôlées une par une.

**Limite assumée** : nous devons pouvoir expliquer seuls chaque ligne de code à la soutenance. Tout ce que nous ne savons pas réexpliquer sera réécrit ou retiré avant le rendu final.
