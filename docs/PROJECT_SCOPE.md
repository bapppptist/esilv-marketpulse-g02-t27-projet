# MarketPulse — Cahier des charges initial (PROJECT_SCOPE)

| Élément | Valeur |
|---|---|
| Projet | MarketPulse — projet final Python / Git / Linux (ESILV A4) |
| Équipe | Groupe g02 — équipe t27 |
| Dépôt | https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet |
| Référent | Baptiste (`bapppptist`) |
| Version du document | 1.0 — 20/12/2026 |
| Statut | **Validé par l'instructeur** (indice et instruments) |

## 1. Équipe et rôles

| Membre | GitHub | Développe | Relit |
|---|---|---|---|
| Baptiste | `bapppptist` | #1 cahier des charges, #2 squelette + CI, #3 couche de données | #4 analytics, #6 intégration (vérification finale) |
| Théo | `theoblaisot27` | #4 analytics | #1 cahier des charges |
| Loïc | `LOLO-dot-tech` | #5 dashboard Dash | #2 squelette + CI, #3 couche de données |
| Maxime | `maxime123456789517` | #6 intégration, README final, version `v1.0.0` | #5 dashboard |

Règle d'équipe : le développeur d'une Issue et le relecteur de sa Pull Request sont toujours deux personnes différentes. Rien n'est poussé directement sur `main`.

## 2. Question financière et public visé

**Question :** sur la dernière année, l'énergie (TotalEnergies) et le luxe (LVMH), deux poids lourds du CAC 40 aux cycles économiques très différents, ont-ils fait mieux ou moins bien que leur indice de référence ?

**Public visé :** un étudiant ou un investisseur particulier qui veut comparer rapidement deux grandes valeurs françaises au marché, sans outil professionnel.

## 3. Univers d'investissement

| Rôle | Nom | Ticker Yahoo Finance | Place de cotation | Devise | Lien avec l'indice |
|---|---|---|---|---|---|
| Indice de référence | CAC 40 | `^FCHI` | Euronext Paris | EUR (points) | — |
| Instrument A | TotalEnergies SE | `TTE.PA` | Euronext Paris | EUR | Membre du CAC 40 (secteur énergie) |
| Instrument B | LVMH Moët Hennessy Louis Vuitton | `MC.PA` | Euronext Paris | EUR | Membre du CAC 40 (secteur luxe / consommation) |

**Justification :** deux secteurs qui réagissent différemment à l'économie (prix du pétrole d'un côté, consommation de luxe et demande chinoise de l'autre). Les trois séries sont cotées sur la même place et dans la même devise, avec le même calendrier de jours ouvrés : pas de conversion de change à gérer.

AAPL (utilisé en TD) est exclu, conformément au cadrage.

**Source :** Yahoo Finance via la bibliothèque `yfinance` (accès libre). Bloomberg n'est pas utilisé.

## 4. Période, fréquence et données

- **Fréquence :** quotidienne (jours de bourse).
- **Période :**
  - mode `sample` (hors ligne, utilisé par les tests et la CI) : du 01/12/2025 au 30/11/2026, fichier `data/sample/prices_sample.csv`, **clairement étiqueté comme échantillon figé** et jamais présenté comme une donnée LIVE ;
  - mode `yahoo` (en ligne) : les 365 derniers jours au moment du lancement.
- **Champ de prix retenu :** `Close` **non ajusté** (`auto_adjust=False`) pour les trois séries.
  - Hypothèse : le CAC 40 (`^FCHI`) est un indice de **prix**, qui ne réinvestit pas les dividendes. Pour comparer à armes égales, on compare aussi les actions sur leur prix seul. Limite : le rendement total pour un actionnaire (dividendes compris) est sous-estimé, surtout pour TotalEnergies qui verse un dividende élevé.
- **Jours non cotés et valeurs manquantes :**
  - les week-ends et jours fériés d'Euronext ne sont pas des lignes du tableau ;
  - si une date existe pour une série mais pas pour une autre, elle est **retirée** : on ne garde que les dates communes aux trois séries ;
  - aucune valeur n'est inventée (pas d'interpolation) ; le nombre de dates retirées est affiché par le dashboard (`len(prices) - len(align_series(prices))`) ;
  - si une série est entièrement vide ou indisponible, l'application affiche un message d'erreur explicite au lieu de planter.

## 5. Format de données commun (contrat entre les modules)

C'est ce contrat qui permet de coder les trois modules en parallèle.

**Tableau de prix (`prices`)** : un `pandas.DataFrame`
- index : `DatetimeIndex` nommé `date`, trié par ordre croissant, sans doublon ;
- colonnes : exactement `["^FCHI", "TTE.PA", "MC.PA"]` (constante `ALL_TICKERS` de `src/config.py`) ;
- valeurs : `float` (prix de clôture), `NaN` autorisé avant l'alignement.

