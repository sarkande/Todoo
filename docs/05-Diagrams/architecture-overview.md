# Architecture globale

## Diagramme de composants

```mermaid
graph TB
    subgraph "Client Layer"
        CLI[CLI<br/>Typer]
        WEB_V1[Frontend v1<br/>Vanilla HTML/JS]
        WEB_V2[Frontend v2<br/>Next.js + Tailwind]
    end

    subgraph "API Layer"
        FASTAPI[FastAPI Server]
        REST[REST Endpoints<br/>/api/*]
        WS[WebSocket<br/>/ws/run-tests]
    end

    subgraph "Service Layer"
        DS[Docker Service<br/>docker_service.py]
        LP[Log Parser<br/>log_parser.py]
        CS[Coverage Service<br/>coverage functions]
        EX[Exporters<br/>JSON, CSV, HTML, PDF]
    end

    subgraph "External Systems"
        DOCKER[Docker Daemon]
        ODOO[Odoo Container]
        DB[(PostgreSQL)]
    end

    CLI --> DS
    CLI --> LP
    CLI --> EX

    WEB_V1 --> REST
    WEB_V1 --> WS
    WEB_V2 --> REST
    WEB_V2 --> WS

    FASTAPI --> REST
    FASTAPI --> WS

    REST --> DS
    REST --> EX
    REST --> CS

    WS --> DS
    WS --> LP

    DS --> DOCKER
    DOCKER --> ODOO
    ODOO --> DB
    DS --> CS

    style CLI fill:#4a5568
    style WEB_V1 fill:#2d3748
    style WEB_V2 fill:#00f0ff,color:#000
    style FASTAPI fill:#009688
    style DS fill:#ff9800
    style LP fill:#ff9800
    style ODOO fill:#714B67
```

---

## Flux de communication

```mermaid
flowchart LR
    subgraph User
        U[User]
    end

    subgraph Interfaces
        C[CLI]
        W[Web UI]
    end

    subgraph Backend
        A[FastAPI]
        S[Services]
    end

    subgraph Docker
        D[Container Odoo]
    end

    U --> C
    U --> W
    C --> S
    W <-->|REST + WebSocket| A
    A --> S
    S <-->|docker exec| D

    style W fill:#00f0ff,color:#000
    style A fill:#009688
    style D fill:#714B67
```

---

## Stack technique

```mermaid
graph TB
    subgraph Frontend
        NEXT[Next.js 14]
        TS[TypeScript]
        TW[Tailwind CSS]
        REACT[React 18]
    end

    subgraph Backend
        PY[Python 3.11+]
        FAST[FastAPI]
        PYD[Pydantic]
        TYPER[Typer]
        UV[Uvicorn]
    end

    subgraph Tools
        DOCKER[Docker]
        COV[python3-coverage]
        GIT[Git]
    end

    NEXT --> TS
    NEXT --> TW
    NEXT --> REACT

    FAST --> PY
    PYD --> PY
    TYPER --> PY
    FAST --> UV

    style NEXT fill:#00f0ff,color:#000
    style FAST fill:#009688
    style DOCKER fill:#2496ED
```

---

## Déploiement

```mermaid
graph TB
    subgraph Development
        DEV_FE[Next.js Dev Server<br/>:3000]
        DEV_BE[Uvicorn<br/>:8000]
    end

    subgraph Production
        PROD[Uvicorn + Static<br/>:8000]
    end

    subgraph Docker
        CONT[Container Todoo]
    end

    DEV_FE -->|Proxy API| DEV_BE
    DEV_BE --> DOCKER_DEV[Docker Daemon]

    PROD --> DOCKER_PROD[Docker Daemon]

    CONT --> DOCKER_CONT[Docker Daemon]

    style DEV_FE fill:#00f0ff,color:#000
    style PROD fill:#00ff88,color:#000
    style CONT fill:#2496ED
```

## Voir aussi

- [[../02-Architecture/Overview|Vue d'ensemble]]
- [[sequence-test-run|Séquence: Exécution de test]]
- [[class-diagram-models|Diagramme de classes]]
