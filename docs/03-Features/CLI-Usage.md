# Utilisation CLI

## Commandes

Todoo offre trois commandes principales:

| Commande | Description |
|----------|-------------|
| `todoo list` | Liste conteneurs et modules |
| `todoo run` | Exécute des tests |
| `todoo web` | Lance l'interface web |

---

## `todoo list`

Liste les conteneurs Docker ou les modules avec tests.

### Usage

```bash
# Lister les conteneurs
todoo list

# Lister les modules d'un conteneur
todoo list -c odoo_container
```

### Options

| Option | Description |
|--------|-------------|
| `-c, --container` | Conteneur pour lister les modules |
| `--addons-path` | Chemin des addons (défaut: `/mnt/extra-addons`) |

### Sortie conteneurs

```
Docker Containers
─────────────────
ID           NAME              IMAGE       STATUS
abc123...    my_odoo           odoo:16.0   Up 2 hours
def456...    test_odoo         odoo:17.0   Up 30 minutes
```

### Sortie modules

```
Modules with tests in my_odoo
─────────────────────────────
Module          Files   Classes
my_module       3       12
other_module    1       4
```

---

## `todoo run`

Exécute des tests dans un conteneur.

### Usage

```bash
todoo run -c CONTAINER -t TEST_TAGS [options]
```

### Options

| Option | Alias | Description | Défaut |
|--------|-------|-------------|--------|
| `--container` | `-c` | Conteneur cible | Requis |
| `--test-tags` | `-t` | Tags de test Odoo | Requis |
| `--db-name` | `-d` | Nom de la base | `odoo` |
| `--db-host` | | Hôte de la base | `db` |
| `--db-password` | | Mot de passe DB | `odoo` |
| `--http-port` | | Port HTTP Odoo | `8070` |
| `--coverage` | `-C` | Activer couverture | `false` |
| `--export` | `-e` | Format d'export | - |

### Exemples

```bash
# Test basique
todoo run -c odoo -t /sale

# Avec couverture
todoo run -c odoo -t /sale -C

# Export JSON
todoo run -c odoo -t /sale -e json > results.json

# Base personnalisée
todoo run -c odoo -t /sale -d my_database

# Port personnalisé
todoo run -c odoo -t /sale --http-port 8071

# Classe spécifique
todoo run -c odoo -t /sale:TestSaleOrder

# Méthode spécifique
todoo run -c odoo -t /sale:TestSaleOrder.test_create
```

### Sortie

```
Running tests: /sale
Container: odoo_container
Database: odoo

2024-01-15 10:00:00,123 INFO Starting TestSaleOrder.test_create ...
2024-01-15 10:00:01,456 INFO Starting TestSaleOrder.test_update ...
...

Results
───────
✓ TestSaleOrder.test_create         passed
✓ TestSaleOrder.test_update         passed
✗ TestSaleOrder.test_delete         failed
  └─ AssertionError: Expected True but got False

Summary: 2 passed, 1 failed, 0 errors (3 total)
```

---

## `todoo web`

Lance l'interface web.

### Usage

```bash
todoo web [options]
```

### Options

| Option | Description | Défaut |
|--------|-------------|--------|
| `--port` | Port du serveur | `8000` |
| `--host` | Adresse d'écoute | `127.0.0.1` |

### Exemples

```bash
# Défaut (localhost:8000)
todoo web

# Port personnalisé
todoo web --port 8080

# Accessible depuis le réseau
todoo web --host 0.0.0.0
```

### Sortie

```
Starting Odoo Test Runner...
Server running at http://127.0.0.1:8000
Press Ctrl+C to stop
```

---

## Variables d'environnement

Les options peuvent être définies via variables d'environnement:

| Variable | Option équivalente |
|----------|-------------------|
| `TODOO_DB_NAME` | `--db-name` |
| `TODOO_DB_HOST` | `--db-host` |
| `TODOO_DB_PASSWORD` | `--db-password` |
| `TODOO_HTTP_PORT` | `--http-port` |

```bash
export TODOO_DB_NAME=my_database
export TODOO_DB_PASSWORD=secret
todoo run -c container -t /Module
```

---

## Codes de sortie

| Code | Signification |
|------|---------------|
| 0 | Tous les tests passés |
| 1 | Au moins un test échoué |
| 2 | Erreur d'exécution |

### Intégration CI

```bash
todoo run -c container -t /Module
if [ $? -eq 0 ]; then
  echo "All tests passed!"
else
  echo "Some tests failed!"
  exit 1
fi
```

---

## Complétion shell

### Bash

```bash
# Ajouter à ~/.bashrc
eval "$(_TODOO_COMPLETE=bash_source todoo)"
```

### Zsh

```bash
# Ajouter à ~/.zshrc
eval "$(_TODOO_COMPLETE=zsh_source todoo)"
```

### Fish

```fish
# Ajouter à ~/.config/fish/completions/todoo.fish
eval (env _TODOO_COMPLETE=fish_source todoo)
```

## Voir aussi

- [[../01-Getting-Started/Quick-Start|Démarrage rapide]]
- [[../01-Getting-Started/Configuration|Configuration]]
- [[Test-Execution|Exécution des tests]]
