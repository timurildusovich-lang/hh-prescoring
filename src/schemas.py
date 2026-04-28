from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Subscores(BaseModel):
    hard_skills: int = Field(ge=0, le=100)
    experience: int = Field(ge=0, le=100)
    soft_skills: int = Field(ge=0, le=100)


class LLMScoringOutput(BaseModel):
    subscores: Subscores
    strengths: list[NonEmptyStr] = Field(default_factory=list)
    weaknesses: list[NonEmptyStr] = Field(default_factory=list)
    missing_skills: list[NonEmptyStr] = Field(default_factory=list)
    summary: NonEmptyStr


class FinalScoringResult(BaseModel):
    score: int = Field(ge=0, le=100)
    strengths: list[NonEmptyStr] = Field(default_factory=list)
    weaknesses: list[NonEmptyStr] = Field(default_factory=list)
    missing_skills: list[NonEmptyStr] = Field(default_factory=list)
    summary: NonEmptyStr


class HistoryRecord(BaseModel):
    schema: Literal["hr-scoring/v1"] = "hr-scoring/v1"
    ts_iso: NonEmptyStr
    candidate_name: NonEmptyStr
    source: Literal["pdf", "pasted_text"]
    file_name: str | None = None
    vacancy_text: NonEmptyStr
    weights: dict[str, float]
    llm: LLMScoringOutput
    result: FinalScoringResult
