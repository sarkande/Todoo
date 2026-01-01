"""Test execution routes."""
from fastapi import APIRouter, HTTPException

from ...core.models import TestRun
from ...services.log_parser import extract_summary
from ..state import state

router = APIRouter(prefix="/api", tags=["tests"])


@router.get("/results")
async def get_results() -> TestRun | None:
    """Get the results of the last test run."""
    return state.current_run


@router.get("/results/summary")
async def get_results_summary():
    """Get summary of the last test run."""
    if not state.current_run:
        return None
    return extract_summary(state.current_run.results)
