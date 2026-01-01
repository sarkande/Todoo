# Diagramme de classes: Modèles

## Vue d'ensemble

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
        +str? created
    }

    class TestParams {
        +str test_tags
        +str db_name = "odoo"
        +str db_host = "db"
        +str db_password = "odoo"
        +int http_port = 8070
        +bool with_coverage = false
    }

    class TestResult {
        +str module
        +str test_class
        +str test_method
        +TestStatus status
        +str? timestamp
        +float? duration_ms
        +int? queries
        +str? error_message
        +list~str~ log_lines
    }

    class TestRun {
        +str id
        +str container
        +str test_tags
        +datetime started_at
        +datetime? finished_at
        +TestStatus status
        +list~TestResult~ results
        +list~str~ raw_logs
        +passed_count() int
        +failed_count() int
        +error_count() int
        +total_count() int
    }

    class SelectContainerRequest {
        +str container_id
    }

    class CoverageResult {
        +int total_statements
        +int total_missing
        +float total_coverage
        +list~dict~ files
    }

    TestResult --> TestStatus
    TestRun --> TestStatus
    TestRun *-- TestResult : contains
```

---

## Détail: TestResult

```mermaid
classDiagram
    class TestResult {
        <<Pydantic BaseModel>>
        +str module
        +str test_class
        +str test_method
        +TestStatus status
        +str? timestamp
        +float? duration_ms
        +int? queries
        +str? error_message
        +list~str~ log_lines
    }

    class TestStatus {
        <<str, Enum>>
        PASSED = "passed"
        FAILED = "failed"
        ERROR = "error"
        RUNNING = "running"
    }

    TestResult --> TestStatus

    note for TestResult "Représente le résultat\nd'un test unitaire Odoo"
    note for TestStatus "Hérite de str pour\nsérialisation JSON facile"
```

---

## Détail: TestRun

```mermaid
classDiagram
    class TestRun {
        <<Pydantic BaseModel>>
        +str id
        +str container
        +str test_tags
        +datetime started_at
        +datetime? finished_at
        +TestStatus status
        +list~TestResult~ results
        +list~str~ raw_logs
    }

    class TestRun {
        <<properties>>
        +passed_count() int
        +failed_count() int
        +error_count() int
        +total_count() int
    }

    note for TestRun "Session complète d'exécution\nde tests"
```

---

## Log Parser Classes

```mermaid
classDiagram
    class LogParser {
        +list~TestResult~ results
        +TestInfo? current_test
        +str current_module
        +str current_timestamp
        +dict~str,TestInfo~ pending_tests
        +dict summary
        +dict PATTERNS
        +parse_line(str) TestResult?
        +finalize() list~TestResult~
        +get_summary() dict
    }

    class TestInfo {
        <<dataclass>>
        +str module
        +str test_class
        +str test_method
        +str timestamp
        +TestStatus status
        +str error_message
        +list~str~ log_lines
        +bool in_traceback
    }

    LogParser o-- TestInfo : manages
    LogParser --> TestResult : produces

    note for TestInfo "État interne pendant\nle parsing"
    note for LogParser "Machine à états pour\nparser les logs Odoo"
```

---

## Coverage Classes

```mermaid
classDiagram
    class CoverageResult {
        <<dataclass>>
        +int total_statements = 0
        +int total_missing = 0
        +float total_coverage = 0.0
        +list~dict~ files
    }

    class FileStats {
        <<dict structure>>
        +str name
        +str path
        +int statements
        +int missing
        +int coverage
        +str missing_lines
    }

    CoverageResult *-- FileStats : contains

    note for CoverageResult "Résultat de l'analyse\nde couverture"
    note for FileStats "Stats pour un fichier\nsource individuel"
```

---

## Relations avec FastAPI

```mermaid
classDiagram
    class AppState {
        +Container? current_container
        +TestRun? current_run
        +list~TestRun~ runs_history
        +CoverageResult? last_coverage
    }

    class FastAPIApp {
        +get_containers()
        +select_container()
        +get_modules()
        +get_results()
        +export_results()
        +websocket_run_tests()
    }

    AppState --> Container
    AppState --> TestRun
    AppState --> CoverageResult

    FastAPIApp --> AppState : uses
    FastAPIApp --> TestParams : receives
    FastAPIApp --> TestResult : returns
```

## Voir aussi

- [[../02-Architecture/Backend-Structure|Structure Backend]]
- [[../02-Architecture/API-Reference|Référence API]]
- [[flowchart-log-parser|Flowchart Log Parser]]
