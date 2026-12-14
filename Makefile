# Tout le projet se reconstruit avec une commande : make reproduce
PY ?= python3

.PHONY: setup reproduce donnees figures reference test clean

setup:            ## installe les dépendances
	$(PY) -m pip install -r requirements.txt

reproduce: donnees figures reference test   ## reconstruit données, figures, chiffres, puis teste
	@echo "OK : tout est reconstruit et les garde-fous passent."

donnees:          ## données brutes (empreinte SHA-256 vérifiée) -> data/processed/dataset.csv
	$(PY) batch/01_preparer_donnees.py

figures: donnees  ## figures d'exploration -> docs/figures/
	$(PY) batch/02_figures_exploration.py

reference: donnees  ## la barre à battre (modèle naïf) -> reports/reference_naive.md
	$(PY) batch/03_reference_naive.py

test:             ## garde-fous vérifiés par le code
	$(PY) -m pytest -q

clean:
	rm -rf data/raw data/processed .pytest_cache
