# Faz 6 yapay zekâ geri bildirimi

Günlük sınır alıştırma ve kullanıcı başına 5 başarılı denemedir. Gün UTC
gece yarısında yenilenir. Dakika sınırı kullanıcı başına 10 değerlendirme
isteğidir. Başarısız sağlayıcı yanıtı günlük haktan düşmez. Kota kontrolü
ve yazım kullanıcı satır kilidiyle eşzamanlı istekler arasında korunur.

Rapor şemasına eklenen `yz_istekleri` dakika kotası ve günlük servis
kullanımı için zaman ve varsa toplam belirteç sayısını tutar.
Denemede maskelenmiş prompt ve doğrulanmış geri bildirim saklanır.
İtiraz, denemeye bağlı zaman damgasıyla kaydedilir. Yalnızca deneme
sahibi itiraz edebilir.

Varsayılan sağlayıcı kapalıdır. Geliştirme/test ortamında `demo`
kullanılabilir. OpenAI kullanıldığında bağlantı sabit HTTPS adresinedir.
Bir geçici ağ hatasından sonra en fazla bir kez aynı model veya
belirtilmiş yedek model denenir. Geçersiz çıktı güvenli hata verir.
Kullanıcı metni, görev ve ölçütler ayrı kullanıcı mesajında veri olarak
iletilir. T.C. kimlik, telefon, e-posta ve IBAN kalıpları gönderimden
önce maskelenir. Kişisel veri içermeyen kurgusal promptlar kullanın.

Üretimde demo sağlayıcı devre dışıdır. Demo denemeleri örnek olarak
işaretlenir. Gerçek sağlayıcı testlerinde ağ çağrısı yerine sahte taşıyıcı
kullanılır. Gerçek servis anahtarı yalnızca sunucu ortamında tanımlanır.
