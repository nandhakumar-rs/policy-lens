import asyncio

from app.generation.providers.ollama import OllamaGenerationProvider


async def main() -> None:
    provider = OllamaGenerationProvider()

    response = await provider.generate(
        "Reply with only: PolicyLens is ready"
    )

    print(response)


asyncio.run(main())