# Configuration

## Options CLI

### Commandes principales

| Commande | Description |
|----------|-------------|
| `todoo list` | Lister les conteneurs et modules |
| `todoo run` | Exécuter des tests |
| `todoo web` | Lancer l'interface web |

### Options globales

| Option | Alias | Description | Défaut |
|--------|-------|-------------|--------|
| `--container` | `-c` | Nom ou ID du conteneur | - |
| `--help` | `-h` | Afficher l'aide | - |
| `--version` | `-v` | Afficher la version | - |

### Options de `todoo run`

| Option | Alias | Description | Défaut |
|--------|-------|-------------|--------|
| `--test-tags` | `-t` | Tags de test Odoo | - |
| `--db-name` | `-d` | Nom de la base de données | `odoo` |
| `--db-host` | | Hôte de la base de données | `db` |
| `--db-password` | | Mot de passe DB | `odoo` |
| `--http-port` | | Port HTTP Odoo | `8070` |
| `--coverage` | `-C` | Activer la couverture | `false` |
| `--export` | `-e` | Format d'export | - |

### Options de `todoo web`

| Option | Description | Défaut |
|--------|-------------|--------|
| `--port` | Port du serveur web | `8000` |
| `--host` | Adresse d'écoute | `127.0.0.1` |

## Format des tags de test

Odoo utilise un format spécifique pour les tags de test:

```
/ModuleName                           # Tous les tests du module
/ModuleName:TestClassName             # Une classe de test
/ModuleName:TestClassName.test_method # Un test spécifique
/Module1,/Module2                     # Plusieurs modules
```

### Exemples

```bash
# Module complet
todoo run -c odoo_container -t /sale

# Classe spécifique
todoo run -c odoo_container -t /sale:TestSaleOrder

# Méthode spécifique
todoo run -c odoo_container -t /sale:TestSaleOrder.test_create_order

# Plusieurs modules
todoo run -c odoo_container -t /sale,/purchase
```

## Variables d'environnement

| Variable | Description | Défaut |
|----------|-------------|--------|
| `TODOO_DB_NAME` | Nom de la base | `odoo` |
| `TODOO_DB_HOST` | Hôte de la base | `db` |
| `TODOO_DB_PASSWORD` | Mot de passe | `odoo` |
| `TODOO_HTTP_PORT` | Port HTTP Odoo | `8070` |

## Fichier de configuration (futur)

> Note: Prévu pour v2.1

```yaml
# todoo.yaml
database:
  name: odoo
  host: db
  password: odoo

odoo:
  http_port: 8070
  addons_path: /mnt/extra-addons

defaults:
  coverage: false
  export: json
```
