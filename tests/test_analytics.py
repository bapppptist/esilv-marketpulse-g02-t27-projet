"""Tests de src/analytics : déterministes, sans réseau."""

import numpy as np
import pandas as pd
import pytest

from src.analytics import (
    align_series,
    annualized_volatility,
    base_100,
    cumulative_performance,
    daily_returns,
    relative_performance,
    summary_table,
)
from src.data import load_prices

TICKERS = ["^FCHI", "TTE.PA", "MC.PA"]


def make_prices(rows):
    """Petit tableau de prix écrit à la main, une ligne par jour ouvré."""
    dates = pd.bdate_range("2026-01-05", periods=len(rows), name="date")
    return pd.DataFrame(rows, columns=TICKERS, index=dates).astype(float)


def test_align_trois_series_deja_alignees():
    prices = make_prices([[100, 50, 200], [101, 51, 201], [102, 52, 202]])
    pd.testing.assert_frame_equal(align_series(prices), prices)


def test_align_retire_une_date_presente_pour_une_seule_serie():
    prices = make_prices([[100, 50, 200], [101, None, None], [102, 52, 202]])
    aligned = align_series(prices)
    assert len(aligned) == 2
    assert prices.index[1] not in aligned.index


def test_align_retire_une_valeur_manquante():
    prices = make_prices([[100, 50, 200], [101, 51, None], [102, 52, 202]])
    aligned = align_series(prices)
    assert len(aligned) == 2
    assert not aligned.isna().any().any()


def test_base_100_commence_a_100():
    prices = make_prices([[7000, 60, 700], [7100, 61, 690]])
    base = base_100(prices)
    assert (base.iloc[0] == 100).all()
    assert base.loc[base.index[1], "^FCHI"] == pytest.approx(100 * 7100 / 7000)


def test_rendements_calculables_a_la_main():
    # 100 -> 110 -> 99 : +10 % puis -10 %
    prices = make_prices([[100, 100, 50], [110, 110, 50], [99, 99, 50]])
    rendements = daily_returns(prices)
    assert len(rendements) == 2
    assert rendements["TTE.PA"].tolist() == pytest.approx([0.10, -0.10])
    assert rendements["MC.PA"].tolist() == pytest.approx([0.0, 0.0])


def test_performance_cumulee_et_relative():
    # Indice +5 %, TTE +20 %, LVMH -10 %
    prices = make_prices([[100, 100, 100], [105, 120, 90]])
    perf = cumulative_performance(prices)
    assert perf["^FCHI"] == pytest.approx(5.0)
    assert perf["TTE.PA"] == pytest.approx(20.0)
    assert perf["MC.PA"] == pytest.approx(-10.0)

    ecart = relative_performance(prices)
    assert list(ecart.index) == ["TTE.PA", "MC.PA"]
    assert ecart["TTE.PA"] == pytest.approx(15.0)
    assert ecart["MC.PA"] == pytest.approx(-15.0)


def test_volatilite_nulle_pour_une_serie_constante():
    prices = make_prices([[100, 50, 200]] * 5)
    vol = annualized_volatility(prices)
    assert (vol == 0).all()


@pytest.mark.parametrize(
    "fonction",
    [
        align_series,
        daily_returns,
        base_100,
        cumulative_performance,
        relative_performance,
        annualized_volatility,
        summary_table,
    ],
)
@pytest.mark.parametrize("rows", [[], [[100, 50, 200]]], ids=["vide", "une_date"])
def test_value_error_si_moins_de_deux_dates(fonction, rows):
    with pytest.raises(ValueError):
        fonction(make_prices(rows))


def test_summary_table_sur_echantillon_reel():
    table = summary_table(load_prices("sample"))
    assert len(table) == 3
    assert list(table.columns) == [
        "nom",
        "performance_pct",
        "ecart_vs_indice_pts",
        "volatilite_pct",
        "debut",
        "fin",
        "nb_jours",
    ]
    assert np.isfinite(table["performance_pct"]).all()
    assert np.isfinite(table["volatilite_pct"]).all()
    assert np.isnan(table.loc["^FCHI", "ecart_vs_indice_pts"])
    assert np.isfinite(table.loc[["TTE.PA", "MC.PA"], "ecart_vs_indice_pts"]).all()
