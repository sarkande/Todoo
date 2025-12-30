# Todoo - Odoo Test Runner

A modern web UI and CLI tool to run and monitor Odoo tests via Docker.

## Features

- **Web Interface** with real-time log streaming via WebSocket
- **Tree view** of test results grouped by module
- **Clickable filters** (Total / Passed / Failed / Errors)
- **Auto-detection** of test modules in `/mnt/extra-addons`
- **Export** to JSON, CSV, HTML, PDF
- **Clean CLI output** with verbose mode option
- **Shareable** via ngrok for team access

## Installation

```bash
# From GitHub
pip install git+https://github.com/sarkande/tester_odoo.git

# Or clone and install locally
git clone https://github.com/sarkande/tester_odoo.git
cd tester_odoo
pip install -e .
```

### PDF Export (optional)

For PDF export, install system dependencies:

```bash
# macOS
brew install cairo pango gdk-pixbuf libffi
```

## Usage

### Web Interface

```bash
# Start server on localhost:8080
todoo

# Start server accessible from network (for ngrok)
todoo --host 0.0.0.0 --port 8080
```

Then open http://localhost:8080 in your browser.

### CLI Mode

```bash
# Basic usage
todoo --cli -c <container_name> -t <test_tags>

# Examples
todoo --cli -c odoo_web -t /my_module
todoo --cli -c odoo_web -t /module1,/module2

# Verbose mode (show full Odoo logs)
todoo --cli -c odoo_web -t /my_module -v

# With custom database settings
todoo --cli -c odoo_web -t /my_module --db-name mydb --db-host localhost --db-password secret

# Export results
todoo --cli -c odoo_web -t /my_module --export json
todoo --cli -c odoo_web -t /my_module --export csv
todoo --cli -c odoo_web -t /my_module --export html
todoo --cli -c odoo_web -t /my_module --export pdf
```

### CLI Options

| Option | Description |
|--------|-------------|
| `--cli` | Run in CLI mode (no web server) |
| `-c, --container` | Docker container name or ID |
| `-t, --test-tags` | Test tags (e.g., `/ModuleName`) |
| `--db-name` | Database name (default: `odoo`) |
| `--db-host` | Database host (default: `db`) |
| `--db-password` | Database password (default: `odoo`) |
| `--http-port` | Odoo HTTP port (default: `8070`) |
| `--export` | Export format: `json`, `csv`, `html`, `pdf` |
| `-v, --verbose` | Show full Odoo logs |

### Web Interface Options

| Option | Description |
|--------|-------------|
| `--host` | Server host (default: `127.0.0.1`) |
| `--port` | Server port (default: `8080`) |

## Screenshots

### Container Selection
Select a running Docker container from the list.

### Test Dashboard
- Select test modules from `/mnt/extra-addons`
- Configure database settings
- Run tests with real-time progress
- View results in a tree structure by module
- Filter by status (click on Total/Passed/Failed/Errors)
- Export results in multiple formats

## Requirements

- Python 3.10+
- Docker
- Running Odoo container with test modules in `/mnt/extra-addons`

## License

MIT
