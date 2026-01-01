# Rapports de couverture

## Fonctionnement

Todoo utilise `python3-coverage` pour mesurer la couverture de code des tests Odoo.

## Activation

### CLI

```bash
todoo run -c container -t /MyModule -C
# ou
todoo run -c container -t /MyModule --coverage
```

### Interface Web

Cocher "Enable Coverage" avant de lancer les tests.

## Installation automatique

Si `python3-coverage` n'est pas installé dans le conteneur, Todoo l'installe automatiquement:

```bash
apt-get update -qq
apt-get install -y -qq python3-coverage
```

> Note: Nécessite les droits root dans le conteneur.

## Données collectées

| Métrique | Description |
|----------|-------------|
| `total_statements` | Nombre total de lignes de code |
| `total_missing` | Lignes non couvertes |
| `total_coverage` | Pourcentage de couverture |
| `files` | Détails par fichier |

### Par fichier

| Champ | Description |
|-------|-------------|
| `name` | Nom du fichier |
| `path` | Chemin complet |
| `statements` | Nombre de lignes |
| `missing` | Lignes non couvertes |
| `coverage` | Pourcentage |
| `missing_lines` | Numéros des lignes manquantes |

## Exemple de résultat

```json
{
  "total_statements": 500,
  "total_missing": 100,
  "total_coverage": 80,
  "files": [
    {
      "name": "models.py",
      "path": "/mnt/extra-addons/MyModule/models.py",
      "statements": 200,
      "missing": 40,
      "coverage": 80,
      "missing_lines": "45-50, 120, 135-140"
    },
    {
      "name": "controllers.py",
      "path": "/mnt/extra-addons/MyModule/controllers.py",
      "statements": 100,
      "missing": 10,
      "coverage": 90,
      "missing_lines": "25, 67-70"
    }
  ]
}
```

## Fichiers exclus

Par défaut, ces patterns sont exclus:

- `*/tests/*` - Fichiers de test
- `*/static/*` - Assets statiques
- `*/__pycache__/*` - Cache Python
- `*/__manifest__.py` - Manifeste
- `*/__init__.py` - Init files

## Rapport HTML

### Génération

```bash
# Via API
curl http://localhost:8000/api/coverage/html -o coverage.zip
unzip coverage.zip
open index.html
```

### Interface Web

Cliquer sur "Download HTML Report" dans l'onglet Coverage.

Le fichier ZIP contient:
- `index.html` - Page principale
- `*.html` - Page par fichier source
- `style.css` - Styles
- `coverage_html.js` - JavaScript

## Interface Web (v2)

### Panneau Coverage

Le panneau Coverage est **conditionnel**:
- Masqué si coverage non activé
- Affiché après exécution avec coverage
- Accessible via bouton dans la barre Results (grands écrans) ou onglet (petits écrans)

### Affichage

```
┌─────────────────────────────────────┐
│ Coverage: 80% (400/500 statements)  │
├─────────────────────────────────────┤
│ models.py          ████████░░ 80%   │  ← Cliquable
│ controllers.py     █████████░ 90%   │  ← Cliquable
│ wizards.py         ██████░░░░ 60%   │  ← Cliquable
├─────────────────────────────────────┤
│        [Download HTML Report]       │
└─────────────────────────────────────┘
```

### Vue source interactive

En cliquant sur un fichier, une modal s'ouvre avec:

```
┌─────────────────────────────────────────────┐
│ models.py                              [X]  │
├─────────────────────────────────────────────┤
│   1  from odoo import models, fields        │
│   2                                         │
│   3  class MyModel(models.Model):           │
│  44      _name = 'my.model'                 │
│  45█     if condition:          ← Rouge     │
│  46█         do_something()     ← Rouge     │
│  47█         return True        ← Rouge     │
│  48                                         │
│  49      def other_method(self):            │
│ ...                                         │
└─────────────────────────────────────────────┘
```

Les lignes manquantes (non couvertes) sont:
- Surlignées en rouge avec fond coloré
- Numéros de ligne en rouge également
- Parsing des plages (ex: "45-50" → lignes 45, 46, 47, 48, 49, 50)

## Commandes Docker

```bash
# Exécution avec coverage
docker exec container python3-coverage run \
  --data-file=/tmp/.coverage \
  --source=/mnt/extra-addons/MyModule \
  /usr/bin/odoo --test-tags /MyModule ...

# Rapport texte
docker exec container python3-coverage report \
  --data-file=/tmp/.coverage \
  --show-missing

# Génération HTML
docker exec container python3-coverage html \
  --data-file=/tmp/.coverage \
  --directory=/tmp/htmlcov
```

## Voir aussi

- [[Test-Execution|Exécution des tests]]
- [[../02-Architecture/API-Reference|API Coverage]]
