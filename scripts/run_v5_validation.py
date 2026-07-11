import asyncio
import json
from pathlib import Path

import httpx


QUESTIONS_FILE = Path("data/evaluation/v5_questions.json")
OUTPUT_FILE = Path("data/evaluation/v5_results.json")

API_URL = "http://127.0.0.1:8000/search/ask"


async def run_validation() -> None:
    questions = json.loads(
        QUESTIONS_FILE.read_text(encoding="utf-8")
    )

    results = []

    async with httpx.AsyncClient(timeout=120.0) as client:
        for item in questions:
            question = item["question"]

            try:
                response = await client.post(
                    API_URL,
                    json={
                        "question": question,
                        "top_k": 5,
                    },
                )

                response.raise_for_status()
                data = response.json()

                results.append(
                    {
                        "question": question,
                        "expected_status": item["expected_status"],
                        "answer": data["answer"],
                        "prompt_version": data["prompt_version"],
                        "sources": data["sources"],
                        "request_status": "success",
                    }
                )

                print(f"Completed: {question}")

            except Exception as exc:
                results.append(
                    {
                        "question": question,
                        "expected_status": item["expected_status"],
                        "request_status": "failed",
                        "error": str(exc),
                    }
                )

                print(f"Failed: {question}")

    OUTPUT_FILE.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nResults saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(run_validation())