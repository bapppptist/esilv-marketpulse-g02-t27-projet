"""Tests de la couche de données, sans aucun accès réseau."""

import sys
import types

import numpy as np
import pandas as pd
import pytest

from src import config
from src.data import loader
from src.data.loader import (
    DataUnavailableError,
    load_prices,
    normalize_prices,
    quality_report,
    read_sample,
)

TICKERS = config.ALL_TICKERS


def make_raw(dates, values=None):
    values = values or {t: [100.0 + i for i in range(len(dates))] for t in TICKERS}
    return pd.DataFrame(values, index=pd.to_datetime(dates))


# --- normalize_prices -------------------------------------------------------


def test_normalize_format_commun():
    raw = make_raw(["2026-01-05", "2026-01-06"])
    prices = normalize_prices(raw)
    assert list(prices.columns) == TICKERS
    assert isinstance(prices.index, pd.DatetimeIndex)
    assert prices.index.name == "date"
    assert all(pd.api.types.is_float_dtype(d) for d in prices.dtypes)


def test_normalize_trie_et_supprime_les_doublons():
    raw = make_raw(["2026-01-07", "2026-01-05", "2026-01-07"])
    raw.iloc[2] = [1.0, 2.0, 3.0]  # le doublon le plus récent est gardé
    prices = normalize_prices(raw)
    assert prices.index.is_monotonic_increasing
    assert not prices.index.has_duplicates
    assert prices.loc["2026-01-07", "^FCHI"] == 1.0


def test_normalize_remet_les_colonnes_dans_l_ordre():
    raw = make_raw(["2026-01-05"])[["MC.PA", "^FCHI", "TTE.PA"]]
    raw["AUTRE"] = 1.0
    assert list(normalize_prices(raw).columns) == TICKERS


def test_normalize_enleve_le_fuseau_horaire():
    raw = make_raw(["2026-01-05", "2026-01-06"])
    raw.index = raw.index.tz_localize("Europe/Paris")
    prices = normalize_prices(raw)
    assert prices.index.tz is None
    assert prices.index[0] == pd.Timestamp("2026-01-05")


def test_normalize_garde_les_trous_partiels():
    raw = make_raw(["2026-01-05", "2026-01-06"])
    raw.loc["2026-01-06", "MC.PA"] = np.nan
    prices = normalize_prices(raw)
    assert len(prices) == 2
    assert np.isnan(prices.loc["2026-01-06", "MC.PA"])


def test_normalize_supprime_les_lignes_entierement_vides():
    raw = make_raw(["2026-01-05", "2026-01-06"])
    raw.loc["2026-01-06"] = np.nan
    assert len(normalize_prices(raw)) == 1


def test_normalize_convertit_le_texte_en_nombre():
    raw = make_raw(["2026-01-05"]).astype(str)
    assert normalize_prices(raw).iloc[0, 0] == 100.0


def test_erreur_si_tableau_vide():
    with pytest.raises(DataUnavailableError, match="vide"):
        normalize_prices(pd.DataFrame())


def test_erreur_si_serie_absente():
    raw = make_raw(["2026-01-05"]).drop(columns=["TTE.PA"])
    with pytest.raises(DataUnavailableError, match="TTE.PA"):
        normalize_prices(raw)


def test_erreur_si_serie_sans_aucune_valeur():
    raw = make_raw(["2026-01-05", "2026-01-06"])
    raw["MC.PA"] = np.nan
    with pytest.raises(DataUnavailableError, match="MC.PA"):
        normalize_prices(raw)


# --- échantillon CSV --------------------------------------------------------


def write_csv(path, body):
    path.write_text("# ECHANTILLON FIGE\n# commentaire\n" + body, encoding="utf-8")
    return path


def test_read_sample_ignore_les_commentaires(tmp_path):
    csv = write_csv(
        tmp_path / "s.csv",
        "date,^FCHI,TTE.PA,MC.PA\n2026-01-06,7500,60,700\n2026-01-05,7450,59.5,690\n",
    )
    prices = read_sample(csv)
    assert list(prices.columns) == TICKERS
    assert prices.index[0] == pd.Timestamp("2026-01-05")
    assert prices.loc["2026-01-06", "MC.PA"] == 700.0


def test_read_sample_fichier_absent(tmp_path):
    with pytest.raises(DataUnavailableError, match="download_sample"):
        read_sample(tmp_path / "absent.csv")


def test_load_prices_sample_avec_chemin(tmp_path):
    csv = write_csv(tmp_path / "s.csv", "date,^FCHI,TTE.PA,MC.PA\n2026-01-05,1,2,3\n")
    assert load_prices("sample", path=csv).shape == (1, 3)


def test_load_prices_source_inconnue():
    with pytest.raises(ValueError, match="Source inconnue"):
        load_prices("bloomberg")


@pytest.mark.skipif(not loader.SAMPLE_PATH.exists(), reason="échantillon pas encore généré")
def test_echantillon_versionne_est_valide():
    text = loader.SAMPLE_PATH.read_text(encoding="utf-8")
    assert text.startswith("# ECHANTILLON FIGE")
    prices = load_prices("sample")
    assert list(prices.columns) == TICKERS
    assert prices.index.min() >= pd.Timestamp(config.SAMPLE_START)
    assert prices.index.max() <= pd.Timestamp(config.SAMPLE_END)
    assert len(prices) > 200  # environ 255 jours de bourse par an


# --- Yahoo Finance (simulé, aucun appel réseau) -----------------------------


def fake_yfinance(monkeypatch, result=None, error=None):
    calls = {}

    def download(tickers, **kwargs):
        calls["tickers"] = tickers
        calls.update(kwargs)
        if error:
            raise error
        return result

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(download=download))
    return calls


def yahoo_like_frame():
    dates = pd.to_datetime(["2026-01-05", "2026-01-06"])
    columns = pd.MultiIndex.from_product([["Adj Close", "Close", "Volume"], TICKERS])
    data = np.arange(len(dates) * len(columns), dtype=float).reshape(len(dates), -1)
    return pd.DataFrame(data, index=dates, columns=columns)


def test_download_yahoo_prend_close_non_ajuste(monkeypatch):
    calls = fake_yfinance(monkeypatch, result=yahoo_like_frame())
    prices = loader.download_yahoo(start="2026-01-01", end="2026-01-31")
    assert calls["auto_adjust"] is False
    assert calls["end"] == "2026-02-01"  # fin incluse
    assert list(prices.columns) == TICKERS
    assert prices.iloc[0].tolist() == [3.0, 4.0, 5.0]  # bloc "Close", pas "Adj Close"


def test_download_yahoo_reponse_vide(monkeypatch):
    fake_yfinance(monkeypatch, result=pd.DataFrame())
    with pytest.raises(DataUnavailableError, match="aucune donnée"):
        loader.download_yahoo()


def test_download_yahoo_erreur_reseau(monkeypatch):
    fake_yfinance(monkeypatch, error=ConnectionError("timeout"))
    with pytest.raises(DataUnavailableError, match="ne répond pas"):
        loader.download_yahoo()


# --- contrôle qualité -------------------------------------------------------


def test_quality_report():
    raw = make_raw(["2026-01-05", "2026-01-06", "2026-01-07"])
    raw.loc["2026-01-06", "TTE.PA"] = np.nan
    report = quality_report(normalize_prices(raw))
    assert report["rows"] == 3
    assert report["start"] == "2026-01-05"
    assert report["missing_by_ticker"]["TTE.PA"] == 1
    assert report["incomplete_dates"] == ["2026-01-06"]
