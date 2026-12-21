# Faz 8 panolar ve hesap hakları

Öğrenci dersleri başlatabilir. Alıştırmalı ders, tüm alıştırmaların en az
bir gerçek değerlendirmesi alındığında tamamlanır. Alıştırmasız ders
öğrencinin onayıyla tamamlanır. Modül yüzdesi tamamlanmış derslerin
oranıdır. Toplam puan, her alıştırmanın en iyi gerçek puanından oluşur.
Rozetler tanımlı puan eşikleriyle kazanılır. Demo sonuçları ilerleme ve
puan üretmez. Profilde son 50 değerlendirme görüntülenir.

Eğitmen raporu alıştırma başına anonim toplu veri sunar. Rapor hem
deneme yapan hem derse katılan öğrenci sayısı en az beş olduğunda çıkar.
Öğretmen denemeleri ve örnek sonuçlar dahil edilmez. Yönetici rolleri ve
aktif hesapları yönetebilir, günlük deneme ve YZ kullanımını görebilir.

Veri indirme yalnızca oturum sahibine açıktır. İndirme dosyasında şifre
özeti, erişim/yenileme/sıfırlama belirteci veya başka kullanıcı verisi yoktur.
Kullanıcı hesap bilgilerini mevcut şifresiyle güncelleyebilir.
Hesap silme talebi erişimi hemen kapatır. Arka plan görevi talebi UTC
zamanında 30 gün dolduğunda işler, durduysa ilk açılışta gecikenleri alır.
Rapor şemasına eklenen `silme_zamani` bu son tarihi tutar. Yayındaki
paylaşımların hesap bağlantısı anonimleştirilir, diğer kişisel kayıtlar
veritabanı ilişkileriyle temizlenir. Saklama ve yedek süreci dağıtım
planıyla birlikte işletilmelidir.
