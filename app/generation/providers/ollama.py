import httpx

from app.core.config import get_settings


class OllamaGenerationProvider:
    def __init__(self) -> None:
        settings = get_settings()

        self.base_url = settings.local_llm_base_url.rstrip("/")
        self.model = settings.local_llm_model
        self.timeout = 60.0

    async def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                )

            response.raise_for_status()

        except httpx.ConnectError as exc:
            raise RuntimeError(
                "Could not connect to Ollama. Ensure Ollama is running."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ollama returned an error: {exc.response.text}"
            ) from exc

        data = response.json()

        generated_text = data.get("response")

        if not generated_text:
            raise RuntimeError("Ollama returned an empty response")

        return generated_text.strip()