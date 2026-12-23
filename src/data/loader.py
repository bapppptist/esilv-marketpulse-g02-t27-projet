"""Acquisition et normalisation des prix des trois séries MarketPulse.

Toutes les fonctions publiques renvoient le « tableau de prix » commun décrit dans
docs/PROJECT_SCOPE.md (section 5) :

- index : DatetimeIndex nommé ``date``, trié, sans doublon, sans fuseau horaire ;
- colonnes : exactement ``config.ALL_TICKERS`` (dans cet ordre) ;
- valeurs : float (prix de clôture non ajusté), NaN autorisé avant l'alignement.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src import config

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_PATH = PROJECT_ROOT / "data" / "sample" / "prices_sample.csv"

SOURCES = ("sample", "yahoo")


class DataUnavailableError(Exception):
    """Une série est absente, vide, ou la source ne répond pas."""


def normalize_prices(raw: pd.DataFrame, tickers: list[str] | None = None) -> pd.DataFrame:
    """Met un tableau brut au format commun et vérifie qu'aucune série n'est vide."""
    tickers = list(tickers or config.ALL_TICKERS)
    if raw is None or raw.empty:
        raise DataUnavailableError("Aucune donnée reçue : le tableau de prix est vide.")

    missing = [t for t in tickers if t not in raw.columns]
    if missing:
        raise DataUnavailableError(f"Série(s) absente(s) des données : {', '.join(missing)}.")

    prices = raw[tickers].apply(pd.to_numeric, errors="coerce").astype(float)

    index = pd.to_datetime(prices.index)
    if index.tz is not None:
        index = index.tz_localize(None)
    prices.index = index.normalize()
    prices.index.name = "date"
    prices.columns.name = None

    prices = prices[~prices.index.duplicated(keep="last")].sort_index()
    prices = prices.dropna(how="all")

    empty = [t for t in tickers if prices[t].isna().all()]
    if empty:
        raise DataUnavailableError(
            f"Série(s) sans aucune valeur sur la période : {', '.join(empty)}."
        )
    return prices


def read_sample(path: Path | str = SAMPLE_PATH) -> pd.DataFrame:
    """Lit l'échantillon figé (hors ligne). Les lignes commençant par # sont ignorées."""
    path = Path(path)
    if not path.exists():
        raise DataUnavailableError(
            f"Échantillon introuvable : {path}. Lancez `python scripts/download_sample.py`."
        )
    raw = pd.read_csv(path, comment="#", index_col="date", parse_dates=["date"])
    return normalize_prices(raw)


def download_yahoo(
    start: date | str | None = None,
    end: date | str | None = None,
    tickers: list[str] | None = None,
) -> pd.DataFrame:
    """Télécharge les clôtures non ajustées sur Yahoo Finance.

    ``end`` est inclus (yfinance l'exclut, on ajoute donc un jour). Par défaut :
    les ``config.LIVE_HISTORY_DAYS`` derniers jours.
    """
    import yfinance as yf  # import local : les tests et le mode sample n'en ont pas besoin

    tickers = list(tickers or config.ALL_TICKERS)
    end_date = pd.Timestamp(end).date() if end else date.today()
    start_date = (
        pd.Timestamp(start).date() if start else end_date - timedelta(config.LIVE_HISTORY_DAYS)
    )

    try:
        raw = yf.download(
            tickers,
            start=start_date.isoformat(),
            end=(end_date + timedelta(days=1)).isoformat(),
            interval="1d",
            auto_adjust=False,
            progress=False,
            group_by="column",
        )
    except Exception as exc:  # erreur réseau, API modifiée, limite de requêtes...
        raise DataUnavailableError(f"Yahoo Finance ne répond pas : {exc}") from exc

    if raw is None or raw.empty:
        raise DataUnavailableError("Yahoo Finance n'a renvoyé aucune donnée.")

    if isinstance(raw.columns, pd.MultiIndex):
        if "Close" not in raw.columns.get_level_values(0):
            raise DataUnavailableError("Colonne 'Close' absente de la réponse Yahoo Finance.")
        closes = raw["Close"]
    else:  # un seul ticker demandé
        closes = raw[["Close"]].rename(columns={"Close": tickers[0]})

    return normalize_prices(closes, tickers)


def load_prices(source: str = "sample", path: Path | str | None = None) -> pd.DataFrame:
    """Point d'entrée unique : ``source`` vaut ``"sample"`` (hors ligne) ou ``"yahoo"``."""
    if source == "sample":
        return read_sample(path or SAMPLE_PATH)
    if source == "yahoo":
        return download_yahoo()
    raise ValueError(f"Source inconnue : {source!r}. Valeurs possibles : {', '.join(SOURCES)}.")


def quality_report(prices: pd.DataFrame) -> dict:
    """Résumé de contrôle qualité, affichable dans le terminal ou le dashboard."""
    incomplete = prices.index[prices.isna().any(axis=1)]
    return {
        "start": prices.index.min().date().isoformat() if len(prices) else None,
        "end": prices.index.max().date().isoformat() if len(prices) else None,
        "rows": int(len(prices)),
        "missing_by_ticker": {t: int(prices[t].isna().sum()) for t in prices.columns},
        "incomplete_dates": [d.date().isoformat() for d in incomplete],
    }
