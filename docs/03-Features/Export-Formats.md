# Formats d'export

Todoo permet d'exporter les résultats de tests dans plusieurs formats.

## Formats disponibles

| Format | Extension | Description |
|--------|-----------|-------------|
| JSON | `.json` | Format structuré, idéal pour l'intégration |
| CSV | `.csv` | Compatible tableurs (Excel, Google Sheets) |
| HTML | `.html` | Rapport visuel standalone |
| PDF | `.pdf` | Rapport imprimable |

---

## JSON

### CLI
```bash
todoo run -c container -t /Module -e json > results.json
```

### API
```bash
curl http://localhost:8000/api/export/json -o results.json
```

### Structure
```json
{
  "id": "abc12345",
  "container": "odoo_container",
  "test_tags": "/MyModule",
  "started_at": "2024-01-15T10:00:00",
  "finished_at": "2024-01-15T10:05:30",
  "status": "failed",
  "summary": {
    "total": 10,
    "passed": 8,
    "failed": 1,
    "errors": 1
  },
  "results": [
    {
      "module": "MyModule",
      "test_class": "TestFeature",
      "test_method": "test_create",
      "status": "passed",
      "timestamp": "2024-01-15 10:00:05",
      "error_message": null
    }
  ]
}
```

---

## CSV

### CLI
```bash
todoo run -c container -t /Module -e csv > results.csv
```

### API
```bash
curl http://localhost:8000/api/export/csv -o results.csv
```

### Structure
```csv
module,test_class,test_method,status,timestamp,error_message
MyModule,TestFeature,test_create,passed,2024-01-15 10:00:05,
MyModule,TestFeature,test_update,passed,2024-01-15 10:00:10,
MyModule,TestFeature,test_delete,failed,2024-01-15 10:00:15,AssertionError: Expected True
```

### Import Excel

1. Ouvrir Excel
2. Fichier → Importer
3. Sélectionner le fichier CSV
4. Délimiteur: Virgule
5. Encoding: UTF-8

---

## HTML

### CLI
```bash
todoo run -c container -t /Module -e html > report.html
```

### API
```bash
curl http://localhost:8000/api/export/html -o report.html
```

### Contenu

Le rapport HTML inclut:
- En-tête avec métadonnées (date, conteneur, tags)
- Résumé global (total, passed, failed, errors)
- Tableau des résultats avec couleurs par status
- Messages d'erreur formatés
- Styles CSS intégrés

### Exemple visuel

```
┌────────────────────────────────────────────┐
│         Test Results Report                │
│  Container: odoo_container                 │
│  Tags: /MyModule                           │
│  Date: 2024-01-15 10:05:30                │
├────────────────────────────────────────────┤
│  ✓ 8 passed   ✗ 1 failed   ⚠ 1 error     │
├────────────────────────────────────────────┤
│  TestFeature.test_create    [PASSED]       │
│  TestFeature.test_update    [PASSED]       │
│  TestFeature.test_delete    [FAILED]       │
│    └─ AssertionError: Expected True        │
└────────────────────────────────────────────┘
```

---

## PDF

### CLI
```bash
todoo run -c container -t /Module -e pdf > report.pdf
```

### API
```bash
curl http://localhost:8000/api/export/pdf -o report.pdf
```

### Contenu

Similaire au HTML mais optimisé pour l'impression:
- Mise en page A4
- Pagination automatique
- En-têtes et pieds de page
- Couleurs adaptées à l'impression

### Dépendance

Le PDF est généré à partir du HTML. Si `weasyprint` est disponible, il est utilisé pour une meilleure qualité.

---

## Interface Web (v2)

### Boutons d'export

```
┌────────────────────────────────────┐
│  Export Results:                   │
│  [JSON] [CSV] [HTML] [PDF]        │
└────────────────────────────────────┘
```

### Téléchargement

Cliquer sur un bouton déclenche le téléchargement automatique avec le nom:
- `test_results_2024-01-15_10-05.json`
- `test_results_2024-01-15_10-05.csv`
- etc.

---

## Comparaison des formats

| Critère | JSON | CSV | HTML | PDF |
|---------|------|-----|------|-----|
| Lisible humain | ○ | ◐ | ● | ● |
| Intégration CI | ● | ○ | ○ | ○ |
| Tableur | ○ | ● | ○ | ○ |
| Archivage | ◐ | ◐ | ● | ● |
| Partage | ○ | ○ | ● | ● |
| Taille | ◐ | ● | ○ | ○ |

Légende: ● Excellent | ◐ Moyen | ○ Limité

## Voir aussi

- [[Test-Execution|Exécution des tests]]
- [[../02-Architecture/API-Reference|API Export]]
