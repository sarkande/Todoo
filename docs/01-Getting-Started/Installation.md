# Installation

## Prérequis

- **Python** 3.11 ou supérieur
- **Docker** installé et en cours d'exécution
- **pipx** (recommandé) ou pip

## Installation via pipx (recommandé)

```bash
# Installer pipx si nécessaire
brew install pipx  # macOS
# ou
pip install --user pipx

# Installer todoo
pipx install odoo-test-runner

# Vérifier l'installation
todoo --version
```

## Installation via pip

```bash
pip install odoo-test-runner
```

## Installation depuis les sources

```bash
# Cloner le repository
git clone https://github.com/your-repo/todoo.git
cd todoo

# Installation en mode développement
pip install -e ".[dev]"
```

## Vérification

```bash
# Lister les conteneurs Docker disponibles
todoo list

# Lancer l'interface web
todoo web
```

## Prochaines étapes

- [[Quick-Start|Démarrage rapide]]
- [[Configuration|Options de configuration]]
