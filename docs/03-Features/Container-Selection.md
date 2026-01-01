# Sélection de conteneur

## Fonctionnement

Todoo permet de sélectionner un conteneur Docker Odoo parmi ceux en cours d'exécution.

## CLI

### Lister les conteneurs

```bash
todoo list
```

Affiche tous les conteneurs Docker en cours d'exécution:
```
CONTAINER ID   NAME              IMAGE       STATUS
abc123def456   my_odoo           odoo:16.0   Up 2 hours
def456abc789   other_container   nginx       Up 1 hour
```

### Sélectionner directement

```bash
todoo run -c my_odoo -t /MyModule
```

## Interface Web

### Écran de sélection

Au lancement de l'interface web, l'utilisateur voit la liste des conteneurs:

1. **Rafraîchir** - Bouton pour actualiser la liste
2. **Carte conteneur** - Pour chaque conteneur:
   - Nom
   - Image Docker
   - Status (Up, Exited...)
   - Date de création
   - Bouton "Select"

### Sélection

Cliquer sur "Select" pour un conteneur:
- Enregistre le conteneur dans l'état de l'application
- Redirige vers le dashboard principal
- Le conteneur reste sélectionné pour toute la session

### Changement de conteneur

Pour changer de conteneur:
- Cliquer sur le nom du conteneur dans le header
- Ou utiliser l'API: `DELETE /api/current-container`

## Filtrage (v2)

Dans la v2, des filtres seront disponibles:

- **Par image** - Filtrer par image Docker (odoo:*)
- **Par nom** - Recherche par nom de conteneur
- **Par status** - Running uniquement ou tous

## API

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/containers` | GET | Liste les conteneurs |
| `/api/select-container` | POST | Sélectionne un conteneur |
| `/api/current-container` | GET | Conteneur actuel |
| `/api/current-container` | DELETE | Désélectionne |

## Voir aussi

- [[../02-Architecture/API-Reference|Référence API]]
- [[Test-Execution|Exécution des tests]]
