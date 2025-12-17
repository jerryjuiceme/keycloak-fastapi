from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

from src.config import settings

# from .embeddings import router as embeddings_router
# from .search_results import router as search_results_router
# from .speakers import router as speakers_router


http_bearer = HTTPBearer(auto_error=False)

api_router = APIRouter(
    prefix=settings.api.v1.prefix,
    dependencies=[
        Depends(http_bearer),
    ],
)
# api_router.include_router(speakers_router)
# api_router.include_router(search_results_router)
