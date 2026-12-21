from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.schemas.learning import Id, Title

PromptText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
STATE = Literal["beklemede", "yayinda", "reddedildi"]


class LibraryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ShareInput(LibraryInput):
    baslik: Title
    metin: PromptText
    kategori_id: Id


class RatingInput(LibraryInput):
    puan: Annotated[int, Field(strict=True, ge=1, le=5)]
    yorum: ShortText | None = None


class ReportInput(LibraryInput):
    neden: Literal["kisisel_veri", "uygunsuz_icerik", "spam", "diger"]


class DecisionInput(LibraryInput):
    karar: Literal["yayinda", "reddedildi"]
    gerekce: ShortText | None = None

    @model_validator(mode="after")
    def validate_reason(self) -> "DecisionInput":
        if self.karar == "reddedildi" and self.gerekce is None:
            raise ValueError("Ret gerekçesi gereklidir.")
        return self


class Category(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    kategori_id: int
    ad: str


class PromptSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    prompt_id: int
    kategori_id: int | None
    baslik: str


class RatingSummary(BaseModel):
    ortalama: float | None
    oy_sayisi: int


class PromptDetail(PromptSummary, RatingSummary):
    metin: str
    yorumlar: list[str]


class PromptPage(BaseModel):
    kayitlar: list[PromptSummary]
    sonraki_sayfa: bool


class OwnedPrompt(PromptSummary):
    durum: STATE | None
    gerekce: str | None


class ModerationItem(PromptSummary):
    metin: str
    durum: STATE | None
    tarama_uyarisi: bool
    sikayetler: list[str]
