"""Configuration commune de MarketPulse (univers et période)."""

INDEX = "^FCHI"
INSTRUMENT_A = "TTE.PA"
INSTRUMENT_B = "MC.PA"
ALL_TICKERS = [INDEX, INSTRUMENT_A, INSTRUMENT_B]

NAMES = {
    INDEX: "CAC 40",
    INSTRUMENT_A: "TotalEnergies",
    INSTRUMENT_B: "LVMH",
}

# Période figée de l'échantillon hors ligne (data/sample/prices_sample.csv)
SAMPLE_START = "2025-12-01"
SAMPLE_END = "2026-11-30"

# Historique cible en mode yahoo (jours calendaires)
LIVE_HISTORY_DAYS = 365
