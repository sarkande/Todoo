# Flux de données

## Vue d'ensemble

Ce document décrit les principaux flux de données dans l'application Todoo.

---

## 1. Sélection de conteneur

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant API as FastAPI
    participant D as Docker

    U->>F: Ouvre l'application
    F->>API: GET /api/containers
    API->>D: docker ps --format
    D-->>API: Liste conteneurs
    API-->>F: JSON [containers]
    F-->>U: Affiche liste

    U->>F: Sélectionne conteneur
    F->>API: POST /api/select-container
    API-->>API: state.current_container = c
    API-->>F: Container selected
    F-->>U: Redirige vers dashboard
```

---

## 2. Listing des modules

```mermaid
sequenceDiagram
    participant F as Frontend
    participant API as FastAPI
    participant D as Docker
    participant C as Container

    F->>API: GET /api/modules
    API->>D: docker exec find tests/
    D->>C: find /mnt/extra-addons
    C-->>D: Paths
    D-->>API: Liste paths

    loop Pour chaque module
        API->>D: docker exec find test_*.py
        D->>C: find test files
        C-->>D: Files
        API->>D: docker exec grep "class Test"
        D->>C: grep classes
        C-->>D: Class names
    end

    API-->>F: JSON {modules: [...]}
```

---

## 3. Exécution des tests (WebSocket)

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant WS as WebSocket
    participant DS as DockerService
    participant C as Odoo Container
    participant LP as LogParser

    U->>F: Click "Run Tests"
    F->>WS: Connect ws://host/ws/run-tests

    F->>WS: JSON {test_tags, db_name, ...}
    WS->>WS: Crée TestRun

    alt with_coverage = true
        WS->>DS: ensure_coverage_installed()
        DS->>C: which python3-coverage
        C-->>DS: Path ou erreur
        opt Si pas installé
            DS->>C: apt install python3-coverage
        end
    end

    WS-->>F: {type: "start", run_id, ...}
    F-->>U: Affiche "Running..."

    WS->>DS: run_tests_stream(container, params)
    DS->>C: docker exec odoo --test-tags

    loop Streaming stdout
        C-->>DS: Log line
        DS-->>WS: yield line

        WS->>LP: parse_line(line)

        alt Nouveau test détecté (Starting...)
            Note over LP: Finalise le test précédent
            LP-->>WS: TestResult (test précédent)
            WS-->>F: {type: "test_result", result}
            F-->>U: Ajoute test dans liste (temps réel)
        end

        WS-->>F: {type: "log", line}
        F-->>U: Affiche dans console
    end

    C-->>DS: Process exit
    DS-->>WS: Stream terminé

    WS->>LP: finalize()
    LP-->>WS: [TestResult dernier test]
    Note over LP: Seul le dernier test en cours

    WS->>WS: Calcule summary
    WS-->>F: {type: "complete", status, summary}
    F-->>U: Affiche résultats finaux
```

---

## 4. Récupération de la couverture

```mermaid
sequenceDiagram
    participant F as Frontend
    participant API as FastAPI
    participant D as Docker
    participant C as Container

    F->>API: GET /api/coverage
    API->>D: docker exec python3-coverage report
    D->>C: coverage report --show-missing
    C-->>D: Coverage output

    API->>API: Parse output (regex)
    API-->>F: JSON {total_coverage, files: [...]}

    opt Download HTML
        F->>API: GET /api/coverage/html
        API->>D: docker exec coverage html
        D->>C: Generate /tmp/htmlcov
        C-->>D: Done

        API->>D: docker exec find htmlcov
        D-->>API: File list

        loop Pour chaque fichier
            API->>D: docker exec cat file
            D-->>API: Content
            API->>API: Add to ZIP
        end

        API-->>F: ZIP file (streaming)
    end
```

---

## 5. Export des résultats

```mermaid
sequenceDiagram
    participant F as Frontend
    participant API as FastAPI
    participant EX as Exporters

    F->>API: GET /api/export/json
    API->>EX: export_json(test_run)
    EX->>EX: Sérialise en JSON
    EX-->>API: JSON string
    API-->>F: Response (application/json)

    F->>API: GET /api/export/pdf
    API->>EX: export_pdf(test_run)
    EX->>EX: Génère HTML
    EX->>EX: Convertit en PDF
    EX-->>API: PDF bytes
    API-->>F: Response (application/pdf)
```

---

## 6. Machine d'état du Log Parser

```mermaid
stateDiagram-v2
    [*] --> Idle: init

    Idle --> TestStarted: "Starting TestClass.method ..."

    TestStarted --> TestStarted: Log lines
    TestStarted --> InTraceback: "Traceback (most recent..."

    InTraceback --> InTraceback: Traceback lines
    InTraceback --> TestFailed: Error pattern (psycopg2, Assertion...)

    TestStarted --> TestFailed: "FAIL: Class.method" ou "ERROR: Class.method"

    TestFailed --> TestStarted: "Starting ..." (next test)
    TestFailed --> Finalized: Summary line

    TestStarted --> Finalized: Summary line

    Finalized --> [*]: finalize() called

    note right of InTraceback
        Capture l'erreur:
        - psycopg2.errors.*
        - AssertionError
        - ValueError
        - etc.
    end note
```

---

## 7. Structure des données

### TestRun lifecycle

```mermaid
graph LR
    A[Created] --> B[Running]
    B --> C{Résultat}
    C -->|Tous passés| D[Passed]
    C -->|Au moins 1 fail/error| E[Failed]
    C -->|Exception| F[Error]

    style A fill:#666
    style B fill:#ff0
    style D fill:#0f0
    style E fill:#f00
    style F fill:#f60
```

### Agrégation des résultats

```mermaid
graph TB
    subgraph TestRun
        R1[TestResult 1]
        R2[TestResult 2]
        R3[TestResult 3]
    end

    subgraph Summary
        P[passed: 2]
        F[failed: 1]
        E[errors: 0]
        T[total: 3]
    end

    R1 -->|passed| P
    R2 -->|passed| P
    R3 -->|failed| F

    P --> T
    F --> T
    E --> T
```

## Voir aussi

- [[Overview|Vue d'ensemble]]
- [[API-Reference|Référence API]]
- [[../05-Diagrams/sequence-test-run|Séquence complète]]
