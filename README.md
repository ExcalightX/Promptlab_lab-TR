# promptlab_TR

**Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu**

Bartın Meslek Yüksekokulu · Elektronik ve Otomasyon Bölümü / Yapay Zekâ Operatörlüğü Programı
Ders: Proje Çalışmaları (PRJ300) · Öğretim Elemanı: Esin Oruç · Aralık 2026

## Projenin Amacı

Üretken yapay zekâ araçlarından verimli, güvenli ve sorumlu biçimde yararlanmak; sorunu doğru ifade etme (prompt yazma), çıktıyı eleştirel değerlendirme ve kişisel verileri koruma gibi becerileri gerektirir. Türkçe, uygulamalı ve geri bildirim veren bir eğitim ortamının bulunmaması bu beceriler bakımından toplumsal bir eşitsizlik doğurmaktadır.

**promptlab_TR**, bu boşluğu doldurmak üzere tasarlanan, web tabanlı ve ücretsiz erişilebilir bir Türkçe yapay zekâ okuryazarlığı platformudur. Platform; kısa derslerden oluşan modüller, kullanıcının yazdığı prompt'u ölçütlere göre otomatik değerlendirip gerekçeli geri bildirim veren alıştırmalar, topluluk destekli bir prompt kütüphanesi ve ilerleme/rozet mekanizmaları sunar.

## Ekip Üyeleri

| Ad Soyad | Öğrenci No | Rol | Başlıca sorumluluklar |
|---|---|---|---|
| Göktuğ Vefa Uysal | 25019921058 | Proje yöneticisi ve arka yüz geliştirici | Gereksinim analizi, iş planı, veritabanı şeması, arka yüz (FastAPI), kimlik doğrulama, YZ değerlendirme servisi, dağıtım |
| Emre Umar | 25019921057 | Arayüz tasarımcısı ve ön yüz geliştirici | Arayüz (mockup) ve Figma prototipi, ön yüz (React), ders/alıştırma ekranları, panolar, erişilebilirlik, pilot test uygulaması |
| Nabi Doğan | 25019921044 | Test, içerik ve belgelendirme sorumlusu | Birim/entegrasyon/sistem testleri, SUS anketi, ders içerikleri, moderasyon kuralları, KVKK ve etik belgeleri, kullanım kılavuzu |

## Temel Özellikler

- **Kullanıcı yönetimi:** kayıt, giriş, şifre sıfırlama, rol bazlı yetkilendirme
- **Öğrenme modülleri:** modül ve ders içerikleri
- **Prompt alıştırmaları:** ölçüt bazlı otomatik değerlendirme ve gerekçeli geri bildirim
- **İlerleme ve ödül sistemi:** puan, rozet, deneme geçmişi
- **Prompt kütüphanesi:** arama, kategori, paylaşma, puanlama, kopyalama
- **Eğitmen ve yönetim panelleri**
- **KVKK desteği:** aydınlatma metni, açık rıza, hesap ve veri silme
- **Duyarlı ve erişilebilir web arayüzü**

## Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| Ön yüz | TypeScript, React, Vite, Tailwind CSS |
| Arka yüz | Python 3.12, FastAPI, SQLAlchemy, Alembic, Pydantic |
| Veritabanı | PostgreSQL |
| Kimlik doğrulama | JWT, bcrypt, OAuth2 password flow |
| Yapay zekâ servisi | Harici LLM API (REST) |
| Test | pytest, Vitest, React Testing Library, Playwright |
| Dağıtım | Docker, Docker Compose, Nginx |
| Sürüm kontrolü ve CI/CD | Git, GitHub, GitHub Actions |
| Tasarım | Figma |
| Görev takibi | GitHub Projects (Kanban) |

## Depo Yapısı

```
promptlab_TR/
├── backend/     # FastAPI uygulaması (geliştirme sürecinde eklenecek)
├── frontend/    # React uygulaması (geliştirme sürecinde eklenecek)
├── docs/        # Proje raporu ve Gantt şeması
├── .gitignore
└── README.md
```

## Geliştirme Süreci

Proje 14 haftalık takvimde, iteratif (çevik) yaklaşımla yürütülmektedir. Görevler ve haftalık plan için `docs/promptlab_TR_Proje_Raporu.docx` dosyasındaki 14. bölüme ve `docs/gantt.png` şemasına bakınız.

Çalışma kuralları:
- Her üye kendi GitHub hesabıyla, kendi dalında (branch) çalışır.
- Değişiklikler Pull Request ile `main` dalına alınır ve karşılıklı incelenir.
- Commit mesajları kısa ve anlaşılır yazılır (ör. `feat: kayıt ekranı eklendi`).
- Görevler GitHub Projects panosundan takip edilir.

## Durum

Proje geliştirme süreci başlatılmıştır (2. Aşama). Proje tamamlanmış değildir; çalışmalar düzenli olarak bu depoya aktarılmaktadır.