**`src/data` (Issue #3)**
- `load_prices(source="sample") -> DataFrame` : `source` vaut `"sample"` (lit le CSV) ou `"yahoo"` (télécharge) ;
- lève `DataUnavailableError` (définie dans `src/data`) si une série est vide ou indisponible.

**`src/analytics` (Issue #4)**
- `align_series(prices) -> DataFrame` : garde les dates communes aux trois séries ;
- `daily_returns(prices) -> DataFrame` : rendements simples quotidiens `P_t / P_{t-1} - 1` ;
- `base_100(prices) -> DataFrame` : chaque série vaut 100 à la première date ;
- `cumulative_performance(prices) -> Series` : performance totale en %, `100 * (P_fin / P_début - 1)`, une valeur par ticker ;
- `relative_performance(prices, benchmark="^FCHI") -> Series` : performance de chaque instrument moins celle de l'indice, en points de %, pour `TTE.PA` et `MC.PA` uniquement ;
- `annualized_volatility(prices) -> Series` : écart-type des rendements quotidiens × √252, en % ;
- `summary_table(prices) -> DataFrame` : une ligne par ticker (index = ticker), colonnes **exactement** `nom`, `performance_pct`, `ecart_vs_indice_pts` (NaN pour l'indice), `volatilite_pct`, `debut`, `fin`, `nb_jours` ;
- toutes ces fonctions alignent d'abord les séries (`align_series`) et lèvent une `ValueError` s'il reste moins de 2 dates communes.

Le nombre de dates retirées à l'alignement n'a pas de fonction dédiée : le dashboard le calcule avec `len(prices) - len(align_series(prices))`.

**`src/app` (Issue #5)**
- `create_app(prices) -> dash.Dash` et un point d'entrée `python -m src.app.dashboard --source sample|yahoo`.

## 6. KPI, graphiques et page Dash

**KPI (par série) :** performance cumulée sur la période (%), écart de performance face au CAC 40 (points de %), dates de début et de fin, nombre de jours de bourse. Facultatif : volatilité annualisée.

**Page Dash (croquis) :**

```
+--------------------------------------------------------------+
| MarketPulse — TotalEnergies & LVMH vs CAC 40                 |
| Source : Yahoo Finance / ÉCHANTILLON   Période : ... → ...   |
+--------------------------------------------------------------+
| Période : [1M] [3M] [6M] [1 an]      (contrôle interactif)   |
+--------------------------------------------------------------+
|  Graphique base 100 : 3 courbes (CAC 40, TTE, LVMH)          |
+--------------------------------------------------------------+
|  Tableau KPI : série | perf % | écart vs CAC 40 | ...        |
+--------------------------------------------------------------+
|  Zone de message : données incomplètes / indisponibles       |
+--------------------------------------------------------------+
```

**Interaction minimum :** choix de la période (1 mois, 3 mois, 6 mois, 1 an) qui recalcule la base 100 et les KPI sur la sous-période.

## 7. Backlog (GitHub Issues)

| Issue | Objet | Branche | Développeur | Relecteur | Jalon |
|---|---|---|---|---|---|
| #1 | Cahier des charges `docs/PROJECT_SCOPE.md` | `feature/issue-1-project-scope` | Baptiste | Théo | M0 |
| #2 | Squelette du dépôt, README, CI (ruff + pytest) | `feature/issue-2-skeleton-ci` | Baptiste | Loïc | M1 |
| #3 | Couche de données : Yahoo + échantillon hors ligne | `feature/issue-3-data-layer` | Baptiste | Loïc | M2 |
| #4 | Analytics : alignement, rendements, base 100, perf relative | `feature/issue-4-analytics` | Théo | Baptiste | M2 |
| #5 | Dashboard Dash : 3 courbes, KPI, période, erreurs | `feature/issue-5-dashboard` | Loïc | Maxime | M3 |
| #6 | Intégration, README final, clone propre, tag `v1.0.0` | `feature/issue-6-release` | Maxime | Baptiste | M4 |

Les critères d'acceptation détaillés sont dans chaque Issue : https://github.com/bapppptist/esilv-marketpulse-g02-t27-projet/issues

## 8. Lancement et tests

```bash
pip install -r requirements.txt
```

```bash
python -m src.app.dashboard --source sample
```

```bash
pytest -q
```

```bash
ruff check .
```

La CI GitHub Actions (`.github/workflows/ci.yml`) lance `ruff check .`, `ruff format --check .` et `pytest -q` sur Ubuntu, Python 3.12, à chaque Pull Request, **sans accès réseau à Yahoo Finance**.

## 9. Risques, dépendances et exclusions

- **Yahoo Finance indisponible ou modifié** (limite de requêtes, changement d'API de `yfinance`) : le mode `sample` permet de lancer l'application et les tests hors ligne.
- **Dividendes non pris en compte** (voir section 4).
- **Exclusions explicites :** pas de déploiement en ligne, pas de Docker, pas de base de données, pas de Bloomberg, pas de conseil en investissement.
