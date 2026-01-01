# Vue d'ensemble de l'architecture

## Architecture globale

Todoo suit une architecture modulaire avec séparation claire entre:
- **CLI** - Interface ligne de commande
- **API** - Serveur FastAPI avec REST + WebSocket
- **Services** - Logique métier (Docker, parsing, couverture)
- **Frontend** - Interface web (v1: vanilla, v2: Next.js)

```mermaid
graph TB
    subgraph "Interfaces"
        CLI[CLI<br/>typer]
        WEB[Frontend<br/>Next.js]
    end

    subgraph "API Layer"
        API[FastAPI Server]
        REST[REST Endpoints]
        WS[WebSocket Handler]
    end

    subgraph "Services"
        DS[Docker Service]
        LP[Log Parser]
        CS[Coverage Service]
        EX[Exporters]
    end

    subgraph "External"
        DOCKER[Docker Daemon]
        ODOO[Odoo Container]
        DB[(PostgreSQL)]
    end

    CLI --> DS
    CLI --> LP
    CLI --> EX

    WEB --> REST
    WEB --> WS

    API --> REST
    API --> WS
    REST --> DS
    REST --> EX
    WS --> DS
    WS --> LP

    DS --> DOCKER
    DOCKER --> ODOO
    ODOO --> DB
    DS --> CS
```

## Flux de données principal

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend/CLI
    participant A as FastAPI
    participant D as Docker Service
    participant O as Odoo Container
    participant P as Log Parser

    U->>F: Lance tests
    F->>A: WebSocket connect
    A->>D: run_tests_stream()
    D->>O: docker exec odoo --test-tags

    loop Streaming logs
        O-->>D: Log line
        D-->>P: parse_line()
        P-->>A: TestResult?
        A-->>F: JSON message
        F-->>U: Update UI
    end

    O-->>D: Exit
    D-->>A: Stream terminé
    A-->>F: Complete
    F-->>U: Résultats finaux
```

## Composants principaux

### 1. Docker Service (`docker_service.py`)
- Gestion des conteneurs Docker
- Construction des commandes Odoo
- Streaming des logs en temps réel
- Support couverture de code

### 2. Log Parser (`log_parser.py`)
- Parsing des logs Odoo avec regex
- Détection des tests (start, fail, error)
- Capture des tracebacks et erreurs
- Extraction des statistiques

### 3. API FastAPI (`app.py`)
- Endpoints REST pour configuration
- WebSocket pour streaming temps réel
- Gestion de l'état applicatif
- Export des résultats

### 4. Exporters (`exporters/`)
- JSON: Format structuré
- CSV: Compatible tableurs
- HTML: Rapport visuel
- PDF: Rapport imprimable

## Technologies

| Couche | Technologie | Rôle |
|--------|-------------|------|
| CLI | Typer | Interface ligne de commande |
| API | FastAPI | Serveur HTTP + WebSocket |
| Models | Pydantic | Validation et sérialisation |
| Frontend v1 | HTML/CSS/JS | Interface simple |
| Frontend v2 | Next.js + Tailwind | Interface moderne |
| Container | Docker SDK | Interaction Docker |
| Tests | pytest | Tests unitaires et intégration |

## Voir aussi

- [[Backend-Structure|Structure du Backend]]
- [[Frontend-Structure|Structure du Frontend]]
- [[API-Reference|Référence API]]
- [[Data-Flow|Flux de données détaillé]]
