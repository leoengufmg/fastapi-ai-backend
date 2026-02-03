from pydantic import BaseModel


class LlmRequest(BaseModel):
    prompt: str
    template: str = "system"


class LlmResponse(BaseModel):
    output: str
    provider: str