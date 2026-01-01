# Référence API

## Base URL

```
http://localhost:8000
```

---

## REST Endpoints

### Conteneurs

#### GET `/api/containers`

Liste tous les conteneurs Docker en cours d'exécution.

**Response** `200 OK`
```json
[
  {
    "id": "abc123def456",
    "name": "odoo_container",
    "image": "odoo:16.0",
    "status": "Up 2 hours",
    "created": "2024-01-15 08:00:00"
  }
]
```

#### POST `/api/select-container`

Sélectionne un conteneur pour les tests.

**Request Body**
```json
{
  "container_id": "odoo_container"
}
```

**Response** `200 OK`
```json
{
  "id": "abc123def456",
  "name": "odoo_container",
  "image": "odoo:16.0",
  "status": "Up 2 hours"
}
```

**Errors**
- `404 Not Found` - Conteneur non trouvé

#### GET `/api/current-container`

Retourne le conteneur actuellement sélectionné.

**Response** `200 OK`
```json
{
  "id": "abc123def456",
  "name": "odoo_container",
  "image": "odoo:16.0",
  "status": "Up 2 hours"
}
```
ou `null` si aucun conteneur sélectionné.

#### DELETE `/api/current-container`

Désélectionne le conteneur actuel.

**Response** `200 OK`
```json
{"status": "ok"}
```

---

### Modules

#### GET `/api/modules`

Liste les modules avec tests dans le conteneur sélectionné.

**Query Parameters**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `addons_path` | string | `/mnt/extra-addons` | Chemin des addons |

**Response** `200 OK`
```json
{
  "modules": [
    {
      "name": "my_module",
      "path": "/mnt/extra-addons/my_module",
      "test_files": [
        {
          "name": "test_main.py",
          "classes": ["TestMainFeature", "TestEdgeCases"]
        }
      ],
      "test_count": 2,
      "class_count": 5
    }
  ],
  "addons_path": "/mnt/extra-addons"
}
```

**Errors**
- `400 Bad Request` - Aucun conteneur sélectionné

---

### Résultats

#### GET `/api/results`

Retourne les résultats de la dernière exécution.

**Response** `200 OK`
```json
{
  "id": "abc12345",
  "container": "odoo_container",
  "test_tags": "/my_module",
  "started_at": "2024-01-15T10:00:00",
  "finished_at": "2024-01-15T10:05:30",
  "status": "failed",
  "results": [
    {
      "module": "my_module",
      "test_class": "TestFeature",
      "test_method": "test_create",
      "status": "passed",
      "timestamp": "2024-01-15 10:00:05",
      "error_message": null,
      "log_lines": ["..."]
    },
    {
      "module": "my_module",
      "test_class": "TestFeature",
      "test_method": "test_delete",
      "status": "failed",
      "timestamp": "2024-01-15 10:00:10",
      "error_message": "AssertionError: Expected True but got False",
      "log_lines": ["..."]
    }
  ],
  "raw_logs": ["..."]
}
```

#### GET `/api/results/summary`

Retourne un résumé des résultats.

**Response** `200 OK`
```json
{
  "total": 10,
  "passed": 8,
  "failed": 1,
  "errors": 1,
  "modules": {
    "my_module": {
      "passed": 8,
      "failed": 1,
      "error": 1,
      "tests": [
        {
          "name": "TestFeature.test_create",
          "status": "passed",
          "error": null
        }
      ]
    }
  }
}
```

---

### Coverage

#### GET `/api/coverage`

Récupère le rapport de couverture.

**Response** `200 OK`
```json
{
  "total_statements": 500,
  "total_missing": 100,
  "total_coverage": 80,
  "files": [
    {
      "name": "models.py",
      "path": "/mnt/extra-addons/my_module/models.py",
      "statements": 200,
      "missing": 40,
      "coverage": 80,
      "missing_lines": "45-50, 120, 135-140"
    }
  ]
}
```

**Errors**
- `400 Bad Request` - Aucun conteneur sélectionné
- `500 Internal Server Error` - Erreur de récupération

#### GET `/api/coverage/html`

Télécharge le rapport HTML en ZIP.

**Response** `200 OK`
- Content-Type: `application/zip`
- Content-Disposition: `attachment; filename=coverage_report.zip`

#### GET `/api/coverage/source`

Récupère le code source d'un fichier pour affichage avec highlighting des lignes manquantes.

**Query Parameters**
| Param | Type | Description |
|-------|------|-------------|
| `path` | string | Chemin complet du fichier dans le conteneur |

**Request**
```
GET /api/coverage/source?path=/mnt/extra-addons/MyModule/models.py
```

**Response** `200 OK`
```json
{
  "path": "/mnt/extra-addons/MyModule/models.py",
  "lines": [
    "from odoo import models, fields",
    "",
    "class MyModel(models.Model):",
    "    _name = 'my.model'",
    "    ..."
  ]
}
```

**Errors**
- `400 Bad Request` - Aucun conteneur sélectionné
- `404 Not Found` - Fichier non trouvé dans le conteneur

---

### Export

#### GET `/api/export/{format}`

Exporte les résultats dans le format demandé.

**Path Parameters**
| Param | Values |
|-------|--------|
| `format` | `json`, `csv`, `html`, `pdf` |

**Response** `200 OK`
- `json`: `application/json`
- `csv`: `text/csv`
- `html`: `text/html`
- `pdf`: `application/pdf`

**Errors**
- `400 Bad Request` - Format inconnu
- `404 Not Found` - Aucun résultat disponible

---

## WebSocket

### WS `/ws/run-tests`

Exécute des tests avec streaming temps réel des logs.

#### Connexion

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/run-tests');
```

#### Message client → serveur

Envoyé après connexion pour démarrer les tests:

```json
{
  "test_tags": "/my_module:TestClass",
  "db_name": "odoo",
  "db_host": "db",
  "db_password": "odoo",
  "http_port": 8070,
  "with_coverage": true
}
```

#### Messages serveur → client

**Start** - Tests démarrés
```json
{
  "type": "start",
  "run_id": "abc12345",
  "container": "odoo_container",
  "test_tags": "/my_module"
}
```

**Log** - Ligne de log
```json
{
  "type": "log",
  "line": "2024-01-15 10:00:05,123 INFO odoo.addons.my_module.tests..."
}
```

**Test Result** - Résultat d'un test
```json
{
  "type": "test_result",
  "result": {
    "module": "my_module",
    "test_class": "TestFeature",
    "test_method": "test_create",
    "status": "passed",
    "timestamp": "2024-01-15 10:00:05",
    "error_message": null,
    "log_lines": []
  }
}
```

**Complete** - Tests terminés
```json
{
  "type": "complete",
  "status": "passed",
  "summary": {
    "total": 5,
    "passed": 5,
    "failed": 0,
    "errors": 0
  }
}
```

**Error** - Erreur
```json
{
  "type": "error",
  "message": "No container selected"
}
```

---

## Codes d'erreur HTTP

| Code | Description |
|------|-------------|
| `200` | Succès |
| `400` | Requête invalide (ex: conteneur non sélectionné) |
| `404` | Ressource non trouvée |
| `500` | Erreur serveur |

## Voir aussi

- [[Backend-Structure|Structure Backend]]
- [[../05-Diagrams/sequence-websocket|Séquence WebSocket]]
