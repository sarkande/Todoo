# Structure du Backend

## Organisation des fichiers

```
odoo_test_runner/
├── __init__.py           # Package init + version
├── __main__.py           # Entry point: python -m odoo_test_runner
├── run.py                # CLI avec Typer
├── app.py                # FastAPI application
├── models.py             # Modèles Pydantic
├── docker_service.py     # Service Docker
├── log_parser.py         # Parser de logs Odoo
├── exporters.py          # Exportation résultats
└── static/
    └── index.html        # Frontend v1
```

## Modèles de données (`models.py`)

```mermaid
classDiagram
    class TestStatus {
        <<enumeration>>
        PASSED
        FAILED
        ERROR
        RUNNING
    }

    class Container {
        +str id
        +str name
        +str image
        +str status
        +str created
    }

    class TestParams {
        +str test_tags
        +str db_name
        +str db_host
        +str db_password
        +int http_port
        +bool with_coverage
    }

    class TestResult {
        +str module
        +str test_class
        +str test_method
        +TestStatus status
        +str timestamp
        +float duration_ms
        +int queries
        +str error_message
        +list~str~ log_lines
    }

    class TestRun {
        +str id
        +str container
        +str test_tags
        +datetime started_at
        +datetime finished_at
        +TestStatus status
        +list~TestResult~ results
        +list~str~ raw_logs
        +passed_count() int
        +failed_count() int
        +error_count() int
    }

    TestRun --> TestStatus
    TestRun --> TestResult
    TestResult --> TestStatus
```

## Docker Service (`docker_service.py`)

### Fonctions principales

| Fonction | Description |
|----------|-------------|
| `list_containers()` | Liste les conteneurs Docker |
| `get_container_by_id()` | Récupère un conteneur par ID/nom |
| `build_test_command()` | Construit la commande Odoo |
| `build_coverage_command()` | Construit la commande coverage |
| `run_tests_stream()` | Exécute et stream les logs |
| `ensure_coverage_installed()` | Vérifie/installe coverage |
| `get_coverage_report()` | Récupère le rapport coverage |
| `list_modules_with_tests()` | Liste les modules testables |

### Construction des commandes

```python
# Commande test standard
["odoo", "-d", db_name, "--db_host", host,
 "--db_password", pwd, "--test-tags", tags,
 "--stop-after-init", f"--http-port={port}"]

# Commande avec coverage
["python3-coverage", "run", "--data-file=/tmp/.coverage",
 f"--source={module_path}", "--omit=*/tests/*,*/static/*",
 "/usr/bin/odoo", "-d", db_name, ...]
```

## Log Parser (`log_parser.py`)

### Patterns regex

```python
PATTERNS = {
    "timestamp": r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})",
    "test_start": r"Starting\s+(\w+)\.(\w+)\s+\.\.\.",
    "module_extract": r"odoo\.addons\.([^.]+)\.tests\.([^:]+):",
    "fail": r"FAIL:\s+(\w+)\.(\w+)",
    "error": r"ERROR:\s+(\w+)\.(\w+)",
    "traceback_start": r"Traceback \(most recent call last\):",
    "assertion_error": r"AssertionError:\s*(.+)",
    "psycopg2_error": r"psycopg2\.errors\.(\w+):\s*(.+)",
    "other_error": r"(?:[\w.]+\.)?(\w+Error):\s*(.+)",
    "summary": r"(\d+)\s+failed,\s+(\d+)\s+error\(s?\)\s+of\s+(\d+)\s+tests"
}
```

### Machine d'état du parser

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> TestRunning: test_start match
    TestRunning --> TestRunning: log line
    TestRunning --> InTraceback: traceback_start
    InTraceback --> TestFailed: error pattern
    InTraceback --> InTraceback: traceback line
    TestRunning --> TestFailed: FAIL/ERROR match
    TestFailed --> TestRunning: next test_start
    TestRunning --> [*]: summary match
    TestFailed --> [*]: summary match
```

## FastAPI App (`app.py`)

### Endpoints REST

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | Page d'accueil |
| GET | `/api/containers` | Liste conteneurs |
| POST | `/api/select-container` | Sélectionne conteneur |
| GET | `/api/current-container` | Conteneur actuel |
| DELETE | `/api/current-container` | Désélectionne |
| GET | `/api/modules` | Liste modules testables |
| GET | `/api/results` | Résultats derniers tests |
| GET | `/api/results/summary` | Résumé des résultats |
| GET | `/api/coverage` | Rapport coverage |
| GET | `/api/coverage/html` | Download HTML coverage |
| GET | `/api/export/{format}` | Export résultats |

### WebSocket

```
WS /ws/run-tests
```

Messages entrants:
```json
{
  "test_tags": "/Module",
  "db_name": "odoo",
  "with_coverage": true
}
```

Messages sortants:
```json
// Démarrage
{"type": "start", "run_id": "abc123", "container": "...", "test_tags": "..."}

// Log
{"type": "log", "line": "2024-01-15 10:00:00 INFO ..."}

// Résultat test
{"type": "test_result", "result": {...}}

// Fin
{"type": "complete", "status": "passed", "summary": {...}}

// Erreur
{"type": "error", "message": "..."}
```

## Voir aussi

- [[API-Reference|Référence API complète]]
- [[../05-Diagrams/class-diagram-models|Diagramme de classes]]
- [[../05-Diagrams/flowchart-log-parser|Flowchart Log Parser]]
