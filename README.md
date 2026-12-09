# Todoo - Odoo Test Runner

A modern web UI and CLI tool to run and monitor Odoo tests via Docker.

## Features

- **Web Interface** with real-time log streaming via WebSocket
- **Tree view** of test results grouped by module
- **Test selection** by module, file, or class
- **Coverage reports** with detailed per-file statistics
- **Tabbed interface** (Tests / Coverage / Logs)
- **Clickable filters** (Total / Passed / Failed / Errors / Coverage %)
- **Auto-detection** of test modules and classes in `/mnt/extra-addons`
- **Export** to JSON, CSV, HTML, PDF
- **Coverage HTML export** (downloadable zip)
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

# Public access (listen on all interfaces)
todoo -P

# Share via ngrok tunnel (auto public URL)
todoo -N
```

Then open http://localhost:8080 in your browser.

### CLI Mode

```bash
# Basic usage
todoo --cli -c <container_name> -t <test_tags>

# Examples
todoo --cli -c odoo_web -t /my_module
todoo --cli -c odoo_web -t /module1,/module2

# Run specific test class
todoo --cli -c odoo_web -t /my_module:TestClassName

# With coverage report
todoo --cli -c odoo_web -t /my_module -C

# Export HTML coverage report
todoo --cli -c odoo_web -t /my_module --coverage-html ./coverage_report

# Verbose mode (show full Odoo logs)
todoo --cli -c odoo_web -t /my_module -v

# With custom database settings
todoo --cli -c odoo_web -t /my_module --db-name mydb --db-host localhost --db-password secret

# Export results
todoo --cli -c odoo_web -t /my_module --export json
todoo --cli -c odoo_web -t /my_module --export csv
todoo --cli -c odoo_web -t /my_module --export html
todoo --cli -c odoo_web -t /my_module --export pdf

# Export to stdout (human-readable output goes to stderr)
todoo --cli -c odoo_web -t /my_module --export json --output -

# Use another Odoo config file in the container (e.g. one without Sentry)
todoo --cli -c odoo_web -t /my_module --odoo-conf /etc/odoo/odoo-runner.conf

# Parse a log produced by another runner instead of running Odoo
./odoo-run.sh test my_module | todoo --parse-log - --export json --output -
```

### Results

Each test is `passed`, `failed`, `error` or `skipped`. A failed test keeps the file and line of the failing
assertion. Hoot JS tests, which Odoo runs inside a single Python test (`WebSuite.test_unit_desktop`), are listed
one by one as sub-results; a failed JS test fails its suite.

The run fails when a test fails, when Odoo's own summary reports failures or errors, when Odoo exits with an
error code, or when the log contains no test.

### CLI Options

| Option | Description |
|--------|-------------|
| `--cli` | Run in CLI mode (no web server) |
| `-c, --container` | Docker container name or ID |
| `-t, --test-tags` | Test tags (e.g., `/Module`, `/Module:TestClass`) |
| `-C, --coverage` | Run tests with coverage report |
| `--coverage-html` | Export HTML coverage to directory |
| `--db-name` | Database name (default: `odoo`) |
| `--db-host` | Database host (default: `db`) |
| `--db-password` | Database password (default: `odoo`) |
| `--http-port` | Odoo HTTP port (default: `8070`) |
| `--export` | Export format: `json`, `csv`, `html`, `pdf` |
| `-o, --output` | Export destination, `-` for stdout (default: `test_results.<format>`) |
| `--parse-log` | Parse an existing Odoo test log (`-` for stdin) instead of running Odoo |
| `--odoo-conf` | Odoo configuration file inside the container, passed with `-c` |
| `-v, --verbose` | Show full Odoo logs |

### Web Interface Options

| Option | Description |
|--------|-------------|
| `--host` | Server host (default: `127.0.0.1`) |
| `--port` | Server port (default: `8080`) |
| `-P, --public` | Listen on all interfaces (0.0.0.0) |
| `-N, --ngrok` | Expose via ngrok tunnel (auto public URL) |

## Test Tag Formats

Odoo supports the following test tag formats:

| Format | Description |
|--------|-------------|
| `/Module` | Run all tests in module |
| `/Module:TestClass` | Run specific test class |
| `/Module:TestClass.test_method` | Run specific test method |
| `/Module1,/Module2` | Run multiple modules |

## Web Interface Features

### Test Selection
- Click on module checkbox to select all tests
- Expand module to see test files
- Click on file to select all classes in that file
- Tags are auto-generated based on selection

### Coverage Report
- Summary cards: Total Coverage %, Statements, Missing
- Per-file breakdown with progress bars
- Color coding: green (>=80%), yellow (>=60%), red (<60%)
- Download HTML coverage report as zip

### Tabs
- **Tests**: Test results tree with expand/collapse
- **Coverage**: Detailed coverage statistics
- **Logs**: Console output with syntax highlighting

## Requirements

- Python 3.10+
- Docker
- Running Odoo container with test modules in `/mnt/extra-addons`

## License

MIT
