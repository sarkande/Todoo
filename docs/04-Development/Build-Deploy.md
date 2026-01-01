# Build et déploiement

## Modes de déploiement

| Mode | Frontend | Backend | Usage |
|------|----------|---------|-------|
| Dev | Next.js dev server | uvicorn | Développement |
| v1 Prod | Static (index.html) | uvicorn | Production simple |
| v2 Prod | Next.js static export | uvicorn | Production moderne |

---

## Build Backend

### Package Python

```bash
# Build wheel et sdist
python -m build

# Résultat dans dist/
# - odoo_test_runner-1.0.0-py3-none-any.whl
# - odoo_test_runner-1.0.0.tar.gz
```

### Publication PyPI

```bash
# Test sur TestPyPI
twine upload --repository testpypi dist/*

# Production
twine upload dist/*
```

---

## Build Frontend v2

### Développement

```bash
cd frontend
npm run dev
# http://localhost:3000
```

### Production (Static Export)

```bash
cd frontend

# Build
npm run build

# Export statique
npm run export
# Génère out/

# Copier vers backend
cp -r out/* ../odoo_test_runner/static-v2/
```

### Configuration Next.js pour export

```javascript
// frontend/next.config.js
module.exports = {
  output: 'export',
  images: {
    unoptimized: true
  },
  basePath: '/static-v2',
  trailingSlash: true,
}
```

---

## Intégration Backend

### Servir le frontend v2

```python
# odoo_test_runner/app.py
from fastapi.staticfiles import StaticFiles

# Frontend v1 (existant)
app.mount("/static", StaticFiles(directory=static_path), name="static")

# Frontend v2 (nouveau)
static_v2_path = Path(__file__).parent / "static-v2"
if static_v2_path.exists():
    app.mount("/static-v2", StaticFiles(directory=static_v2_path, html=True), name="static-v2")

@app.get("/v2")
async def index_v2():
    return FileResponse(static_v2_path / "index.html")
```

### Entry points

```toml
# pyproject.toml
[project.scripts]
todoo = "odoo_test_runner.run:app"          # v1
todoo-beta = "odoo_test_runner.run:app_beta" # v2
```

---

## Docker

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir .

# Application
COPY odoo_test_runner/ odoo_test_runner/

# Port
EXPOSE 8000

# Run
CMD ["uvicorn", "odoo_test_runner.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build et run

```bash
# Build
docker build -t todoo:latest .

# Run
docker run -p 8000:8000 -v /var/run/docker.sock:/var/run/docker.sock todoo:latest
```

> Note: Le montage du socket Docker est nécessaire pour accéder aux conteneurs.

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  todoo:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    environment:
      - TODOO_LOG_LEVEL=info
```

---

## CI/CD

### GitHub Actions

```yaml
# .github/workflows/release.yml
name: Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - uses: actions/setup-node@v4
        with:
          node-version: "18"

      # Build frontend
      - name: Build frontend
        run: |
          cd frontend
          npm ci
          npm run build
          npm run export
          cp -r out ../odoo_test_runner/static-v2

      # Build Python package
      - name: Build package
        run: |
          pip install build
          python -m build

      # Publish to PyPI
      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          password: ${{ secrets.PYPI_API_TOKEN }}

      # Build Docker
      - name: Build Docker
        run: |
          docker build -t todoo:${{ github.ref_name }} .
          docker tag todoo:${{ github.ref_name }} todoo:latest

      # Push Docker
      - name: Push Docker
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker push todoo:${{ github.ref_name }}
          docker push todoo:latest
```

---

## Versioning

### Semantic Versioning

- **MAJOR**: Changements incompatibles
- **MINOR**: Nouvelles fonctionnalités compatibles
- **PATCH**: Corrections de bugs

### Release process

1. Mettre à jour la version dans `pyproject.toml`
2. Mettre à jour le changelog
3. Commiter: `git commit -m "chore: bump version to X.Y.Z"`
4. Taguer: `git tag vX.Y.Z`
5. Pousser: `git push origin main --tags`
6. CI publie automatiquement

---

## Rollback

### PyPI

PyPI ne permet pas de supprimer/remplacer une version. En cas de problème:
1. Publier une version patch avec le fix
2. Yanker la version problématique (la masque mais ne la supprime pas)

### Docker

```bash
# Revenir à une version précédente
docker pull todoo:v1.2.3
docker tag todoo:v1.2.3 todoo:latest
docker push todoo:latest
```

## Voir aussi

- [[Setup-Dev-Environment|Environnement de dev]]
- [[Project-Structure|Structure du projet]]
- [[../06-Changelog/v2.0.0|Changelog v2.0.0]]
