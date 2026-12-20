"""İlk öğrenme modülleri. İçerik yalnızca kurgusal örnekler kullanır."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Alistirma, Ders, Modul

STARTER_LESSONS = (
    (
        "Promptun dört parçası",
        "Bir prompt, yapay zekâ aracına verdiğiniz görev tarifidir. İyi bir tarif görev, "
        "bağlam, kısıt ve çıktı biçimi içerir.\n\n"
        "Örnek: Okul bilim kulübü için su tasarrufu konusunda bir duyuru yaz. "
        "Ortaokul öğrencilerine seslen. Metin 60 kelimeyi geçmesin. "
        "Çıktıyı bir başlık ve üç madde olarak ver.",
        "Bir okul bilim kulübünün kurgusal etkinliği için duyuru üretecek bir prompt yazın.",
        (
            ("gorev", "Görev", "İstenen eylemi açık olarak belirtir.", 25),
            ("baglam", "Bağlam", "Konuyu ve hedef kitleyi açıklar.", 25),
            ("kisit", "Kısıt", "En az bir ölçülebilir sınır koyar.", 25),
            ("bicim", "Çıktı biçimi", "Yanıtın hangi biçimde verileceğini söyler.", 25),
        ),
    ),
    (
        "Çıktıyı kontrol etme",
        "Yanıtı kullanmadan önce önemli iddiaları belirleyin. İddiaları güvenilir bir "
        "kaynakla karşılaştırın. Belirsiz kalan noktaları işaretleyin.\n\n"
        "Örnek: Bu kurgusal duyurudaki doğrulanabilir iddiaları listele. Her iddia için "
        "hangi belgeye bakmam gerektiğini yaz. Kaynak bulamadığında bunu açıkça belirt.",
        "Kurgusal bir okul duyurusundaki iddiaları denetlemek için bir takip promptu yazın.",
        (
            ("iddia", "İddialar", "Doğrulanabilir iddiaları ayırmayı ister.", 40),
            ("kaynak", "Kaynak denetimi", "Kontrol edilebilecek bir kaynak türü ister.", 35),
            ("belirsizlik", "Belirsizlik", "Doğrulanamayan noktaları belirtmeyi ister.", 25),
        ),
    ),
)


def seed_learning(session: Session) -> None:
    title = "Prompt Temelleri"
    module = session.scalar(select(Modul).where(Modul.baslik == title).order_by(Modul.modul_id))
    if module is None:
        module = Modul(
            baslik=title,
            aciklama="Açık promptlar yazmayı ve üretilen yanıtları doğrulamayı öğrenin.",
            seviye="baslangic",
            sira_no=1,
            yayinda_mi=True,
        )
        session.add(module)
        session.flush()

    for order, (lesson_title, text, task, criteria) in enumerate(STARTER_LESSONS, start=1):
        lesson = session.scalar(
            select(Ders)
            .where(Ders.modul_id == module.modul_id, Ders.baslik == lesson_title)
            .order_by(Ders.ders_id)
        )
        if lesson is None:
            lesson = Ders(
                modul_id=module.modul_id, baslik=lesson_title, icerik=text, sure_dk=5, sira_no=order
            )
            if order == 1:
                lesson.gorsel_yolu = "/ders-gorselleri/promptun-dort-parcasi.png"
                lesson.gorsel_alternatif_metni = (
                    "Bir promptun dört parçası: görev, bağlam, kısıt ve çıktı biçimi."
                )
            session.add(lesson)
            session.flush()

        if (
            session.scalar(
                select(Alistirma.alistirma_id)
                .where(Alistirma.ders_id == lesson.ders_id, Alistirma.gorev_metni == task)
                .limit(1)
            )
            is None
        ):
            session.add(
                Alistirma(
                    ders_id=lesson.ders_id,
                    gorev_metni=task,
                    kriterler=[
                        {"anahtar": key, "ad": name, "aciklama": description, "agirlik": weight}
                        for key, name, description, weight in criteria
                    ],
                    zorluk=1,
                    azami_puan=100,
                )
            )
