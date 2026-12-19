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

## 5. İlk filmi dene

`/kopek` yaz. Taslakta **Yayımla ve üret** seçeneğine dokununca 7 saniyelik Çiçekçinin Çırağı hazırlanır. GitHub kontrol bağlantısı gelir. Sonuç sesli MP4 olarak aynı sohbete gönderilir.

| Komut veya mesaj | İşlev |
| --- | --- |
| `/arsiv`, ardından `/film 5` | 11 arşiv filmi ve bir kıyı örneği arasından Fener’i seçer. |
| `3 sn gün batımında kırmızı tramvay` | Yerleşik sahne motorunu kullanır. Birden çok çekimi alt alta yaz. |
| `3 sn 8 domino` | Blender ile fizik simülasyonu yapar. Bu iş daha uzun sürebilir. |
| `/yeni Gece ormanda çamların üzerinden bir roket yükselsin` | Fikri Workers AI ile sınırlı bir 2B çizim planına çevirir. Taslağı incele. |
| `/iptal` | Onaylanmamış taslağı siler. Yayımlanmış sahneyi geri çekmez. |
| `/durum` | Son üretimin durumunu veya GitHub denetim bağlantısını gösterir. |

Yerleşik sahneler 1–4 çekim, çekim başına 2–12 sn ve toplam en fazla 24 sn destekler. Domino 8–32 taşla çalışır. `/yeni` 2–12 saniye içinde hareket eden şekiller, ağaç, roket, su, yelkenli ve kuş gibi sınırlı çizimlerden oluşur. Her hayal edilen karakteri üretemez. Modelden gelen komutlar veya Python kodu çalıştırılmaz. Sahne kaynakları `sahneler/telegram/` içinde tutulur. Aynı anda bir üretim kabul edilir. Taslaklar 10 dakika geçerlidir.

## Gizlilik, kullanım ve ücret

- **Depo herkese açık.** Onaylanan sahne tarifi, renkler, nesne seçimleri, zamanlama ve Worker’ın alan adı Git geçmişinde kalır. Kaynaklardan video yeniden üretilebilir. GitHub’a kişisel içerik koyma. Bot sohbet kimliğini, Telegram token’ını, ham metni veya MP4 dosyasını depoya yazmaz. Çalışma kayıtlarında kaynak sahnenin ayrıntıları görünebilir.
- `/yeni` sonrasında yazılan metin planlama için Cloudflare Workers AI’a gider. Üretim onayından önce planlama kotası kullanılır. Hazır motor ve arşiv için yapay zekâ gerekmez. ChatGPT Plus veya OpenAI API anahtarı gerekmez. Cloudflare Free kotaları ve GitHub Actions kullanım şartları geçerlidir.
- Bu akış kendi animasyon yazılımının kaynaklarını sürümlemek, derlemek, test etmek ve sonucunu sahibine iletmek içindir. Genel amaçlı render servisi olarak kullanma. Yoğun üretimi kendi çalıştırıcına taşı. GitHub uygulama kimliğini doğrulayan bölüm `kopru/oidc.mjs`, teslimi yapan bölüm `kopru/yayin.py` içindedir.
- **Fotoğraftan video varsayılan olarak kapalıdır.** Etkinleştirmeden önce [Wan 2.7 fiyatlarını](https://developers.cloudflare.com/ai/models/alibaba/wan-2.7-i2v/) ve hesabının ödeme koşullarını incele. Ücretli deneme istersen erişimi olan bir Cloudflare hesabında `WAN_ENABLED` değerini `yes` yap. Kullanım hakkın olan bir çizimi Telegram’da fotoğraf olarak gönder, açıklamaya hareketi yaz. Ücretli düğmeye dokunursan Telegram’daki fotoğraf 10 dakikaya kadar gizli bir URL üzerinden Cloudflare ve Alibaba’ya iletilir. Bu mod GitHub’ı atlar. 5 sn, 720p için 19 Aralık 2026 liste bedeli yaklaşık 0,50 ABD doları. Model sonucunu veya ücreti garanti etmez. Üretim yarıda kalsa bile ücret oluşabilir. Erişimi kapatmak için değişkeni kaldır.
- GitHub Actions’ın `kontrol` işi yazılımı, örnek çizimi ve Worker paketini doğrular. `yayin` işi yalnızca gerçek film kaydında çalışır. İlk canlı denemede bot eşleşmesini, gönderilen denetim bağlantısını ve son MP4’ü ayrıca kontrol et. Kesintide otomatik ücretli tekrar yapılmaz.
- Bot token’ı açığa çıkarsa BotFather’da iptal edip yenile ve Worker gizli ayarını güncelle. Aynı kullanıcı adıyla kurulumu tekrarla. Botu kapatmak için ilgili Worker’ı durdur veya yeni botun token’ını iptal et.

[Cloudflare kurulum belgeleri](https://developers.cloudflare.com/workers/ci-cd/builds/) · [Gizli ayarlar](https://developers.cloudflare.com/workers/configuration/secrets/) · [Workers AI kotası](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [GitHub Actions koşulları](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#3-actions)
