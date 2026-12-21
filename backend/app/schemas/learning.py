from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Level = Literal["baslangic", "orta", "ileri"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Body = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20_000)]
Order = Annotated[int, Field(ge=1, le=32767)]
Id = Annotated[int, Field(gt=0, le=2147483647)]
ImagePath = Annotated[
    str,
    StringConstraints(max_length=240, pattern=r"^/ders-gorselleri/[a-z0-9_-]+\.(png|webp|jpe?g)$"),
]


class LearningInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ModuleInput(LearningInput):
    baslik: Title
    aciklama: Body | None = None
    seviye: Level
    sira_no: Order
    yayinda_mi: bool = False


class LessonInput(LearningInput):
    modul_id: Id
    baslik: Title
    icerik: Body
    sure_dk: Order | None = None
    sira_no: Order
    gorsel_yolu: ImagePath | None = None
    gorsel_alternatif_metni: Title | None = None

    @model_validator(mode="after")
    def validate_image(self) -> "LessonInput":
        if (self.gorsel_yolu is None) != (self.gorsel_alternatif_metni is None):
            raise ValueError("Görsel yolu ve alternatif metin birlikte girilmelidir.")
        return self


class Criterion(LearningInput):
    anahtar: Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,39}$")]
    ad: Title
    aciklama: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
    agirlik: Annotated[int, Field(ge=1, le=100)]


class ExerciseInput(LearningInput):
    ders_id: Id
    gorev_metni: Body
    kriterler: Annotated[list[Criterion], Field(min_length=1, max_length=10)]
    zorluk: Annotated[int, Field(ge=1, le=5)]
    azami_puan: Annotated[int, Field(ge=1, le=100)] = 100

    @model_validator(mode="after")
    def validate_criteria(self) -> "ExerciseInput":
        if sum(item.agirlik for item in self.kriterler) != 100:
            raise ValueError("Ölçüt ağırlıklarının toplamı 100 olmalıdır.")
        if len({item.anahtar for item in self.kriterler}) != len(self.kriterler):
            raise ValueError("Ölçüt anahtarları benzersiz olmalıdır.")
        return self


class ModuleSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    modul_id: int
    baslik: str
    aciklama: str | None
    seviye: Level | None
    sira_no: int
    yayinda_mi: bool | None


class LessonSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    ders_id: int
    baslik: str
    sure_dk: int | None
    sira_no: int


class ExerciseSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    alistirma_id: int
    gorev_metni: str
    zorluk: int | None
    azami_puan: int | None


class ModuleDetail(ModuleSummary):
    dersler: list[LessonSummary]


class LessonDetail(LessonSummary):
    modul_id: int | None
    icerik: str
    gorsel_yolu: str | None
    gorsel_alternatif_metni: str | None
    alistirmalar: list[ExerciseSummary]


class ExerciseDetail(ExerciseSummary):
    ders_id: int | None
    kriterler: list[Criterion]
