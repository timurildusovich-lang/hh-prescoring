from __future__ import annotations

from dataclasses import dataclass

from .schemas import FinalScoringResult, LLMScoringOutput


@dataclass(frozen=True)
class Weights:
    hard: float
    experience: float
    soft: float


def normalize_weights(hard: float, experience: float, soft: float) -> Weights:
    hard = float(hard)
    experience = float(experience)
    soft = float(soft)
    total = hard + experience + soft
    if total <= 0:
        # sensible default
        return Weights(hard=1 / 3, experience=1 / 3, soft=1 / 3)
    return Weights(hard=hard / total, experience=experience / total, soft=soft / total)


def weighted_score(llm: LLMScoringOutput, w: Weights) -> int:
    hard = llm.subscores.hard_skills
    exp = llm.subscores.experience
    soft = llm.subscores.soft_skills
    value = (hard * w.hard) + (exp * w.experience) + (soft * w.soft)
    return int(round(value))


def build_final_result(llm: LLMScoringOutput, w: Weights) -> FinalScoringResult:
    score = weighted_score(llm, w)
    return FinalScoringResult(
        score=score,
        strengths=llm.strengths,
        weaknesses=llm.weaknesses,
        missing_skills=llm.missing_skills,
        summary=llm.summary,
    )

