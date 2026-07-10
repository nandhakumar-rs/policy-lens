from fastapi import APIRouter, status

router = APIRouter(tags=["System"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
    }


@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check() -> dict[str, str]:
    return {
        "status": "ready",
    }