# Démarrage rapide

## 1. Lancer un conteneur Odoo

Assurez-vous d'avoir un conteneur Odoo en cours d'exécution:

```bash
docker ps
# Exemple de sortie:
# CONTAINER ID   IMAGE              STATUS         NAMES
# abc123def456   odoo:16.0          Up 2 hours     my_odoo_container
```

## 2. Mode CLI

### Lister les modules avec tests

```bash
todoo list -c my_odoo_container
```

### Exécuter des tests

```bash
# Tous les tests d'un module
todoo run -c my_odoo_container -t /MyModule

# Une classe de test spécifique
todoo run -c my_odoo_container -t /MyModule:TestClassName

# Un test spécifique
todoo run -c my_odoo_container -t /MyModule:TestClassName.test_method_name

# Avec couverture de code
todoo run -c my_odoo_container -t /MyModule -C
```

## 3. Mode Web

```bash
# Lancer l'interface web
todoo web

# Sur un port spécifique
todoo web --port 8080
```

Ouvrez votre navigateur sur `http://localhost:8000` (ou le port configuré).

### Interface web

1. **Sélection du conteneur** - Choisissez votre conteneur Odoo
2. **Configuration** - Entrez le tag de test (ex: `/MyModule`)
3. **Options** - Activez la couverture si nécessaire
4. **Exécution** - Cliquez sur "Run Tests"
5. **Résultats** - Consultez les logs en temps réel et les résultats

## 4. Export des résultats

```bash
# JSON
todoo run -c container -t /Module --export json

# CSV
todoo run -c container -t /Module --export csv

# HTML
todoo run -c container -t /Module --export html

# PDF
todoo run -c container -t /Module --export pdf
```

## Prochaines étapes

- [[Configuration|Options avancées]]
- [[../03-Features/Test-Execution|Détails sur l'exécution]]
- [[../03-Features/Coverage-Reports|Rapports de couverture]]
