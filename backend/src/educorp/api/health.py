from typing import Annotated

from fastapi import APIRouter, Depends

from educorp.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str]:
    """Endpoint de liveness usado por Docker, CI e load balancers."""

    return {"status": "ok", "env": settings.app_env}
