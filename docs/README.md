# Todoo - Odoo Test Runner

> Documentation complète du projet Todoo, un outil de test pour modules Odoo.

## Navigation

### Premiers pas
- [[01-Getting-Started/Installation|Installation]]
- [[01-Getting-Started/Quick-Start|Démarrage rapide]]
- [[01-Getting-Started/Configuration|Configuration]]

### Architecture
- [[02-Architecture/Overview|Vue d'ensemble]]
- [[02-Architecture/Backend-Structure|Structure Backend]]
- [[02-Architecture/Frontend-Structure|Structure Frontend]]
- [[02-Architecture/API-Reference|Référence API]]
- [[02-Architecture/Data-Flow|Flux de données]]

### Fonctionnalités
- [[03-Features/Container-Selection|Sélection de conteneur]]
- [[03-Features/Test-Execution|Exécution des tests]]
- [[03-Features/Coverage-Reports|Rapports de couverture]]
- [[03-Features/Export-Formats|Formats d'export]]
- [[03-Features/CLI-Usage|Utilisation CLI]]

### Développement
- [[04-Development/Setup-Dev-Environment|Environnement de dev]]
- [[04-Development/Project-Structure|Structure du projet]]
- [[04-Development/Contributing|Contribuer]]
- [[04-Development/Testing-Strategy|Stratégie de tests]]
- [[04-Development/Build-Deploy|Build et déploiement]]

### Diagrammes
- [[05-Diagrams/architecture-overview|Architecture globale]]
- [[05-Diagrams/sequence-test-run|Séquence: Exécution de test]]
- [[05-Diagrams/sequence-websocket|Séquence: WebSocket]]
- [[05-Diagrams/class-diagram-models|Diagramme de classes]]
- [[05-Diagrams/flowchart-log-parser|Flowchart: Log Parser]]

### Changelog
- [[06-Changelog/v2.0.0|Version 2.0.0]]

---

## Qu'est-ce que Todoo?

Todoo est un outil permettant d'exécuter des tests Odoo dans des conteneurs Docker avec:
- Interface web temps réel via WebSocket
- Interface CLI complète
- Support de la couverture de code
- Export des résultats (JSON, CSV, HTML, PDF)
- Parsing intelligent des logs Odoo

## Stack technique

| Composant | Technologie |
|-----------|-------------|
| Backend | Python 3.11+, FastAPI |
| Frontend v1 | HTML/CSS/JS vanilla |
| Frontend v2 | Next.js, TypeScript, Tailwind |
| Communication | REST API + WebSocket |
| Conteneurisation | Docker |
| Tests | pytest |

## Liens rapides

- [GitHub Repository](https://github.com/your-repo/todoo)
- [[01-Getting-Started/Quick-Start|Démarrer en 5 minutes]]
- [[02-Architecture/API-Reference|Documentation API]]
