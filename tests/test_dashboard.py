"""Tests du dashboard : sans réseau et sans lancer de serveur."""

import numpy as np
import pandas as pd
from dash import Dash

from src.app.dashboard import LABEL_YAHOO, create_app, filter_period, info_banner, update_view
from src.data import load_prices

TICKERS = ["^FCHI", "TTE.PA", "MC.PA"]


def make_prices(rows):
    """Petit tableau de prix écrit à la main, une ligne par jour ouvré."""
    dates = pd.bdate_range("2026-01-05", periods=len(rows), name="date")
    return pd.DataFrame(rows, columns=TICKERS, index=dates).astype(float)


def test_create_app_avec_echantillon():
    app = create_app(load_prices("sample"))
    assert isinstance(app, Dash)
    assert "MarketPulse" in str(app.layout)


def test_un_mois_moins_de_dates_qu_un_an():
    prices = load_prices("sample")
    assert len(filter_period(prices, "1 mois")) < len(filter_period(prices, "1 an"))
    assert len(filter_period(prices, "1 an")) == len(prices)


def test_update_view_trois_courbes_et_kpi():
    figure, kpi, message = update_view(load_prices("sample"), "3 mois")
    assert len(figure.data) == 3
    assert [ligne["nom"] for ligne in kpi] == ["CAC 40", "TotalEnergies", "LVMH"]
    assert kpi[0]["ecart_vs_indice_pts"] is None  # pas d'écart pour l'indice
    assert message == ""


def test_update_view_tableau_trop_court():
    figure, kpi, message = update_view(make_prices([[100, 50, 200]]), "1 an")
    assert len(figure.data) == 0
    assert kpi == []
    assert "au moins 2 dates" in message


def test_update_view_signale_les_dates_retirees():
    prices = make_prices([[100, 50, 200], [101, np.nan, 201], [102, 52, 202]])
    figure, kpi, message = update_view(prices, "1 an")
    assert len(figure.data) == 3
    assert "1 dates retirées car incomplètes" in message


def test_bandeau_yahoo_signale_cours_provisoire():
    texte = info_banner(make_prices([[100, 50, 200], [101, 51, 201]]), LABEL_YAHOO)
    assert "Yahoo Finance (LIVE)" in texte
    assert "provisoire" in texte
