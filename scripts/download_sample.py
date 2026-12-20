"""Télécharge l'échantillon figé data/sample/prices_sample.csv depuis Yahoo Finance.

Usage (depuis la racine du dépôt, avec accès internet) :
    python scripts/download_sample.py
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config  # noqa: E402
from src.data.loader import SAMPLE_PATH, download_yahoo, quality_report  # noqa: E402


def main() -> None:
    prices = download_yahoo(start=config.SAMPLE_START, end=config.SAMPLE_END)
    SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    header = (
        "# ECHANTILLON FIGE - ce ne sont PAS des donnees LIVE\n"
        f"# Source : Yahoo Finance (yfinance), cloture non ajustee, telecharge le {now}\n"
        f"# Periode demandee : {config.SAMPLE_START} -> {config.SAMPLE_END}\n"
    )
    with open(SAMPLE_PATH, "w", encoding="utf-8") as f:
        f.write(header)
        prices.to_csv(f, float_format="%.4f")

    report = quality_report(prices)
    print(f"Ecrit : {SAMPLE_PATH}")
    print(f"{report['rows']} jours, du {report['start']} au {report['end']}")
    print(f"Valeurs manquantes par serie : {report['missing_by_ticker']}")


if __name__ == "__main__":
    main()
