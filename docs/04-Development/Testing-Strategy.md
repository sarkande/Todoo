# Stratégie de tests

## Philosophie

- **Tests unitaires**: Rapides, isolés, nombreux
- **Tests d'intégration**: API complète, moins nombreux
- **Tests E2E**: Scénarios utilisateur critiques (futur)

---

## Structure des tests

```
tests/
├── conftest.py              # Fixtures partagées
├── unit/
│   ├── test_log_parser.py   # Parser de logs
│   ├── test_models.py       # Modèles Pydantic
│   ├── test_docker_service.py
│   └── test_exporters.py
├── integration/
│   ├── test_api_routes.py   # Endpoints REST
│   └── test_websocket.py    # WebSocket
└── fixtures/
    ├── sample_logs.txt      # Logs Odoo réels
    └── expected_results.json
```

---

## Tests unitaires

### Log Parser

```python
# tests/unit/test_log_parser.py
import pytest
from odoo_test_runner.log_parser import LogParser
from odoo_test_runner.models import TestStatus

class TestLogParser:
    @pytest.fixture
    def parser(self):
        return LogParser()

    def test_parse_test_start(self, parser):
        """Should detect test start pattern."""
        line = "2024-01-15 10:00:00,123 7375 INFO odoo Starting TestClass.test_method ..."
        parser.parse_line(line)

        assert "TestClass.test_method" in parser.pending_tests
        test = parser.pending_tests["TestClass.test_method"]
        assert test.test_class == "TestClass"
        assert test.test_method == "test_method"
        assert test.status == TestStatus.PASSED  # Default

    def test_parse_fail(self, parser):
        """Should detect FAIL pattern."""
        parser.parse_line("Starting TestClass.test_method ...")
        parser.parse_line("FAIL: TestClass.test_method")

        test = parser.pending_tests["TestClass.test_method"]
        assert test.status == TestStatus.FAILED

    def test_parse_psycopg2_error(self, parser):
        """Should capture psycopg2 errors."""
        parser.parse_line("Starting TestClass.test_method ...")
        parser.parse_line("ERROR: TestClass.test_method")
        parser.parse_line("Traceback (most recent call last):")
        parser.parse_line('psycopg2.errors.UndefinedTable: relation "foo" does not exist')

        test = parser.pending_tests["TestClass.test_method"]
        assert test.status == TestStatus.ERROR
        assert "UndefinedTable" in test.error_message

    def test_finalize_returns_results(self, parser):
        """Should convert pending tests to results."""
        parser.parse_line("Starting Test.method ...")
        results = parser.finalize()

        assert len(results) == 1
        assert results[0].test_class == "Test"
```

### Modèles

```python
# tests/unit/test_models.py
import pytest
from pydantic import ValidationError
from odoo_test_runner.models import TestParams, TestResult, TestStatus

class TestTestParams:
    def test_defaults(self):
        params = TestParams(test_tags="/Module")
        assert params.db_name == "odoo"
        assert params.http_port == 8070
        assert params.with_coverage is False

    def test_validation(self):
        with pytest.raises(ValidationError):
            TestParams()  # test_tags required

class TestTestResult:
    def test_creation(self):
        result = TestResult(
            module="my_module",
            test_class="TestClass",
            test_method="test_method",
            status=TestStatus.PASSED
        )
        assert result.error_message is None
```

### Exporters

```python
# tests/unit/test_exporters.py
import json
from odoo_test_runner import exporters
from odoo_test_runner.models import TestRun, TestResult, TestStatus

class TestExporters:
    @pytest.fixture
    def test_run(self):
        return TestRun(
            id="test123",
            container="container",
            test_tags="/Module",
            started_at=datetime.now(),
            results=[
                TestResult(
                    module="Module",
                    test_class="Test",
                    test_method="test_a",
                    status=TestStatus.PASSED
                )
            ]
        )

    def test_export_json(self, test_run):
        output = exporters.export_json(test_run)
        data = json.loads(output)
        assert data["id"] == "test123"
        assert len(data["results"]) == 1

    def test_export_csv(self, test_run):
        output = exporters.export_csv(test_run)
        lines = output.strip().split("\n")
        assert len(lines) == 2  # header + 1 result
        assert "Module,Test,test_a,passed" in lines[1]
```

---

## Tests d'intégration

### API Routes

```python
# tests/integration/test_api_routes.py
import pytest
from httpx import AsyncClient
from odoo_test_runner.app import app

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

class TestContainerRoutes:
    @pytest.mark.asyncio
    async def test_list_containers(self, client, mocker):
        mocker.patch(
            "odoo_test_runner.docker_service.list_containers",
            return_value=[{"id": "abc", "name": "test", "image": "odoo", "status": "Up"}]
        )

        response = await client.get("/api/containers")
        assert response.status_code == 200
        assert len(response.json()) == 1

    @pytest.mark.asyncio
    async def test_select_container_not_found(self, client, mocker):
        mocker.patch(
            "odoo_test_runner.docker_service.get_container_by_id",
            return_value=None
        )

        response = await client.post(
            "/api/select-container",
            json={"container_id": "nonexistent"}
        )
        assert response.status_code == 404
```

### WebSocket

```python
# tests/integration/test_websocket.py
import pytest
from httpx import AsyncClient
from starlette.testclient import TestClient
from odoo_test_runner.app import app

class TestWebSocket:
    def test_run_tests_no_container(self):
        client = TestClient(app)
        with client.websocket_connect("/ws/run-tests") as ws:
            ws.send_json({"test_tags": "/Module"})
            data = ws.receive_json()
            assert data["type"] == "error"
            assert "No container" in data["message"]
```

---

## Fixtures

### Sample logs

```text
# tests/fixtures/sample_logs.txt
2024-01-15 10:00:00,123 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestMain.test_create ...
2024-01-15 10:00:01,456 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestMain.test_update ...
2024-01-15 10:00:01,789 7375 INFO odoo odoo.addons.my_module.tests.test_main: ======================================================================
2024-01-15 10:00:01,789 7375 ERROR odoo odoo.addons.my_module.tests.test_main: FAIL: TestMain.test_update
2024-01-15 10:00:01,790 7375 ERROR odoo Traceback (most recent call last):
2024-01-15 10:00:01,790 7375 ERROR odoo   File "/mnt/extra-addons/my_module/tests/test_main.py", line 45
2024-01-15 10:00:01,790 7375 ERROR odoo AssertionError: Expected True but got False
```

### conftest.py

```python
# tests/conftest.py
import pytest
from pathlib import Path

@pytest.fixture
def sample_logs():
    path = Path(__file__).parent / "fixtures" / "sample_logs.txt"
    return path.read_text().strip().split("\n")

@pytest.fixture
def mock_container():
    return {
        "id": "abc123",
        "name": "test_odoo",
        "image": "odoo:16.0",
        "status": "Up 2 hours"
    }
```

---

## Commandes

```bash
# Tous les tests
pytest

# Avec couverture
pytest --cov=odoo_test_runner --cov-report=html

# Tests unitaires uniquement
pytest tests/unit/

# Tests d'intégration uniquement
pytest tests/integration/

# Un fichier spécifique
pytest tests/unit/test_log_parser.py

# Verbose
pytest -v

# Parallèle
pytest -n auto
```

---

## CI/CD

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: pip install -e ".[dev]"

      - name: Lint
        run: ruff check .

      - name: Type check
        run: mypy odoo_test_runner

      - name: Test
        run: pytest --cov=odoo_test_runner --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

## Voir aussi

- [[Setup-Dev-Environment|Environnement de dev]]
- [[Contributing|Contribuer]]
