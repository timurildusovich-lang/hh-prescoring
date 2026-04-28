from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from ..config import get_openai_config
from ..schemas import LLMScoringOutput


SYSTEM_PROMPT = """Ты опытный HR-рекрутер и интервьюер.
Отвечай СТРОГО на русском языке.
Верни ТОЛЬКО валидный JSON. Без markdown. Без пояснений. Без лишних ключей.

Задача: оценить кандидата под указанную вакансию на основе текста резюме.

Верни JSON ровно по этой схеме:
{
  "subscores": { "hard_skills": 0-100, "experience": 0-100, "soft_skills": 0-100 },
  "strengths": ["..."],
  "weaknesses": ["..."],
  "missing_skills": ["..."],
  "summary": "..."
}

Правила:
- Все значения `subscores` — целые числа 0..100.
- `strengths` / `weaknesses` / `missing_skills` — массивы коротких фраз НА РУССКОМ.
- `summary` — короткий абзац НА РУССКОМ (2–5 предложений).
- Не добавляй никаких других полей и не меняй ключи.
- Пиши конкретно по вакансии: навыки/технологии/компетенции упоминай так, как они встречаются в тексте (если они на английском, оставь название как в исходнике), но формулировки вокруг — на русском.
"""


def _safe_json_loads(text: str) -> Any:
    text = (text or "").strip()
    # Common model behavior: wrap JSON in code-fences. Strip them if present.
    if text.startswith("```"):
        text = text.strip().strip("`").strip()
        # if it included a leading language tag, drop first line
        if "\n" in text:
            first, rest = text.split("\n", 1)
            if first.strip().lower() in {"json", "javascript"}:
                text = rest.strip()
        # also remove trailing fences if any survived
        if "```" in text:
            text = text.replace("```", "").strip()
    return json.loads(text)


def score_with_llm(*, vacancy_text: str, candidate_name: str, resume_text: str) -> LLMScoringOutput:
    api_key, model = get_openai_config()
    client = OpenAI(api_key=api_key)

    user_prompt = (
        f"VACANCY:\n{vacancy_text.strip()}\n\n"
        f"CANDIDATE_NAME:\n{candidate_name.strip()}\n\n"
        f"RESUME_TEXT:\n{resume_text.strip()}\n"
    )

    resp = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    data = _safe_json_loads(resp.output_text)
    return LLMScoringOutput.model_validate(data)

