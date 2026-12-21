type KvkkNoticeProps = {
  showGuardian: boolean;
};

export function KvkkNotice({ showGuardian }: KvkkNoticeProps) {
  return (
    <div className="mb-6 grid gap-4">
      <p className="m-0 rounded-md border border-neutral-600 bg-neutral-100 px-4 py-3 text-neutral-900" role="note">
        Taslak metinlerdir. Yayına çıkmadan hukuk danışmanlığı gerekir.
      </p>

      <section className="rounded-md border border-neutral-600 p-4" aria-labelledby="aydinlatma-baslik">
        <h2 id="aydinlatma-baslik" className="text-xl text-primary-700">
          Aydınlatma metni
        </h2>
        <p className="text-sm text-neutral-700">Sürüm: v1 · 20 Aralık 2026</p>
        <div className="max-h-56 overflow-auto pr-1" tabIndex={0}>
          <p>
            Bu metin, 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) m. 10 uyarınca sizi
            bilgilendirmek içindir. Aydınlatma, açık rızadan ayrıdır. Aydınlatma metnini okumanız,
            açık rıza verdiğiniz anlamına gelmez.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Veri sorumlusu</h3>
          <p>
            Veri sorumlusu henüz kesinleşmemiştir. Yayına çıkmadan önce unvan, adres, e-posta,
            başvuru adresi ve VERBİS durumu doldurulur. Gerçek kullanıcılara açılmadan önce hukuk
            danışmanlığı alınır.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Hangi veriler işlenir?</h3>
          <p>
            Yalnızca hizmet için gerekli veriler toplanır. T.C. kimlik numarası, telefon, adres ve
            tam doğum tarihi istenmez ve saklanmaz.
          </p>
          <ul className="mt-2 list-disc pl-5">
            <li>Ad-soyad: hesabınızı tanımak ve size hitap etmek</li>
            <li>E-posta: kayıt, giriş ve şifre sıfırlama</li>
            <li>Doğum yılı: 18 yaş kontrolü ve veli/vasi onayı akışı</li>
            <li>Kullanım ve ilerleme kayıtları: ders durumu, deneme geçmişi, puan ve rozet</li>
            <li>Yazdığınız promptlar: alıştırma değerlendirmesi; paylaşırsanız kütüphane</li>
          </ul>
          <p>
            Şifreniz düz metin olarak saklanmaz. Sistemde yalnızca özeti tutulur. 18 yaşından küçük
            kullanıcılardan ek kişisel veri toplanmaz. Veli veya vasinin adı, kimlik numarası ya da
            telefonu istenmez.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Veriler hangi amaçla işlenir?</h3>
          <ul className="mt-2 list-disc pl-5">
            <li>Hesap açmak, giriş yapmak ve şifreyi sıfırlamak</li>
            <li>Ders, alıştırma, ilerleme, puan ve rozet hizmetini sunmak</li>
            <li>Yazdığınız promptu ölçütlere göre değerlendirip gerekçeli geri bildirim vermek</li>
            <li>Hesap güvenliğini sağlamak</li>
            <li>Paylaştığınız promptları moderasyondan geçirmek</li>
            <li>KVKK kapsamındaki haklarınızı yerine getirmek</li>
            <li>Eğitmenlere yalnızca anonim ve toplu rapor göstermek</li>
          </ul>
          <p>Verileriniz reklam veya satış amacıyla kullanılmaz.</p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Hukuki sebep</h3>
          <p>
            Bu bölüm taslaktır. Öngörülen dayanaklar: sözleşmenin kurulması ve ifası, meşru menfaat,
            açık rıza gereken hâller ve yurt dışına aktarım. Kesin hukuki sebepler hukuk
            danışmanlığıyla netleşir.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Yapay zekâ servisi ve yurt dışına aktarım</h3>
          <p>
            Alıştırma geri bildirimi için harici bir yapay zekâ servisi kullanılabilir. Bu servisin
            sunucuları yurt dışında olabilir. Prompt metniniz servise gitmeden önce kişisel veri
            maskelemesi uygulanır. T.C. kimlik numarası, telefon, e-posta ve IBAN kalıpları gizlenir.
            Yapay zekâ çağrıları yalnızca sunucu tarafından yapılır. Geri bildirim yapay zekâ
            tarafından üretilir; kesin hüküm değildir.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Veriler kimlere aktarılabilir?</h3>
          <p>
            Barındırma ve veritabanı hizmeti, yapay zekâ servisi (yalnızca maskelenmiş prompt metni)
            ve kanunen yetkili kamu kurumları. Eğitmenler adınızı, e-postanızı veya tek başınıza sizi
            tanımlayan kayıtları görmez.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Saklama ve silme</h3>
          <p>
            Hesabınız açık olduğu sürece veriler eğitim hizmeti için saklanır. Hesabınızı
            sildiğinizde kişisel verileriniz 30 gün içinde silinir veya anonimleştirilir. Yedeklerde
            kişisel veri bulunabilir; saklama süresi 7 gündür. Hesap silme ve veri indirme işlemlerine
            profilinizdeki Verilerim ve hesabım sayfasından erişebilirsiniz.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">KVKK m. 11 kapsamındaki haklarınız</h3>
          <p>
            Verilerinizin işlenip işlenmediğini öğrenme, bilgi talep etme, düzeltme, silme, aktarılan
            üçüncü kişileri bilme, otomatik analize itiraz ve zararın giderilmesini isteme
            haklarınız vardır. Ayrıca hesabınızdaki verileri görüntüleyebilir, düzeltebilir,
            indirebilir ve hesabınızı silebilirsiniz.
          </p>

          <h3 className="mb-1 mt-4 text-base text-neutral-900">Başvuru yolu</h3>
          <p>
            Haklarınızı kullanmak için veri sorumlusuna başvurabilirsiniz. Başvuru yeri yayından
            önce doldurulur. Başvurular en geç 30 gün içinde sonuçlandırılır. Kayıt sırasında bu
            metnin sürümü ve onay zamanı sunucuda kaydedilir.
          </p>
        </div>
      </section>

      <section className="rounded-md border border-neutral-600 p-4" aria-labelledby="acik-riza-baslik">
        <h2 id="acik-riza-baslik" className="text-xl text-primary-700">
          Açık rıza metni
        </h2>
        <p className="text-sm text-neutral-700">Sürüm: v1 · Bu metin aydınlatmadan ayrıdır.</p>
        <div className="max-h-56 overflow-auto pr-1" tabIndex={0}>
          <p>
            Açık rıza, kanunun rıza istediği belirli bir işlem için özgür iradeyle verilen ayrı bir
            onaydır. Bu metni okumak tek başına rıza vermek değildir. Kayıt formundaki aydınlatma,
            açık rıza yerine geçmez. Açık rıza kutusu önceden işaretli olmaz.
          </p>
          <h3 className="mb-1 mt-4 text-base text-neutral-900">Rıza istenen konu</h3>
          <p>
            Alıştırma geri bildirimi için, yazdığınız prompt metninin kişisel veri kalıpları
            maskelendikten sonra yurt dışında bulunabilecek bir yapay zekâ servisine gönderilmesi.
          </p>
          <ul className="mt-2 list-disc pl-5">
            <li>Yapay zekâ servisinin sunucuları yurt dışında olabilir (KVKK m. 9).</li>
            <li>
              Prompt, servise gitmeden önce maskelenir. T.C. kimlik numarası, telefon, e-posta ve
              IBAN kalıpları gizlenir.
            </li>
            <li>
              Maskeleme, promptun içine yazdığınız her türlü özel bilgiyi yakalayamayabilir.
              Promptunuza kimlik, iletişim veya başkasına ait özel bilgi yazmayın.
            </li>
            <li>Gönderilen metin, alıştırma puanı ve gerekçeli geri bildirim üretmek içindir.</li>
            <li>Geri bildirim yapay zekâ tarafından üretilir; kesin hüküm değildir.</li>
          </ul>
          <p>
            Kutuyu işaretlerseniz şu beyanı vermiş olursunuz: Aydınlatma metnini okudum. Alıştırma
            geri bildirimi için, yazdığım prompt metninin kişisel veri kalıpları maskelendikten
            sonra yurt dışında bulunabilecek yapay zekâ servisine gönderilmesine, KVKK kapsamında
            açık rıza veriyorum. Bu rızayı dilediğim zaman geri alabileceğimi biliyorum.
          </p>
          <p>
            Rıza zamanı ve metin sürümü kaydedilir. Rızanızı daha sonra geri alabilirsiniz. 18
            yaşından küçükseniz bu rıza akışı, veli/vasi beyanı ile birlikte yürütülür. Sizden ek
            kişisel veri istenmez.
          </p>
        </div>
      </section>

      {showGuardian ? (
        <section className="rounded-md border border-neutral-600 p-4" aria-labelledby="veli-onayi-baslik">
          <h2 id="veli-onayi-baslik" className="text-xl text-primary-700">
            Veli / vasi onay beyanı
          </h2>
          <p className="text-sm text-neutral-700">Sürüm: v1 · 18 yaşından küçük kayıt için</p>
          <div className="max-h-56 overflow-auto pr-1" tabIndex={0}>
            <p>
              Kayıt sırasında tam doğum tarihi istenmez. Yalnızca doğum yılı alınır. İçinde
              bulunulan yıldan doğum yılı çıkarıldığında 18 yaşından küçük görünen kullanıcılar bu
              akışa girer. Doğum yılı tek başına kesin yaş vermez.
            </p>
            <p>
              Veli veya vasi onayı şu anda yalnızca kullanıcının işaretlediği bir beyandır. Sistem,
              velinin kimliğini, velayet ilişkisini veya onayın gerçekten veli tarafından
              verildiğini doğrulamaz. Veliye ayrı e-posta, SMS veya kimlik kontrolü gönderilmez.
              Veli adı, T.C. kimlik numarası, telefon veya adres istenmez. 18 yaşından küçük
              kullanıcıdan ek kişisel veri toplanmaz.
            </p>
            <p>
              Beyan: 18 yaşından küçüğüm. Bu platforma kaydolmam ve kişisel verilerimin aydınlatma
              metninde anlatıldığı şekilde işlenmesi için veli veya vasimin onayını aldığımı beyan
              ederim. Bu beyanın şu an sistem tarafından ayrıca doğrulanmadığını biliyorum.
            </p>
            <p>
              18 yaşından küçük kullanıcı için de yalnızca ad-soyad, e-posta, doğum yılı, kullanım
              kayıtları ve yazılan promptlar işlenir. Veliye ait ayrı bir kayıt tutulmaz.
            </p>
          </div>
        </section>
      ) : null}
    </div>
  );
}
