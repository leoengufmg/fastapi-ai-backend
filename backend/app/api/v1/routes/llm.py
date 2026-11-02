from fastapi import APIRouter, Depends

from app.schemas.llm import LlmRequest, LlmResponse
from app.services.llm_service import LlmService

router = APIRouter()


@router.post("/complete", response_model=LlmResponse)
def complete(
    payload: LlmRequest, svc: LlmService = Depends(LlmService.from_settings)
) -> LlmResponse:
    return svc.complete(payload)
