from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.learning import Criterion

PROMPT_LIMIT = 2000
Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class AttemptInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=PROMPT_LIMIT)
    ]


class CriterionReason(BaseModel):
    model_config = ConfigDict(extra="forbid")
    anahtar: str
    gerekce: Reason


class EvaluationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    puan: Annotated[int, Field(strict=True, ge=0, le=100)]
    olcutler: Annotated[list[CriterionReason], Field(min_length=1, max_length=10)]


class AttemptQuota(BaseModel):
    kalan_hak: int
    yenilenme_zamani: datetime


class AttemptResult(EvaluationResult, AttemptQuota):
    deneme_id: int
    ornek_sonuc: bool


class Rubric(BaseModel):
    kriterler: Annotated[list[Criterion], Field(min_length=1, max_length=10)]
