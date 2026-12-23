"""Affiche le contrôle qualité des données. Usage : python scripts/check_data.py [sample|yahoo]"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data.loader import load_prices, quality_report  # noqa: E402


def main() -> None:
    source = sys.argv[1] if len(sys.argv) > 1 else "sample"
    prices = load_prices(source)
    report = quality_report(prices)
    print(f"Source : {source}")
    print(f"{report['rows']} jours, du {report['start']} au {report['end']}")
    print(f"Valeurs manquantes par serie : {report['missing_by_ticker']}")
    print(f"Dates incomplètes : {report['incomplete_dates'] or 'aucune'}")
    print(prices.tail())


if __name__ == "__main__":
    main()
