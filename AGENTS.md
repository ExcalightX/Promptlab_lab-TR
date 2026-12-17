# AGENTS.md

promptlab_TR – Türkçe yapay zekâ okuryazarlığı platformu (FastAPI + React + PostgreSQL).

Önce şunları oku: `.cursor/rules/` (güvenlik, KVKK, iş akışı kuralları), `docs/PLAN.md` (faz planı), `docs/promptlab_TR_Proje_Raporu.docx` (tasarım).

Kısa kurallar:
- Bir seferde tek faz/görev; bitince `docs/PLAN.md`'de işaretle.
- Güvenlik ve KVKK kuralları tartışılmaz: sır yok, gerçek kişisel veri yok, yetki kontrolü sunucuda.
- Kod İngilizce, arayüz metni Türkçe, DB adları raporla aynı.
- Test yazmadan görevi bitirme; commit'ler küçük ve Conventional Commits biçiminde.

Komutlar: bkz. `README.md` → "Geliştirme ortamı".
