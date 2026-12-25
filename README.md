# MarketPulse — TotalEnergies & LVMH vs CAC 40

Projet final Python / Git / Linux — ESILV A4, groupe g02, équipe t27.

MarketPulse télécharge un an de cours de **TotalEnergies** (`TTE.PA`) et de **LVMH** (`MC.PA`), les compare à leur indice de référence, le **CAC 40** (`^FCHI`), et affiche le résultat dans un dashboard Dash : courbes en base 100, performances et écarts face à l'indice.

- Cahier des charges : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Backlog : [Issues GitHub](https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet/issues)

## Aperçu du dashboard

Le dashboard permet de comparer l'évolution de TotalEnergies et LVMH
à celle du CAC 40, avec des courbes en base 100, des indicateurs
de performance et un sélecteur de période.

![Dashboard MarketPulse](docs/img/dashboard.png)

## Équipe

| Membre | GitHub |
|---|---|
| Baptiste (référent) | `bapppptist` |
| Théo | `theoblaisot27` |
| Loïc | `LOLO-dot-tech` |
| Maxime | `maxime123456789517` |

## Installation (Linux / Codespaces)

```bash
git clone [https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet.git](https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet.git)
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

```text
src/config.py      univers (tickers, noms) et période
src/data/          acquisition et normalisation des prix
src/analytics/     alignement, rendements, base 100, performance relative
src/app/           dashboard Dash
data/sample/       échantillon figé hors ligne (prices_sample.csv)
tests/             tests pytest (données déterministes, hors ligne)
scripts/           scripts de lancement et de vérification
docs/              cahier des charges
docs/img/          capture d'écran du dashboard
CHANGELOG.md       historique des versions
```

## Workflow Git de l'équipe

Issue → branche `feature/issue-N-...` depuis `main` à jour → Pull Request avec `Closes #N` → relecture par un autre membre → merge. Aucun commit direct sur `main`.

## Résultats

Échantillon hors ligne (`sample`, du 01/12/2025 au 30/11/2026, 255 jours de cotation, clôture non ajustée) :

| Actif | Performance | Écart vs CAC 40 | Volatilité |
|---|---:|---:|---:|
| CAC 40 (`^FCHI`) | +0,66 % | — | 14,23 % |
| TotalEnergies (`TTE.PA`) | +39,55 % | +38,90 pts | 23,80 % |
| LVMH (`MC.PA`) | -38,42 % | -39,08 pts | 27,44 % |

## Qui a fait quoi

| Issue | PR | Développeur | Relecteur |
|---|---|---|---|
| #1 Cahier des charges | #7 | `bapppptist` | *(relecteur indiqué dans la review)* |
| #2 Squelette & CI | #8 | `bapppptist` | *(relecteur indiqué dans la review)* |
| #3 Données Yahoo / sample | #9 | `bapppptist` | *(relecteur indiqué dans la review)* |
| #4 Analytics | #10 | `theoblaisot27` | *(relecteur indiqué dans la review)* |
| #5 Dashboard Dash | #11 | `LOLO-dot-tech` | `maxime123456789517` |
| #6 Intégration finale & v1.0.0 | #12 | `maxime123456789517` | `bapppptist` |

## Source des données et limites connues

- Source : Yahoo Finance via `yfinance` (l'échantillon `data/sample/` est figé, pas LIVE).
- Le cours du jour récupéré via Yahoo Finance est provisoire tant que la séance n'est pas clôturée.
- Dividendes non comptés (prix de clôture non ajustés).
- Dépendance à Yahoo Finance (API susceptible d'évoluer ou de limiter les requêtes).
- Pas d'interpolation des dates manquantes.
- Outil pédagogique uniquement : aucun conseil en investissement.
