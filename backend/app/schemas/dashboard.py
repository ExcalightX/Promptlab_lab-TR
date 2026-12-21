from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.schemas.auth import AD_SOYAD_MAX, DOGUM_YILI_MIN

RoleName = Literal["Öğrenci", "Eğitmen", "Yönetici"]
LessonState = Literal["baslamadi", "devam", "tamamlandi"]


class DashboardInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProgressInput(DashboardInput):
    tamamla: bool = False


class LessonProgress(BaseModel):
    ders_id: int
    baslik: str
    durum: LessonState


class ModuleProgress(BaseModel):
    modul_id: int
    baslik: str
    yuzde: int
    dersler: list[LessonProgress]


class BadgeSummary(BaseModel):
    rozet_id: int
    ad: str
    aciklama: str | None


class AttemptHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    deneme_id: int
    alistirma_id: int | None
    prompt_metni: str
    skor: int | None
    geri_bildirim: str | None
    ornek_sonuc: bool
    deneme_tarihi: datetime | None
    itiraz_zamani: datetime | None


class StudentDashboard(BaseModel):
    toplam_puan: int
    moduller: list[ModuleProgress]
    rozetler: list[BadgeSummary]
    denemeler: list[AttemptHistory]


class InstructorSummary(BaseModel):
    alistirma_id: int
    ders_basligi: str
    gorev_metni: str
    ortalama_skor: float
    tamamlanma_yuzdesi: float
    ogrenci_sayisi: int


class AdminAccount(BaseModel):
    kullanici_id: int
    ad_soyad: str
    rol: str | None
    aktif: bool


class AdminDashboard(BaseModel):
    hesap_sayisi: int
    bugunku_deneme: int
    bugunku_yz_istegi: int
    bugunku_yz_belirteci: int
    hesaplar: list[AdminAccount]
    sonraki_sayfa: bool


class AccountModeration(DashboardInput):
    rol: RoleName | None = None
    etkisizlestir: bool = False


class PasswordConfirmation(DashboardInput):
    mevcut_sifre: Annotated[str, StringConstraints(min_length=1, max_length=128)]


class AccountUpdate(PasswordConfirmation):
    ad_soyad: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=AD_SOYAD_MAX)
    ]
    eposta: EmailStr
    dogum_yili: Annotated[int | None, Field(ge=DOGUM_YILI_MIN)]
    veli_onayi_beyani: bool = False


class AccountDeletion(BaseModel):
    silme_zamani: datetime
