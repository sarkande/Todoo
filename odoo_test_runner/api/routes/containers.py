"""Container management routes."""
from fastapi import APIRouter, HTTPException

from ...core.models import Container, SelectContainerRequest
from ...services.docker import list_containers, get_container_by_id
from ..state import state

router = APIRouter(prefix="/api", tags=["containers"])


@router.get("/containers")
async def get_containers() -> list[Container]:
    """List all running Docker containers."""
    try:
        return list_containers()
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/select-container")
async def select_container(request: SelectContainerRequest) -> Container:
    """Select a container for testing."""
    container = get_container_by_id(request.container_id)
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    state.current_container = container
    return container


@router.get("/current-container")
async def get_current_container() -> Container | None:
    """Get the currently selected container."""
    return state.current_container


@router.delete("/current-container")
async def clear_current_container():
    """Clear the current container selection."""
    state.current_container = None
    return {"status": "ok"}


@router.get("/modules")
async def get_modules(addons_path: str = "/mnt/extra-addons"):
    """List all modules with tests in the current container."""
    from ...services.docker import list_modules_with_tests

    if not state.current_container:
        raise HTTPException(status_code=400, detail="No container selected")
    try:
        modules = list_modules_with_tests(state.current_container.name, addons_path)
        return {"modules": modules, "addons_path": addons_path}
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
