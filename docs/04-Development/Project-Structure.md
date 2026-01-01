# Structure du projet

## Vue d'ensemble

```
todoo/
├── odoo_test_runner/          # Package Python principal
│   ├── __init__.py
│   ├── __main__.py            # python -m odoo_test_runner
│   ├── run.py                 # CLI (Typer)
│   ├── app.py                 # FastAPI application
│   ├── models.py              # Modèles Pydantic
│   ├── docker_service.py      # Service Docker
│   ├── log_parser.py          # Parser de logs Odoo
│   ├── exporters.py           # Export JSON/CSV/HTML/PDF
│   └── static/                # Frontend v1
│       └── index.html
│
├── frontend/                  # Frontend v2 (Next.js)
│   ├── app/                   # Pages Next.js
│   ├── components/            # Composants React
│   ├── hooks/                 # Custom hooks
│   ├── lib/                   # Utilitaires
│   └── styles/                # CSS
│
├── tests/                     # Tests pytest
│   ├── conftest.py            # Fixtures partagées
│   ├── unit/                  # Tests unitaires
│   ├── integration/           # Tests d'intégration
│   └── fixtures/              # Données de test
│
├── docs/                      # Documentation (Obsidian)
│   ├── 01-Getting-Started/
│   ├── 02-Architecture/
│   ├── 03-Features/
│   ├── 04-Development/
│   ├── 05-Diagrams/
│   └── 06-Changelog/
│
├── pyproject.toml             # Configuration projet Python
├── package.json               # (racine) Scripts globaux
├── README.md                  # Documentation principale
└── LICENSE                    # Licence
```

---

## Backend (`odoo_test_runner/`)

### `__init__.py`
Version du package et exports publics.

```python
__version__ = "1.0.0"
```

### `__main__.py`
Point d'entrée pour `python -m odoo_test_runner`.

```python
from .run import app
app()
```

### `run.py`
Interface CLI avec Typer.

```python
import typer
app = typer.Typer()

@app.command()
def run(...): ...

@app.command()
def list(...): ...

@app.command()
def web(...): ...
```

### `app.py`
Application FastAPI avec routes et WebSocket.

```python
from fastapi import FastAPI
app = FastAPI(title="Odoo Test Runner")

@app.get("/api/containers")
async def get_containers(): ...

@app.websocket("/ws/run-tests")
async def websocket_run_tests(websocket): ...
```

### `models.py`
Modèles de données avec Pydantic.

- `Container` - Conteneur Docker
- `TestParams` - Paramètres d'exécution
- `TestResult` - Résultat d'un test
- `TestRun` - Session de test complète
- `TestStatus` - Enum (passed/failed/error)

### `docker_service.py`
Interactions avec Docker.

- `list_containers()` - Liste conteneurs
- `run_tests_stream()` - Exécution avec streaming
- `get_coverage_report()` - Rapport coverage

### `log_parser.py`
Parsing des logs Odoo.

- `LogParser` - Classe principale
- `parse_line()` - Parse une ligne
- `finalize()` - Retourne les résultats

### `exporters.py`
Export des résultats.

- `export_json()` - Format JSON
- `export_csv()` - Format CSV
- `export_html()` - Rapport HTML
- `export_pdf()` - Rapport PDF

---

## Frontend v2 (`frontend/`)

### Structure Next.js

```
frontend/
├── app/
│   ├── layout.tsx           # Layout racine
│   ├── page.tsx             # Page d'accueil (sélection)
│   ├── globals.css          # Styles globaux
│   └── dashboard/
│       ├── layout.tsx       # Layout dashboard
│       └── page.tsx         # Dashboard principal
│
├── components/
│   ├── ui/                  # Composants génériques
│   │   ├── Button.tsx
│   │   ├── Card.tsx
│   │   ├── Input.tsx
│   │   └── Badge.tsx
│   ├── containers/          # Sélection conteneur
│   ├── tests/               # Affichage tests
│   ├── coverage/            # Panneau coverage
│   └── logs/                # Console logs
│
├── hooks/
│   ├── useWebSocket.ts      # Connexion WS
│   ├── useContainers.ts     # API conteneurs
│   └── useTestRun.ts        # Gestion tests
│
├── lib/
│   ├── api.ts               # Client API
│   ├── types.ts             # Types TS
│   └── utils.ts             # Helpers
│
├── tailwind.config.js       # Config Tailwind
├── next.config.js           # Config Next.js
└── package.json
```

---

## Tests (`tests/`)

```
tests/
├── conftest.py              # Fixtures partagées
│
├── unit/                    # Tests unitaires
│   ├── test_log_parser.py   # Tests parser
│   ├── test_models.py       # Tests modèles
│   └── test_exporters.py    # Tests export
│
├── integration/             # Tests d'intégration
│   ├── test_api.py          # Tests endpoints
│   └── test_websocket.py    # Tests WebSocket
│
└── fixtures/                # Données de test
    ├── sample_logs.txt      # Logs Odoo exemple
    └── expected_results.json
```

---

## Documentation (`docs/`)

Vault Obsidian avec structure thématique.

```
docs/
├── README.md                # Index
├── 01-Getting-Started/      # Installation, config
├── 02-Architecture/         # Structure technique
├── 03-Features/             # Fonctionnalités
├── 04-Development/          # Guide développeur
├── 05-Diagrams/             # Diagrammes Mermaid
└── 06-Changelog/            # Historique versions
```

---

## Fichiers de configuration

### `pyproject.toml`

```toml
[project]
name = "odoo-test-runner"
version = "1.0.0"
dependencies = [...]

[project.scripts]
todoo = "odoo_test_runner.run:app"
todoo-beta = "odoo_test_runner.run:app_beta"

[project.optional-dependencies]
dev = [...]

[tool.ruff]
line-length = 100

[tool.pytest.ini_options]
testpaths = ["tests"]
```

### `frontend/package.json`

```json
{
  "name": "todoo-frontend",
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "export": "next export"
  }
}
```

## Voir aussi

- [[Setup-Dev-Environment|Environnement de dev]]
- [[../02-Architecture/Backend-Structure|Structure Backend]]
- [[../02-Architecture/Frontend-Structure|Structure Frontend]]
