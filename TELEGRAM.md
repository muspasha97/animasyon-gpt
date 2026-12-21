# Kare Atölyesi • Telegram kurulumu

Bu sürüm tek kişilik bir animasyon projesi içindir. Botun sahibi bir sahne seçer, taslağı kontrol eder ve **Yayımla ve üret** düğmesine basar. Worker doğrulanmış sahne kaynağını `telegram-hibrit` dalına ekler. GitHub Actions o sürümü derler, MP4’ü denetler ve Worker üzerinden sahibinin Telegram sohbetine yollar. Bilgisayarın açık kalmasına gerek yoktur.

## 1. Yeni botu oluştur

[BotFather](https://t.me/BotFather) içinde `/newbot` yaz. Bir ad ve sonu `bot` ile biten benzersiz bir kullanıcı adı seç. Yeni token’ı parola yöneticinde sakla. Önceki botun ayarlarını değiştirme. Token’ı sohbetlere, GitHub dosyalarına veya komut satırına yazma.

## 2. GitHub erişimini sınırla

[Yeni fine-grained token](https://github.com/settings/personal-access-tokens/new) oluştur. Resource owner olarak `muspasha97`, **Only select repositories** altında yalnızca `animasyon-gpt` seç. Repository permissions → **Contents → Read and write** yeterli. Otomatik gelen Metadata okuma izni kalabilir. Workflows, Actions ve yönetim izni verme. Bir sona erme tarihi belirle. Erişim anahtarı teknik olarak bu deponun diğer korunmamış dallarına da yazabilir. Kod sadece `telegram-hibrit` dalına yazar. Anahtarın süresi dolunca Cloudflare’daki değerini yenile.

## 3. Yeni Worker’ı yayımla

1. [Cloudflare Workers & Pages](https://dash.cloudflare.com/?to=/:account/workers-and-pages) içinde **Create application → GitHub** seç. GitHub bağlantısına yalnızca bu depoyu aç. Eski Worker’a dokunma.
2. Depoyu `muspasha97/animasyon-gpt`, Worker adını **kare-telegram-hibrit**, Production branch değerini **telegram-hibrit** yap. GitHub’ın varsayılan dalını değiştirme. Root directory depo kökü olsun. Build command boş kalsın. Deploy command olarak `npx wrangler@4 deploy` kullan. Önizleme dallarını kapat. Ücretsiz Workers planında kal.
3. İlk kurulum `main` ile başlayıp başarısız olursa mevcut Worker’ı kullan. **Settings → Builds → Production → Production branch** alanında `telegram-hibrit` seç. **Disable builds** kapalı kalsın. Kaydetme düğmesi görünüyorsa kaydet. **Deployments** sekmesinde en son derlemenin dalını kontrol et. Eski `main` derlemesini yeniden deneme. Bu dala gönderilen bir sonraki uygun değişiklik otomatik derlemeyi başlatır. Başarıyı doğrulamak için yeni kayıtta `telegram-hibrit` ve başarılı dağıtım sonucunu birlikte kontrol et. Alternatif olarak güvenilir bir bilgisayarda bu dalın kökünde `npx wrangler@4 login` ve `npx wrangler@4 deploy` çalıştırabilirsin.
4. Otomatik derleme açıksa **Settings → Build → Build watch paths** altında yalnızca `kopru/*` ve `wrangler.jsonc` yollarını dahil et. Böylece her film kaydında Worker yeniden kurulmaz. Yapılandırma, `STUDIO` adlı SQLite Durable Object’i ve `AI` bağlantısını tanımlar. Standart `workers.dev` adresini açık bırak.
5. Worker’ın **Settings → Variables and Secrets → Add → Secret** alanına aşağıdaki üç değeri ayrı ayrı gir ve **Deploy** seç. Bunlar çalışma zamanı ayarlarıdır. Build secrets alanını boş bırak.

| Ad | Değer |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | BotFather’ın yalnızca yeni bot için verdiği token |
| `KARE_GITHUB_TOKEN` | İkinci adımdaki sınırlı GitHub anahtarı |
| `KURULUM_KODU` | Parola yöneticinle ürettiğin, başka yerde kullanmadığın 24–64 karakterlik rastgele kod |

GitHub Actions Secrets’a bot token’ı ekleme. Bu dal teslim sırasında GitHub’ın verdiği kısa ömürlü OIDC kimliğini kullanır.

## 4. Telegram hesabını eşleştir

Cloudflare’ın verdiği `https://kare-telegram-hibrit.<alt-alanın>.workers.dev` adresini aç. Sadece yeni bot kullanıcı adını ve kurulum kodunu gir. Kurulum sayfası token istemez. Ad uyuşmazsa veya farklı bir webhook varsa işlem durur. Bağlantı başarılıysa ekrandaki özel bağlantıyı 10 dakika içinde kendi Telegram hesabında açıp **Başlat** düğmesine dokun. Bu bağlantıyı paylaşma. Bot diğer kullanıcıların mesajlarını ve grup sohbetlerini yok sayar. İlk eşleştirmeden sonra `KURULUM_KODU` ayarını kaldırıp yeniden yayımlayabilirsin. Bu işlem kurulum formunu devre dışı bırakır, mevcut eşleştirme korunur.

## 5. 3B sohbeti dene

Mevcut botu tekrar eşleştirme. `/durum` yanıtı **3B v3** olmalı. `/kafe` ile 15 saniyelik hazır film taslağını açıp **Yayımla ve üret** seç. Altı müşteri oturur, iki kişi sırayla çay içer ve üç kişi daha girer. Konuşma görsel olarak canlandırılır. Ses kanalında müzik ve ortam efektleri vardır.

| Mesaj | Sonuç |
| --- | --- |
| /kafe | Hazır üç boyutlu kafe animasyonu, model çağrısı yok |
| /test | 5 saniyelik balon filmi, model çağrısı yok |
| /3d 15 sn Kapadokya’da kırmızı balon | Yerleşik Three.js balon sahnesi |
| /3d Gece olsun, kamerayı yaklaştır | Önceki yerleşik planı değiştir |
| /tekrar · /iptal · /sifirla | Son planı aç, taslağı iptal et veya hafızayı sil |
| /arsiv · /film 5 · /kopek | Önceki filmler |
| /klasik 4 sn 12 domino | Blender fizik sahnesi |
| /yeni Gece çamların üzerinde roket | Workers AI ile 2B plan |

3B motor 2–20 saniye, 1280 × 720 ve 24 kare/sn kullanır. Metin taslağı 10 dakika geçerlidir. Hazır planlar yalnız belirtilen sahne ve parametreleri destekler. Video yüklemek yerine konu yaz. Hassas içerik paylaşma.

## 6. Model ve kullanım

- Astra kapalıyken normal metinde balon, vapur, tramvay, otomobil, roket ve kafe örneği gibi hazır planlar kullanılabilir. Eski genel geometrik sahne seçeneği kaldırıldı. Desteklenmeyen konularda bot bilgi verir. Taslağın adını kontrol et.
- **Astra ayrı ücretlidir ve varsayılan olarak kapalıdır.** Ücretsiz kullanım için ayar ekleme. Ücretli erişimi seçersen Cloudflare Worker çalışma zamanı sırrı `OPENAI_API_KEY` ile `ASTRA_ENABLED=yes` gerekir. /durum ayarların varlığını bildirir, API erişimini sınamaz. Düz metin ve `/astra` bir taslak oluşturur. Yeni konu için `/sifirla` kullanabilirsin. Yalnız **Ücretli Astra ile üret** onayından sonra o işin imzalı GitHub isteği OpenAI çağrısını başlatabilir. `/kafe`, `/3d` ve `/test` bu yolu atlar.
- GPT-6.3 Astra için iş başına en çok üç Responses isteği yapılır. Sahneye özel Three.js kodu, altı kare üzerinden denetim ve gerekirse bir düzeltmenin son kontrolü. Derlenemeyen ilk denemede görsel yerine hata türü gider. Çıktı sınırları sırasıyla 14000, 14000, 1200 tokendir. Bunlar parasal bütçe sınırı değildir. Harcama oluşan iş başarısız olabilir. Son denetim reddederse video gönderilmez. Örneklenen kareler tüm hataları yakalayamaz.
- İstek metni ve önizlemeler OpenAI’a gider. Worker son planı 24 saat boyunca tekrar kullanabilir. Silmek için `/sifirla` yaz. Açık Astra iş kaydı yalnız tür, süre ve Worker adresini içerir. Kod kısa ömürlü GitHub Actions ortamında işlenir. Model anahtarı Cloudflare’da kalır. Üretilen kaynak kod ağsız, salt okunur, yetkisiz ve kaynakları sınırlı bir Docker konteynerinde çalışır. Ayrı konteyner aynı sahne verisinden kare üretir. Makinede yalnız sabit boyutlu ham piksel akışı kodlanır.
- `/yeni` için Workers AI günde en çok 12 taslak isteği alır. Devre dışı bırakmak için `WORKERS_AI_OFF=yes` ayarla. Bu sınır diğer hizmetlere uygulanmaz.
- `kopru/sinema` içinde Three.js r161 MIT lisansı, karakter iskeletleri, sahne araçları ve CPU çizicisi bulunur. `tests/test_studio.py` GitHub Actions’ta gerçek Docker ve örnek model yanıtlarıyla kurtarma ve görüntü denetimi akışını sınar. `probe: true` bakım denemeleri GitHub imzası, Worker sürümü, MP4, webhook ve eşleşmiş sohbet erişimini denetler. Telegram’a video göndermez.

## Gizlilik, kullanım ve ücret

- **Depo herkese açık.** Hazır motor için onaylanan sahne tarifi, renkler, nesne seçimleri, zamanlama ve Worker’ın alan adı Git geçmişinde kalır. Hazır sahneler kaynaklardan yeniden üretilebilir. GitHub’a kişisel içerik koyma. Bot sohbet kimliğini, Telegram token’ını, ham metni veya MP4 dosyasını depoya yazmaz. Çalışma kayıtlarında kaynak sahnenin ayrıntıları görünebilir.
- `/yeni` sonrasında yazılan metin planlama için Cloudflare Workers AI’a gider. Üretim onayından önce planlama kotası kullanılır. Hazır motor ve arşiv için yapay zekâ gerekmez. ChatGPT Plus veya OpenAI API anahtarı gerekmez. Cloudflare Free kotaları ve GitHub Actions kullanım şartları geçerlidir.
- Bu akış kendi animasyon yazılımının kaynaklarını sürümlemek, derlemek, test etmek ve sonucunu sahibine iletmek içindir. Genel amaçlı render servisi olarak kullanma. Yoğun üretimi kendi çalıştırıcına taşı. GitHub uygulama kimliğini doğrulayan bölüm `kopru/oidc.mjs`, teslimi yapan bölüm `kopru/yayin.py` içindedir.
- **Fotoğraftan video varsayılan olarak kapalıdır.** Etkinleştirmeden önce [Wan 2.7 fiyatlarını](https://developers.cloudflare.com/ai/models/alibaba/wan-2.7-i2v/) ve hesabının ödeme koşullarını incele. Ücretli deneme istersen erişimi olan bir Cloudflare hesabında `WAN_ENABLED` değerini `yes` yap. Kullanım hakkın olan bir çizimi Telegram’da fotoğraf olarak gönder, açıklamaya hareketi yaz. Ücretli düğmeye dokunursan Telegram’daki fotoğraf 10 dakikaya kadar gizli bir URL üzerinden Cloudflare ve Alibaba’ya iletilir. Bu mod GitHub’ı atlar. 5 sn, 720p için 19 Aralık 2026 liste bedeli yaklaşık 0,50 ABD doları. Model sonucunu veya ücreti garanti etmez. Üretim yarıda kalsa bile ücret oluşabilir. Erişimi kapatmak için değişkeni kaldır.
- GitHub Actions’ın `kontrol` işi yazılımı, örnek çizimi ve Worker paketini doğrular. `yayin` işi yalnızca gerçek film kaydında çalışır. İlk canlı denemede bot eşleşmesini, gönderilen denetim bağlantısını ve son MP4’ü ayrıca kontrol et. Kesintide otomatik ücretli tekrar yapılmaz.
- Bot token’ı açığa çıkarsa BotFather’da iptal edip yenile ve Worker gizli ayarını güncelle. Aynı kullanıcı adıyla kurulumu tekrarla. Botu kapatmak için ilgili Worker’ı durdur veya yeni botun token’ını iptal et.

[Cloudflare kurulum belgeleri](https://developers.cloudflare.com/workers/ci-cd/builds/) · [Gizli ayarlar](https://developers.cloudflare.com/workers/configuration/secrets/) · [Workers AI kotası](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [GitHub Actions koşulları](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#3-actions)
