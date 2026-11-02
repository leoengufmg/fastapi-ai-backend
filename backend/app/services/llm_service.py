import json
from pathlib import Path

from app.core.config import settings
from app.schemas.llm import LlmRequest, LlmResponse

PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"


class LlmService:
    def __init__(self, provider: str):
        self.provider = provider

    @classmethod
    def from_settings(cls):
        return cls(settings.LLM_PROVIDER)

    def complete(self, payload: LlmRequest) -> LlmResponse:
        prompt = self._render_template(payload.template, payload.prompt)

        if self.provider == "bedrock" and settings.BEDROCK_LIVE:
            output = self._bedrock_infer(prompt)
            return LlmResponse(output=output, provider="bedrock")

        # Mock output for portfolio/demo use
        output = f"[mock:{payload.template}] {prompt[:200]}"
        return LlmResponse(output=output, provider="mock")

    def _render_template(self, name: str, user_prompt: str) -> str:
        template_path = PROMPTS_DIR / f"{name}.txt"
        if template_path.exists():
            template = template_path.read_text(encoding="utf-8")
            return template.replace("{{prompt}}", user_prompt)
        return user_prompt

    def _bedrock_infer(self, prompt: str) -> str:
        try:
            import boto3
        except Exception as exc:
            raise RuntimeError("boto3 required for Bedrock") from exc

        if not settings.BEDROCK_MODEL_ID:
            raise RuntimeError("BEDROCK_MODEL_ID not set")

        client = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)
        body = {
            "inputText": prompt,
            "textGenerationConfig": {"maxTokenCount": 256, "temperature": 0.2},
        }
        resp = client.invoke_model(
            modelId=settings.BEDROCK_MODEL_ID,
            body=json.dumps(body).encode("utf-8"),
            accept="application/json",
            contentType="application/json",
        )
        payload = resp["body"].read().decode("utf-8")
        return payload