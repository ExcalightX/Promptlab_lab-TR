"""Meslek alanlarına göre ek alıştırmalar. Tüm senaryolar kurgusaldır.

Ayrı bir modüle eklenir; böylece mevcut derslerin tamamlanma koşulu değişmez.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Alistirma, Ders, Kategori, Modul

MODULE_TITLE = "Meslek Senaryoları"
KRITERLER = [
    {
        "anahtar": "gorev",
        "ad": "Görev",
        "aciklama": "İstenen eylemi açık olarak belirtir.",
        "agirlik": 25,
    },
    {
        "anahtar": "baglam",
        "ad": "Bağlam",
        "aciklama": "Konuyu ve hedef kitleyi açıklar.",
        "agirlik": 25,
    },
    {
        "anahtar": "kisit",
        "ad": "Kısıt",
        "aciklama": "En az bir ölçülebilir sınır koyar.",
        "agirlik": 25,
    },
    {
        "anahtar": "bicim",
        "ad": "Çıktı biçimi",
        "aciklama": "Yanıtın hangi biçimde verileceğini söyler.",
        "agirlik": 25,
    },
]

KATEGORILER = (
    "Sağlık ve Tıp",
    "Hemşirelik ve İlk Yardım",
    "Eczacılık",
    "Psikoloji ve Rehberlik",
    "Lojistik",
    "Askerî Lojistik ve Eğitim",
    "Eğitim",
    "Hukuk",
    "Yazılım ve Kodlama",
    "Yapay Zekâ ve Veri",
    "Siber Güvenlik",
    "Elektronik ve Otomasyon",
    "Makine ve Üretim",
    "İnşaat ve Mimarlık",
    "Enerji ve Çevre",
    "Tarım ve Hayvancılık",
    "Gıda ve Aşçılık",
    "Turizm ve Otelcilik",
    "Ulaştırma ve Havacılık",
    "Denizcilik",
    "Bankacılık ve Finans",
    "Muhasebe",
    "Pazarlama ve Satış",
    "İnsan Kaynakları",
    "Girişimcilik",
    "Müşteri Hizmetleri",
    "Proje Yönetimi",
    "Kamu Yönetimi",
    "Gazetecilik ve Medya",
    "Sosyal Medya",
    "Grafik ve Tasarım",
    "Sanat ve Müzik",
    "Spor ve Antrenörlük",
    "Bilim ve Araştırma",
    "Akademik Yazım",
    "Dil Öğrenimi ve Çeviri",
    "Kariyer ve İş Arama",
    "Afet ve Acil Durum",
    "İş Sağlığı ve Güvenliği",
    "Günlük Yaşam",
    "Diğer",
)

# (ders başlığı, ((görev, zorluk), ...))
SCENARIOS = (
    (
        "Sağlık",
        (
            (
                "Kurgusal bir aile sağlığı merkezi el yıkama alışkanlığını artırmak istiyor. "
                "Bekleme salonu afişinin metnini ürettirecek bir prompt yazın.",
                1,
            ),
            (
                "Kurgusal bir klinikte randevuya gelmeyen hasta sayısı yüksek. Kişisel veri "
                "kullanmadan hatırlatma süreci önerisi isteyen bir prompt yazın.",
                3,
            ),
        ),
    ),
    (
        "Lojistik",
        (
            (
                "Kurgusal bir depoda yanlış raflanan koliler artıyor. Yeni personel için "
                "raflama kontrol listesi ürettirecek bir prompt yazın.",
                2,
            ),
            (
                "Kurgusal bir kargo firmasının üç aracı ve on iki teslimat noktası var. Günlük "
                "dağıtım planı taslağı isteyen, eksik bilgileri sordurtan bir prompt yazın.",
                4,
            ),
        ),
    ),
    (
        "Askerî lojistik ve eğitim",
        (
            (
                "Kurgusal bir birlikte yeni gelen personele yangın tahliyesi anlatılacak. "
                "Kısa bir eğitim akışı ürettirecek bir prompt yazın.",
                2,
            ),
            (
                "Kurgusal bir birliğin kış malzemesi sayımı yapılacak. Envanter takip tablosu "
                "taslağı isteyen bir prompt yazın.",
                3,
            ),
        ),
    ),
    (
        "Eğitim",
        (
            (
                "Bir ortaokul öğretmeni kesirleri günlük hayattan örneklerle anlatacak. "
                "40 dakikalık ders planı ürettirecek bir prompt yazın.",
                1,
            ),
            (
                "Kurgusal bir meslek lisesi öğrencilerin devre kurma projelerini puanlayacak. "
                "Dereceli puanlama anahtarı isteyen bir prompt yazın.",
                3,
            ),
        ),
    ),
    (
        "Hukuk",
        (
            (
                "Kurgusal bir tüketici ayıplı bir ürün için satıcıya başvuracak. Sade dilli bir "
                "dilekçe taslağı isteyen ve uzman kontrolü uyarısı ekleten bir prompt yazın.",
                3,
            ),
            (
                "Kurgusal bir kira sözleşmesindeki belirsiz maddeleri listeletecek, kesin "
                "hukuki hüküm vermesini engelleyecek bir prompt yazın.",
                4,
            ),
        ),
    ),
)


def ensure_lesson(session: Session, title: str, order: int, text: str) -> Ders:
    module = session.scalar(
        select(Modul).where(Modul.baslik == MODULE_TITLE).order_by(Modul.modul_id)
    )
    if module is None:
        module = Modul(
            baslik=MODULE_TITLE,
            aciklama="Farklı mesleklerden kurgusal görevlerle prompt yazma alıştırmaları.",
            seviye="orta",
            sira_no=2,
            yayinda_mi=True,
        )
        session.add(module)
        session.flush()
    lesson = session.scalar(
        select(Ders)
        .where(Ders.modul_id == module.modul_id, Ders.baslik == title)
        .order_by(Ders.ders_id)
    )
    if lesson is None:
        lesson = Ders(
            modul_id=module.modul_id, baslik=title, icerik=text, sure_dk=10, sira_no=order
        )
        session.add(lesson)
        session.flush()
    return lesson


def add_task(session: Session, lesson: Ders, task: str, difficulty: int) -> bool:
    exists = session.scalar(
        select(Alistirma.alistirma_id)
        .where(Alistirma.ders_id == lesson.ders_id, Alistirma.gorev_metni == task)
        .limit(1)
    )
    if exists is not None:
        return False
    session.add(
        Alistirma(
            ders_id=lesson.ders_id,
            gorev_metni=task,
            kriterler=[dict(item) for item in KRITERLER],
            zorluk=difficulty,
            azami_puan=100,
        )
    )
    session.flush()
    return True


def seed_categories(session: Session) -> None:
    existing = set(session.scalars(select(Kategori.ad)))
    session.add_all(Kategori(ad=name) for name in KATEGORILER if name not in existing)
    session.flush()


def seed_professions(session: Session) -> None:
    seed_categories(session)
    for order, (field, tasks) in enumerate(SCENARIOS, start=1):
        lesson = ensure_lesson(
            session,
            field,
            order,
            f"{field} alanından kurgusal görevler. Promptunuzda görev, bağlam, kısıt ve "
            "çıktı biçimini belirtin. Gerçek kişisel veri kullanmayın.",
        )
        for task, difficulty in tasks:
            add_task(session, lesson, task, difficulty)
