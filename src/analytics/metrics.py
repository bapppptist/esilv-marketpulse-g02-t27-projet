"""Indicateurs financiers de MarketPulse (Issue #4).

Toutes les fonctions de calcul alignent d'abord les séries sur les dates
communes (sans interpolation) et lèvent une ValueError s'il reste moins
de 2 dates.
"""

import numpy as np
import pandas as pd

from src import config

JOURS_BOURSE_PAR_AN = 252


def align_series(prices: pd.DataFrame) -> pd.DataFrame:
    """Garde uniquement les dates où les trois séries ont une valeur (pas d'interpolation)."""
    aligned = prices.dropna(how="any")
    if len(aligned) < 2:
        raise ValueError(
            "Données insuffisantes : il faut au moins 2 dates communes aux trois "
            f"séries après alignement (trouvé : {len(aligned)})."
        )
    return aligned


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Rendements simples P_t / P_{t-1} - 1, première ligne retirée."""
    aligned = align_series(prices)
    return aligned.pct_change().iloc[1:]


def base_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Chaque série vaut exactement 100 à la première date."""
    aligned = align_series(prices)
    return 100 * (aligned / aligned.iloc[0])


def cumulative_performance(prices: pd.DataFrame) -> pd.Series:
    """Performance totale en % : 100 * (P_fin / P_début - 1), une valeur par ticker."""
    aligned = align_series(prices)
    perf = 100 * (aligned.iloc[-1] / aligned.iloc[0] - 1)
    perf.name = "performance_pct"
    return perf


def relative_performance(prices: pd.DataFrame, benchmark: str = "^FCHI") -> pd.Series:
    """Performance de TTE.PA et MC.PA moins celle de l'indice, en points de %."""
    perf = cumulative_performance(prices)
    if benchmark not in perf.index:
        raise ValueError(f"L'indice de référence {benchmark} est absent des données.")
    ecart = (perf - perf[benchmark]).drop(benchmark)
    ecart.name = "ecart_vs_indice_pts"
    return ecart


def annualized_volatility(prices: pd.DataFrame) -> pd.Series:
    """Écart-type des rendements quotidiens x racine de 252, en %."""
    rendements = daily_returns(prices)
    vol = 100 * rendements.std() * np.sqrt(JOURS_BOURSE_PAR_AN)
    vol.name = "volatilite_pct"
    return vol


def summary_table(prices: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par ticker (index = ticker) : nom, performance_pct,
    ecart_vs_indice_pts (NaN pour l'indice), volatilite_pct, debut, fin, nb_jours."""
    aligned = align_series(prices)
    table = pd.DataFrame(index=pd.Index(aligned.columns, name="ticker"))
    table["nom"] = [config.NAMES.get(ticker, ticker) for ticker in table.index]
    table["performance_pct"] = cumulative_performance(aligned)
    # relative_performance n'a pas de ligne pour l'indice : pandas y met NaN.
    table["ecart_vs_indice_pts"] = relative_performance(aligned)
    table["volatilite_pct"] = annualized_volatility(aligned)
    table["debut"] = aligned.index[0]
    table["fin"] = aligned.index[-1]
    table["nb_jours"] = len(aligned)
    return table
