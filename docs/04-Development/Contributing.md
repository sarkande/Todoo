# Contribuer

Merci de votre intérêt pour contribuer à Todoo!

## Workflow Git

### 1. Fork et clone

```bash
# Fork sur GitHub, puis:
git clone https://github.com/YOUR_USERNAME/todoo.git
cd todoo
git remote add upstream https://github.com/original/todoo.git
```

### 2. Créer une branche

```bash
git checkout -b feature/ma-fonctionnalite
# ou
git checkout -b fix/mon-bugfix
```

### Conventions de nommage

| Type | Préfixe | Exemple |
|------|---------|---------|
| Nouvelle fonctionnalité | `feature/` | `feature/dark-mode` |
| Correction de bug | `fix/` | `fix/parser-error` |
| Documentation | `docs/` | `docs/api-reference` |
| Refactoring | `refactor/` | `refactor/docker-service` |
| Tests | `test/` | `test/log-parser` |

### 3. Développer

```bash
# Installer les dépendances dev
pip install -e ".[dev]"

# Faire les modifications...

# Vérifier le code
ruff check .
ruff format .
mypy odoo_test_runner

# Lancer les tests
pytest
```

### 4. Commiter

Utilisez des messages de commit conventionnels:

```
type(scope): description

[body optionnel]

[footer optionnel]
```

Types:
- `feat`: Nouvelle fonctionnalité
- `fix`: Correction de bug
- `docs`: Documentation
- `style`: Formatage (pas de changement de code)
- `refactor`: Refactoring
- `test`: Ajout/modification de tests
- `chore`: Maintenance

Exemples:
```bash
git commit -m "feat(parser): add support for psycopg2 errors"
git commit -m "fix(api): handle missing container gracefully"
git commit -m "docs(readme): update installation instructions"
```

### 5. Push et PR

```bash
git push origin feature/ma-fonctionnalite
```

Créez une Pull Request sur GitHub avec:
- Titre clair
- Description des changements
- Référence aux issues liées (#123)
- Screenshots si UI

---

## Standards de code

### Python

- **Style**: PEP 8, vérifié par Ruff
- **Types**: Type hints obligatoires
- **Docstrings**: Google style
- **Line length**: 100 caractères max

```python
def parse_line(self, line: str) -> TestResult | None:
    """Parse a single log line.

    Args:
        line: The log line to parse.

    Returns:
        A TestResult if a test is complete, None otherwise.
    """
    ...
```

### TypeScript (Frontend)

- **Style**: Prettier + ESLint
- **Types**: Stricts, pas de `any`
- **Components**: Functional avec hooks
- **Naming**: PascalCase pour composants, camelCase pour fonctions

```typescript
interface ContainerCardProps {
  container: Container;
  onSelect: (id: string) => void;
}

export function ContainerCard({ container, onSelect }: ContainerCardProps) {
  // ...
}
```

---

## Tests

### Écrire des tests

```python
# tests/unit/test_log_parser.py
import pytest
from odoo_test_runner.log_parser import LogParser

class TestLogParser:
    def test_parse_test_start(self):
        parser = LogParser()
        line = "2024-01-15 10:00:00 INFO Starting TestClass.test_method ..."
        parser.parse_line(line)

        assert len(parser.pending_tests) == 1
        assert "TestClass.test_method" in parser.pending_tests

    def test_parse_failure(self):
        # ...
```

### Couverture minimum

- Nouvelles fonctionnalités: 80%+
- Corrections de bugs: Test reproduisant le bug

---

## Documentation

### Mettre à jour la doc

Si votre contribution affecte la documentation:
1. Mettez à jour les fichiers Markdown dans `docs/`
2. Ajoutez des liens croisés si nécessaire
3. Mettez à jour les diagrammes Mermaid si l'architecture change

### Changelog

Ajoutez une entrée dans `docs/06-Changelog/`:

```markdown
## [Unreleased]

### Added
- Support for psycopg2 error detection in log parser

### Fixed
- Container selection not persisting after refresh
```

---

## Review process

1. **CI automatique**: Tests, linting, type checking
2. **Review humaine**: Un mainteneur review le code
3. **Demandes de changement**: Adressez les commentaires
4. **Merge**: Squash and merge par le mainteneur

---

## Besoin d'aide?

- Ouvrez une issue pour discuter avant de commencer
- Posez des questions dans les discussions GitHub
- Rejoignez le Discord (si disponible)

## Voir aussi

- [[Setup-Dev-Environment|Environnement de dev]]
- [[Testing-Strategy|Stratégie de tests]]
- [[Project-Structure|Structure du projet]]
