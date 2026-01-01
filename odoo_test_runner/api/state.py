"""Application state management."""
from ..core.models import Container, TestRun
from ..services.coverage import CoverageResult


class AppState:
    """Global application state."""

    def __init__(self):
        self.current_container: Container | None = None
        self.current_run: TestRun | None = None
        self.runs_history: list[TestRun] = []
        self.last_coverage: CoverageResult | None = None


# Global state instance
state = AppState()
