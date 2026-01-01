"""Backwards compatibility - imports from core.models."""
# Re-export all models from the new location
from .core.models import (
    TestStatus, Container, TestParams, TestResult, TestRun, SelectContainerRequest
)

__all__ = [
    'TestStatus', 'Container', 'TestParams', 'TestResult', 'TestRun',
    'SelectContainerRequest'
]
