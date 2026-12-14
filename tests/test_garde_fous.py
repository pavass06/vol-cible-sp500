"""Les garde-fous du cahier des charges, vérifiés par le code.

    pytest -q
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voltarget.config import charger_config  # noqa: E402
from voltarget.data import charger_brut, controler  # noqa: E402
from voltarget.decision import exposition  # noqa: E402
from voltarget.features import construire_jeu  # noqa: E402
from voltarget.metrics import qlike  # noqa: E402
from voltarget.split import decouper  # noqa: E402

CFG = charger_config()


@pytest.fixture(scope="module")
def brut():
    return charger_brut()


@pytest.fixture(scope="module")
def jeu(brut):
    return construire_jeu(brut, CFG["cible"]["horizon_jours"], CFG["cible"]["annualisation"])


# --- Données -----------------------------------------------------------------

def test_donnees_propres(brut):
    bilan = controler(brut)
    assert bilan["lignes"] == 5031
    assert bilan["debut"] == "1999-01-04" and bilan["fin"] == "2018-12-31"


# --- Garde-fou 1 : aucune information postérieure à la clôture de t -----------

def test_variables_ignorent_le_futur(brut):
    """Les variables de la date t ne changent pas si l'on efface tout ce qui suit t."""
    t = pd.Timestamp("2008-10-10")
    complet = construire_jeu(brut)
    # on tronque à t + 5 séances pour que la cible de t reste calculable
    fin = brut.index[brut.index.get_loc(t) + 5]
    tronque = construire_jeu(brut.loc[:fin])
    colonnes = ["r", "rv_j", "rv_s", "rv_m", "r_neg"]
    pd.testing.assert_series_equal(complet.loc[t, colonnes], tronque.loc[t, colonnes])


def test_variables_insensibles_a_un_choc_futur(brut):
    """Un krach inventé le lendemain ne modifie pas les variables du jour."""
    t = pd.Timestamp("2006-06-01")
    choque = brut.copy()
    apres = choque.index > t
    choque.loc[apres, "Adj Close"] = choque.loc[apres, "Adj Close"] * 0.5
    a, b = construire_jeu(brut), construire_jeu(choque)
    colonnes = ["r", "rv_j", "rv_s", "rv_m", "r_neg"]
    pd.testing.assert_series_equal(a.loc[t, colonnes], b.loc[t, colonnes])
    # ... mais la cible, elle, le voit : elle est bien dans le futur
    assert a.loc[t, "var_fwd"] != pytest.approx(b.loc[t, "var_fwd"])


def test_cible_regarde_exactement_cinq_seances_devant(jeu):
    r = jeu["r"]
    t = jeu.index[100]
    pos = jeu.index.get_loc(t)
    attendu = 252 / 5 * float((r.iloc[pos + 1: pos + 6] ** 2).sum())
    assert jeu.loc[t, "var_fwd"] == pytest.approx(attendu)


# --- Garde-fou 2 : découpage chronologique et purge ---------------------------

def test_decoupage_chronologique_et_purge(jeu):
    blocs = decouper(jeu, CFG["decoupage"])
    e, v, t = blocs["entrainement"], blocs["validation"], blocs["test"]
    assert e.index.max() < v.index.min() < v.index.max() < t.index.min()
    purge = CFG["decoupage"]["purge_jours"]
    for avant, apres in ((e, v), (v, t)):
        # entre la dernière ligne gardée et la première du bloc suivant, au moins `purge` séances retirées
        ecart = jeu.index.get_loc(apres.index.min()) - jeu.index.get_loc(avant.index.max())
        assert ecart > purge
        # la cible de la dernière ligne gardée ne déborde pas sur le bloc suivant
        dernier_jour_cible = jeu.index[jeu.index.get_loc(avant.index.max()) + purge]
        assert dernier_jour_cible < apres.index.min()


def test_test_reste_2015_2018(jeu):
    t = decouper(jeu, CFG["decoupage"])["test"]
    assert t.index.min().year == 2015 and t.index.max().year == 2018


# --- Garde-fou 3 : levier plafonné, jamais de vente à découvert ---------------

@pytest.mark.parametrize("vol", [0.5, 3.0, 10.0, 40.0, 120.0])
def test_exposition_bornee(vol):
    d = CFG["decision"]
    w = exposition(pd.Series([vol]), d["vol_cible"], d["levier_min"], d["levier_max"])
    assert d["levier_min"] <= w.iloc[0] <= d["levier_max"]


def test_exposition_inverse_de_la_vol():
    d = CFG["decision"]
    w = exposition(pd.Series([20.0]), d["vol_cible"], d["levier_min"], d["levier_max"])
    assert w.iloc[0] == pytest.approx(0.5)  # vol prévue 20 % -> 50 % investi pour viser 10 %


# --- Métrique ------------------------------------------------------------------

def test_qlike_nulle_si_parfaite_et_asymetrique():
    assert qlike([4.0], [4.0]) == pytest.approx(0.0)
    sous = qlike([4.0], [2.0])   # variance prévue = moitié de la vraie
    sur = qlike([4.0], [8.0])    # variance prévue = double
    assert sous > sur > 0
    assert np.isfinite(sous)
