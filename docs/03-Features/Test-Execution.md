# Exécution des tests

## Format des tags de test Odoo

Odoo utilise un système de tags pour identifier les tests:

```
/ModuleName                           # Tous les tests du module
/ModuleName:TestClassName             # Une classe de test
/ModuleName:TestClassName.test_method # Une méthode spécifique
/Module1,/Module2                     # Plusieurs modules
```

## CLI

### Exécution basique

```bash
# Tous les tests d'un module
todoo run -c odoo_container -t /sale

# Classe spécifique
todoo run -c odoo_container -t /sale:TestSaleOrder

# Méthode spécifique
todoo run -c odoo_container -t /sale:TestSaleOrder.test_create

# Plusieurs modules
todoo run -c odoo_container -t /sale,/purchase
```

### Options

| Option | Description | Défaut |
|--------|-------------|--------|
| `-c, --container` | Conteneur cible | Requis |
| `-t, --test-tags` | Tags de test | Requis |
| `-d, --db-name` | Base de données | `odoo` |
| `--db-host` | Hôte DB | `db` |
| `--db-password` | Mot de passe DB | `odoo` |
| `--http-port` | Port Odoo | `8070` |
| `-C, --coverage` | Activer couverture | `false` |
| `-e, --export` | Format export | - |

### Exemples avancés

```bash
# Avec couverture
todoo run -c container -t /MyModule -C

# Export JSON
todoo run -c container -t /MyModule -e json

# Base personnalisée
todoo run -c container -t /MyModule -d my_db --db-password secret

# Port personnalisé (si 8070 est utilisé)
todoo run -c container -t /MyModule --http-port 8071
```

## Interface Web

### Configuration

1. **Test Tags** - Entrer le tag (ex: `/MyModule`) ou utiliser le sélecteur de modules
2. **Database** - Nom de la base (défaut: `odoo`)
3. **HTTP Port** - Port Odoo (défaut: `8070`, modifiable si conflit)
4. **Enable Coverage** - Checkbox pour activer la couverture

### Sélecteur de modules

Le composant **ModuleSelector** permet de:
- Voir tous les modules avec tests détectés
- Sélectionner/désélectionner avec checkboxes
- **Tous les modules sont sélectionnés par défaut**
- Génération automatique des tags

### Exécution

1. Cliquer sur **"Run Tests"**
2. Les logs apparaissent en temps réel dans la console
3. **Les résultats s'affichent en temps réel** (dès qu'un nouveau test démarre, le précédent est finalisé)
4. Le status global est mis à jour (Passed/Failed)

### Console de logs

Fonctionnalités:
- **Compteurs temps réel**: ⚠ warnings, ✗ errors
- **Filtres**: afficher uniquement warnings ou erreurs
- **Recherche texte**: filtrer les logs
- **Auto-scroll**: désactivable manuellement

### Résultats

Chaque test affiche:
- **Nom** - `TestClass.test_method`
- **Module** - Nom du module
- **Status** - Badge coloré (passed/failed/error)
- **Timestamp** - Heure d'exécution
- **Erreur** - Message d'erreur si applicable
- **Logs expansibles** - Cliquer sur ▶ pour voir les logs associés au test

### Filtres de résultats

Boutons de filtre cumulatifs:
- ✓ Passed (vert)
- ✗ Failed (rouge)
- ⚠ Error (orange)

Cliquer sur un filtre pour afficher/masquer ce type de résultat.

## Commande Docker générée

Sans couverture:
```bash
docker exec container_name odoo \
  -d odoo \
  --db_host db \
  --db_password odoo \
  --test-tags /MyModule \
  --stop-after-init \
  --http-port=8070
```

Avec couverture:
```bash
docker exec container_name python3-coverage run \
  --data-file=/tmp/.coverage \
  --source=/mnt/extra-addons/MyModule \
  --omit=*/tests/*,*/static/*,*/__pycache__/* \
  /usr/bin/odoo \
  -d odoo \
  --db_host db \
  --db_password odoo \
  --test-tags /MyModule \
  --stop-after-init \
  --http-port=8070
```

## Parsing des résultats

Le parser détecte automatiquement:

| Pattern | Signification |
|---------|---------------|
| `Starting TestClass.method ...` | Début d'un test |
| `FAIL: TestClass.method` | Test échoué |
| `ERROR: TestClass.method` | Erreur dans le test |
| `AssertionError: message` | Détails de l'assertion |
| `psycopg2.errors.X: message` | Erreur base de données |
| `X failed, Y error(s) of Z tests` | Résumé final |

## Streaming temps réel

```mermaid
sequenceDiagram
    participant UI as Interface
    participant WS as WebSocket
    participant DS as DockerService
    participant O as Odoo

    UI->>WS: Connect + params
    WS->>DS: run_tests_stream()
    DS->>O: docker exec odoo

    loop Chaque ligne
        O-->>DS: stdout line
        DS-->>WS: yield line
        WS-->>UI: {type: "log", line}
    end

    O-->>DS: Exit
    WS-->>UI: {type: "complete", summary}
```

## Voir aussi

- [[Coverage-Reports|Rapports de couverture]]
- [[Export-Formats|Formats d'export]]
- [[../02-Architecture/Data-Flow|Flux de données]]
