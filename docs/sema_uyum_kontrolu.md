# Şema uyum kontrolü (Faz 2)

Kaynak: `docs/veritabani_semasi.md` (Bölüm 11–12, Tablo 15–27) ve rapordaki Şekil 8 ER diyagramı. Diyagramdaki yabancı anahtarlar Tablo 27 ile aynıdır. Modeller (`backend/app/models/tables.py`) ve ilk Alembic migration bu listeye göre kuruldu.

## Tablolar

12 tablo, şemadaki adlar ve sütunlarla aynıdır: `roller`, `kullanicilar`, `moduller`, `dersler`, `alistirmalar`, `denemeler`, `ilerlemeler`, `kategoriler`, `promptlar`, `degerlendirmeler`, `rozetler`, `kullanici_rozetleri`.

- `SERIAL` / `BIGSERIAL` kimlik sütunları PostgreSQL sequence kullanır. `deneme_id` `BIGINT` kimliktir.
- `TIMESTAMP` sütunları saat dilimsizdir. Varsayılan `TIMEZONE('utc', CURRENT_TIMESTAMP)` ile UTC yazılır.
- `alistirmalar.kriterler` PostgreSQL `JSONB` dir.
- `NOT NULL` yalnızca şemada `NOT NULL` yazan sütunlardadır. `kullanicilar` tablosuna şemada olmayan kişisel veri sütunu eklenmedi. Parola alanı yalnızca `sifre_hash`.

## Silme kuralları (Tablo 27)

| Ana tablo | Bağlı tablo | Yabancı anahtar | Silme |
|---|---|---|---|
| roller | kullanicilar | rol_id | RESTRICT |
| moduller | dersler | modul_id | CASCADE |
| dersler | alistirmalar | ders_id | CASCADE |
| dersler | ilerlemeler | ders_id | CASCADE |
| kullanicilar | ilerlemeler | kullanici_id | CASCADE |
| kullanicilar | denemeler | kullanici_id | CASCADE |
| alistirmalar | denemeler | alistirma_id | RESTRICT |
| kullanicilar | promptlar | kullanici_id | SET NULL |
| kategoriler | promptlar | kategori_id | RESTRICT |
| promptlar | degerlendirmeler | prompt_id | CASCADE |
| kullanicilar | degerlendirmeler | kullanici_id | CASCADE |
| kullanicilar | kullanici_rozetleri | kullanici_id | CASCADE |
| rozetler | kullanici_rozetleri | rozet_id | CASCADE |

`UNIQUE (kullanici_id, ders_id)` ve `UNIQUE (prompt_id, kullanici_id)` şemadaki gibidir. Sık süzülen yabancı anahtarlar, `moduller.yayinda_mi` ve `promptlar.durum` indekslidir. Birincil anahtar ve `UNIQUE` sütunlar PostgreSQL tarafından zaten indekslenir.
