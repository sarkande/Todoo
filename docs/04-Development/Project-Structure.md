# Structure du projet

## Vue d'ensemble

```
todoo/
├── odoo_test_runner/          # Package Python principal
│   ├── __init__.py
│   ├── app.py                 # Entry point FastAPI (shim)
│   ├── run.py                 # Entry point CLI (shim)
│   ├── models.py              # Shim rétro-compatibilité
│   ├── docker_service.py      # Shim rétro-compatibilité
│   ├── log_parser.py          # Shim rétro-compatibilité
│   ├── exporters.py           # Shim rétro-compatibilité
│   │
│   ├── core/                  # Modèles et exceptions
│   │   ├── models.py
│   │   └── exceptions.py
│   │
│   ├── services/              # Logique métier
│   │   ├── docker.py
│   │   ├── coverage.py
│   │   └── log_parser.py
│   │
│   ├── api/                   # Application FastAPI
│   │   ├── app.py
│   │   ├── state.py
│   │   ├── websocket.py
│   │   └── routes/
│   │       ├── containers.py
│   │       ├── tests.py
│   │       ├── coverage.py
│   │       └── exports.py
│   │
│   ├── cli/                   # Interface CLI
│   │   ├── main.py
│   │   └── formatters.py
│   │
│   ├── exporters/             # Modules d'export
│   │   ├── json_export.py
│   │   ├── csv_export.py
│   │   ├── html_export.py
│   │   └── pdf_export.py
│   │
│   ├── static/                # Frontend v1 (legacy)
│   └── static-v2/             # Frontend v2 (Next.js build)
│
├── frontend/                  # Frontend v2 (Next.js source)
│   ├── app/                   # Pages Next.js
│   ├── components/            # Composants React
│   │   ├── containers/
│   │   ├── tests/
│   │   ├── coverage/
│   │   ├── logs/
│   │   └── stats/             # Panel statistiques
│   ├── hooks/                 # Custom hooks
│   └── lib/                   # Utilitaires
│
├── tests/                     # Tests pytest
│   ├── conftest.py
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── docs/                      # Documentation (Obsidian)
│   ├── 01-Getting-Started/
│   ├── 02-Architecture/
│   ├── 03-Features/
│   ├── 04-Development/
│   ├── 05-Diagrams/
│   └── 06-Changelog/
│
├── pyproject.toml
├── README.md
└── LICENSE
```

---

## Backend (`odoo_test_runner/`)

Architecture modulaire avec séparation des responsabilités :

### `core/` - Modèles et logique métier

- `models.py` - Modèles Pydantic (Container, TestResult, TestRun, TestStatus)
- `exceptions.py` - Exceptions personnalisées (TodooError, ContainerNotFoundError, etc.)

### `services/` - Services métier

- `docker.py` - Interactions Docker (list_containers, run_tests_stream, etc.)
- `coverage.py` - Gestion coverage (ensure_coverage_installed, get_coverage_report, etc.)
- `log_parser.py` - Parser de logs Odoo (LogParser class)

### `api/` - Application FastAPI

- `app.py` - Configuration FastAPI, montage des routes
- `state.py` - État global (conteneur sélectionné, résultats)
- `websocket.py` - Handler WebSocket pour streaming temps réel
- `routes/` - Routes organisées par domaine :
  - `containers.py` - /api/containers
  - `tests.py` - /api/tests, /api/modules
  - `coverage.py` - /api/coverage
  - `exports.py` - /api/export

### `cli/` - Interface ligne de commande

- `main.py` - Commandes Typer (run, list, web)
- `formatters.py` - Formatage output CLI

### `exporters/` - Modules d'export

- `json_export.py` - Export JSON
- `csv_export.py` - Export CSV
- `html_export.py` - Export HTML
- `pdf_export.py` - Export PDF

### Fichiers racine (rétro-compatibilité)

Les fichiers `app.py`, `models.py`, `docker_service.py`, `log_parser.py`, `exporters.py` à la racine sont des shims qui importent depuis les nouveaux modules pour maintenir la compatibilité.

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
