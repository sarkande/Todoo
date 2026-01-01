# Environnement de développement

## Prérequis

- **Python** 3.11+
- **Node.js** 18+ (pour le frontend v2)
- **Docker** installé et en cours d'exécution
- **Git**

## Installation

### 1. Cloner le repository

```bash
git clone https://github.com/your-repo/todoo.git
cd todoo
```

### 2. Environnement Python

```bash
# Créer un environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# ou
.venv\Scripts\activate     # Windows

# Installer en mode développement
pip install -e ".[dev]"
```

### 3. Frontend (v2)

```bash
cd frontend
npm install
```

## Lancer en développement

### Backend seul (v1)

```bash
todoo web --port 8000
```

### Backend + Frontend v2

```bash
# Terminal 1 - Backend
todoo web --port 8000

# Terminal 2 - Frontend
cd frontend
npm run dev
# Frontend sur http://localhost:3000
# Proxy API vers http://localhost:8000
```

## Structure des dépendances

### Production

```toml
# pyproject.toml
dependencies = [
    "fastapi>=0.100.0",
    "uvicorn>=0.23.0",
    "pydantic>=2.0.0",
    "typer>=0.9.0",
    "rich>=13.0.0",
]
```

### Développement

```toml
[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
    "pytest-cov>=4.0.0",
    "httpx>=0.24.0",
    "ruff>=0.1.0",
    "mypy>=1.0.0",
]
```

## Tests

### Lancer tous les tests

```bash
pytest
```

### Avec couverture

```bash
pytest --cov=odoo_test_runner --cov-report=html
open htmlcov/index.html
```

### Tests spécifiques

```bash
# Un fichier
pytest tests/unit/test_log_parser.py

# Une fonction
pytest tests/unit/test_log_parser.py::test_parse_test_start

# Par marqueur
pytest -m "not integration"
```

## Linting et formatage

### Ruff (lint + format)

```bash
# Vérifier
ruff check .

# Corriger automatiquement
ruff check --fix .

# Formater
ruff format .
```

### Type checking

```bash
mypy odoo_test_runner
```

## Variables d'environnement dev

```bash
# .env (non versionné)
TODOO_DEBUG=true
TODOO_LOG_LEVEL=debug
```

## Docker pour les tests

Pour tester l'outil, vous avez besoin d'un conteneur Odoo:

```bash
# Lancer Odoo + PostgreSQL
docker-compose up -d

# docker-compose.yml exemple
version: '3'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_USER: odoo
      POSTGRES_PASSWORD: odoo
      POSTGRES_DB: postgres
    volumes:
      - db_data:/var/lib/postgresql/data

  odoo:
    image: odoo:16.0
    depends_on:
      - db
    ports:
      - "8069:8069"
    volumes:
      - ./addons:/mnt/extra-addons
    environment:
      - HOST=db
      - USER=odoo
      - PASSWORD=odoo

volumes:
  db_data:
```

## IDE recommandé

### VS Code

Extensions recommandées:
- Python
- Pylance
- Ruff
- Docker
- Prettier (pour le frontend)
- Tailwind CSS IntelliSense

### Settings

```json
// .vscode/settings.json
{
  "python.defaultInterpreterPath": ".venv/bin/python",
  "python.analysis.typeCheckingMode": "basic",
  "[python]": {
    "editor.formatOnSave": true,
    "editor.defaultFormatter": "charliermarsh.ruff"
  }
}
```

## Voir aussi

- [[Project-Structure|Structure du projet]]
- [[Testing-Strategy|Stratégie de tests]]
- [[Contributing|Contribuer]]
