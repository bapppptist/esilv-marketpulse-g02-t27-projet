"""Dashboard Dash de MarketPulse : TotalEnergies & LVMH vs CAC 40 (Issue #5).

Lancement : python -m src.app.dashboard --source sample|yahoo [--port 8050]
"""

import argparse

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dash_table, dcc, html

from src import config
from src.analytics import align_series, base_100, summary_table
from src.data import DataUnavailableError, load_prices

TITRE = "MarketPulse — TotalEnergies & LVMH vs CAC 40"
LABEL_SAMPLE = "ÉCHANTILLON figé — pas des données LIVE"
LABEL_YAHOO = "Yahoo Finance (LIVE)"

# Choix de période : libellé affiché -> nombre de mois (None = toute la période)
PERIODES = {"1 mois": 1, "3 mois": 3, "6 mois": 6, "1 an": None}
PERIODE_DEFAUT = "1 an"

VERT = "#1a7f37"
ROUGE = "#cf222e"


def filter_period(prices: pd.DataFrame, periode: str) -> pd.DataFrame:
    """Garde les dates de la période choisie, en comptant à partir de la dernière date."""
    mois = PERIODES[periode]
    if mois is None or prices.empty:
        return prices
    debut = prices.index.max() - pd.DateOffset(months=mois)
    return prices[prices.index >= debut]


def build_figure(courbes: pd.DataFrame) -> go.Figure:
    """Graphique base 100 : une courbe par série, l'indice en gris pointillé."""
    fig = go.Figure()
    for ticker in courbes.columns:
        style = dict(color="grey", dash="dot") if ticker == config.INDEX else {}
        fig.add_trace(
            go.Scatter(
                x=courbes.index,
                y=courbes[ticker],
                mode="lines",
                name=config.NAMES.get(ticker, ticker),
                line=style,
            )
        )
    fig.add_hline(y=100, line_width=1, line_color="black")
    fig.update_layout(
        yaxis_title="Base 100",
        xaxis_title="Date",
        hovermode="x unified",
        margin=dict(l=40, r=20, t=30, b=40),
    )
    return fig


def build_kpi_rows(table: pd.DataFrame) -> list[dict]:
    """Met le tableau de summary_table au format attendu par le DataTable."""
    rows = []
    for _, ligne in table.iterrows():
        ecart = ligne["ecart_vs_indice_pts"]
        rows.append(
            {
                "nom": ligne["nom"],
                "performance_pct": round(ligne["performance_pct"], 2),
                "ecart_vs_indice_pts": None if pd.isna(ecart) else round(ecart, 2),
                "volatilite_pct": round(ligne["volatilite_pct"], 2),
                "nb_jours": int(ligne["nb_jours"]),
            }
        )
    return rows


def update_view(prices: pd.DataFrame, periode: str) -> tuple[go.Figure, list[dict], str]:
    """Logique du callback : filtre la période PUIS recalcule base 100 et KPI.

    Renvoie (figure, lignes du tableau KPI, message). En cas de données
    insuffisantes, la figure est vide et le message explique pourquoi.
    """
    sous_periode = filter_period(prices, periode)
    messages = []

    retirees = len(sous_periode) - len(sous_periode.dropna(how="any"))
    if retirees:
        messages.append(f"{retirees} dates retirées car incomplètes.")

    try:
        aligned = align_series(sous_periode)
        courbes = base_100(aligned)
        table = summary_table(aligned)
    except ValueError:
        messages.append(
            f"Pas assez de données sur la période « {periode} » : "
            "il faut au moins 2 dates communes aux trois séries."
        )
        return go.Figure(), [], " ".join(messages)

    return build_figure(courbes), build_kpi_rows(table), " ".join(messages)


def info_banner(prices: pd.DataFrame, source_label: str) -> str:
    """Texte du bandeau : source, période, fréquence et unités."""
    debut = prices.index.min().date().isoformat()
    fin = prices.index.max().date().isoformat()
    texte = (
        f"Source : {source_label} | Période : {debut} → {fin} | "
        "Fréquence : quotidienne | Unités : base 100, %"
    )
    if source_label == LABEL_YAHOO:
        texte += " | Le dernier cours peut être provisoire si la séance est en cours."
    return texte


def create_app(prices: pd.DataFrame, source_label: str = LABEL_SAMPLE) -> Dash:
    """Construit l'application Dash (sans lancer de serveur)."""
    app = Dash(__name__, title="MarketPulse")

    colonnes = [
        {"name": "Série", "id": "nom"},
        {"name": "Performance (%)", "id": "performance_pct", "type": "numeric"},
        {"name": "Écart vs CAC 40 (pts)", "id": "ecart_vs_indice_pts", "type": "numeric"},
        {"name": "Volatilité annualisée (%)", "id": "volatilite_pct", "type": "numeric"},
        {"name": "Jours de bourse", "id": "nb_jours", "type": "numeric"},
    ]
    couleurs_ecart = [
        {
            "if": {"filter_query": "{ecart_vs_indice_pts} > 0", "column_id": "ecart_vs_indice_pts"},
            "color": VERT,
            "fontWeight": "bold",
        },
        {
            "if": {"filter_query": "{ecart_vs_indice_pts} < 0", "column_id": "ecart_vs_indice_pts"},
            "color": ROUGE,
            "fontWeight": "bold",
        },
    ]

    app.layout = html.Div(
        style={"fontFamily": "sans-serif", "maxWidth": "1000px", "margin": "auto"},
        children=[
            html.H1(TITRE),
            html.P(info_banner(prices, source_label), id="bandeau"),
            dcc.RadioItems(
                id="periode",
                options=list(PERIODES),
                value=PERIODE_DEFAUT,
                inline=True,
            ),
            dcc.Graph(id="graphique"),
            dash_table.DataTable(
                id="kpi",
                columns=colonnes,
                style_data_conditional=couleurs_ecart,
                style_cell={"textAlign": "left", "padding": "6px"},
            ),
            html.P(id="message", style={"color": ROUGE}),
        ],
    )

    @app.callback(
        Output("graphique", "figure"),
        Output("kpi", "data"),
        Output("message", "children"),
        Input("periode", "value"),
    )
    def on_period_change(periode):
        return update_view(prices, periode)

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Dashboard MarketPulse")
    parser.add_argument("--source", choices=["sample", "yahoo"], default="sample")
    parser.add_argument("--port", type=int, default=8050)
    args = parser.parse_args()

    try:
        prices = load_prices(args.source)
    except DataUnavailableError as exc:
        print(f"Données indisponibles : {exc}")
        print("Relancez avec les données hors ligne : python -m src.app.dashboard --source sample")
        return

    label = LABEL_YAHOO if args.source == "yahoo" else LABEL_SAMPLE
    app = create_app(prices, label)
    app.run(host="0.0.0.0", port=args.port, debug=False)


if __name__ == "__main__":
    main()
