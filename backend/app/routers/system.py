import logging

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas import HealthStatus
from app.services.generator import get_generator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthStatus)
def health(settings: Settings = Depends(get_settings)) -> HealthStatus:
    generator = get_generator(settings)
    device = generator.device
    logger.debug("Health check using device %s", device)
    return HealthStatus(status="ok", model_name=settings.musicgen_model_name, device=device)
