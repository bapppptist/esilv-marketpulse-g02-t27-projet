from src import config


def test_univers_un_indice_et_deux_instruments():
    assert config.ALL_TICKERS == ["^FCHI", "TTE.PA", "MC.PA"]
    assert len(set(config.ALL_TICKERS)) == 3


def test_aapl_exclu():
    assert "AAPL" not in config.ALL_TICKERS


def test_chaque_ticker_a_un_nom():
    for ticker in config.ALL_TICKERS:
        assert config.NAMES[ticker]
