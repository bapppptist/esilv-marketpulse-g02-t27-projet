# MarketPulse — TotalEnergies & LVMH vs CAC 40

Projet final Python / Git / Linux — ESILV A4, groupe g02, équipe t27.

MarketPulse télécharge un an de cours de **TotalEnergies** (`TTE.PA`) et de **LVMH** (`MC.PA`), les compare à leur indice de référence, le **CAC 40** (`^FCHI`), et affiche le résultat dans un dashboard Dash : courbes en base 100, performances et écarts face à l'indice.

- Cahier des charges : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Backlog : [Issues GitHub](https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet/issues)

> Statut : en construction (squelette + CI). Le lancement du dashboard sera disponible après l'Issue #5.

## Équipe

| Membre | GitHub |
|---|---|
| Baptiste (référent) | `bapppptist` |
| Théo | `theoblaisot27` |
| Loïc | `LOLO-dot-tech` |
| Maxime | `maxime123456789517` |

## Installation (Linux / Codespaces)

```bash
git clone https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet.git
```

```bash
cd esilv-marketpulse-g02-t27-projet
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

## Lancement

Avec l'échantillon hors ligne (aucun accès internet nécessaire) :

```bash
./scripts/run_app.sh sample
```

Avec les données Yahoo Finance du jour :

```bash
./scripts/run_app.sh yahoo
```

## Vérifications (identiques à la CI)

```bash
./scripts/check.sh
```

Ce script lance `ruff check .`, `ruff format --check .` et `pytest -q`. La CI GitHub Actions fait la même chose à chaque Pull Request, sans accès réseau.

## Arborescence

```
src/config.py      univers (tickers, noms) et période
src/data/          acquisition et normalisation des prix
src/analytics/     alignement, rendements, base 100, performance relative
src/app/           dashboard Dash
tests/             tests pytest (données déterministes, hors ligne)
scripts/           scripts de lancement et de vérification
docs/              cahier des charges
```

## Source des données et limites

- Source : Yahoo Finance via `yfinance`. L'échantillon `data/sample/` est un **extrait figé**, pas une donnée LIVE.
- Prix de clôture non ajustés : les dividendes ne sont pas comptés (voir le cahier des charges, section 4).

## Workflow Git de l'équipe

Issue → branche `feature/issue-N-...` depuis `main` à jour → Pull Request avec `Closes #N` → relecture par un autre membre → merge. Aucun commit direct sur `main`.
