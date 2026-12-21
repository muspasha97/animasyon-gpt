# Kare Atölyesi

**Telegram 3B v3** · Önce `/kafe` ile dokuz karakterli 15 saniyelik hazır filmi dene. `/durum` bağlantı ayarını gösterir. Serbest metinden sahne kodu ve görsel denetim için ayrı, ücretli Astra erişimi gerekir. [Çalışma şekli ve testler](TELEGRAM.md#5-3b-sohbeti-dene)

**[Telegram botunu kur ve ilk filmi üret](TELEGRAM.md)** · Bu dalda Cloudflare bağlantısı ve GitHub Actions ile MP4 üretimi var. Botu eşleştirdikten sonra `/kopek` yaz. Aşağıdaki tarayıcı stüdyosu ayrıca kullanılabilir.

Türkçe kısa sahneler ve 11 eski filmin yeniden çizilmiş sürümleri. Kendi bilgisayarına Python, model veya Blender kurman gerekmez.

**[Tarayıcıda stüdyoyu aç](https://github.com/codespaces/new?repo=1500045767)　·　[Senaryo testi](https://github.com/muspasha97/animasyon-gpt/actions/workflows/prova.yml)　·　[3B fizik testi](https://github.com/muspasha97/animasyon-gpt/actions/workflows/test.yml)**

![On bir arşiv filminden hareketli kesitler](examples/sahneler.webp)

*11 filmden 2,5 saniyelik sessiz kesitler. Sesli tam sürümler için stüdyoda Kaynak listesinden bir film seç.*

## Bir video dene

1. [Codespaces](https://github.com/codespaces/new?repo=1500045767) sayfasında **main** dalını ve 2 çekirdekli makineyi seç. **Create codespace** ile başlat. İlk kurulum birkaç dakika sürebilir. Daha önce açtıysan en güncel sürümü almak için güncel main üzerinden başlat.
2. Hazır olduğunda **Kare Atölyesi** açılır. Otomatik açılmazsa **Ports → 8080 → Open in Browser** yolunu kullan. Port görünürlüğünü **Private** tut. Port hiç görünmezse Codespaces terminalinde `/usr/bin/python3 izle.py` çalıştır.
3. **Kaynak → Kendi senaryom** altında her satıra bir çekim yaz. Arşivdeki filmleri aynı listeden seçebilirsin. **Video üret** düğmesine bas. Tamamlandığında oynatıcıda izle. Bir sonraki film öncekinin yerini alır.
4. İşin bittiğinde [Codespaces ekranında](https://github.com/codespaces) ortamı durdur. Depolama kullanımı, ortamı silene kadar sürebilir. Kaydetmek istediğin değişiklikleri silmeden önce koru.

Codespaces kullanım kotası sınırlıdır. Başlatmadan önce [hesap kullanımını ve bütçeni](https://github.com/settings/billing) kontrol et. Ücretli aşımı açma. Bu açık depoda Actions girdileri ve test çıktıları başkalarına görünebilir. Hassas içerik girme. Stüdyoda yazılan metin repoya otomatik gönderilmez.

### Örnek

```text
3 saniye sabah kırmızı tramvay sahilden geçsin.
4 saniye gün batımında vapur ile sarı balon görünsün.
3 saniye yağmurlu gece mavi araba sola gitsin.
```

- Tramvay, araba, vapur, yelkenli ve balon için renk, yön, hızlı/yavaş, gündüz, gece, gün batımı, yağmur ve yaklaşma işaretleri tanınır.
- Zıplayan top için yerçekimi ve çarpışma sonrası enerji kaybı hesaplanır. Domino için Blender Bullet kullanılır. Top ve domino için ayrı satırlar kullan. Örnek olarak “4 sn 12 domino sırayla devrilsin” yaz.
- 1–4 çekim yaz. Her biri 2–12 saniye, toplam en fazla 24 saniye olabilir. Sayıları rakamla yaz. Süre verilmezse 4 saniye kullanılır.
- Metin yorumlayıcı tanıdığı nesne ve özellikleri çizimlere dönüştürür. Her fiili veya karakteri anlamaz. Tanımadığı nesneler için serbest video modeli yoktur. Arşivdeki özel filmler ayrıca kodlanmıştır. Deneysel Wan ve Ollama bağlantıları bu ekran ve iş akışlarında çalıştırılmaz.

## Arşiv

[Önceki projedeki senaryolardan](https://github.com/muspasha97/animasyonlar-m-deneme/tree/ae16cd0e140003928e3dec754a1e3b0e586dbea1/filmler) uyarlanmış 2B yorumlar. Asıl metinlerdeki süre ve kare hızları korundu. Karakter, dekor, ses ve kamera hareketleri yeniden yorumlandı. Kupa gecesi sahnesi kurmacadır ve oyuncular anonim çizimlerdir.

| Film | Süre | FPS |
| --- | ---: | ---: |
| Kızıl Yol | 18 sn | 30 |
| Gölün Sabahı | 14 sn | 24 |
| Ormanın Kalbindeki Sandık | 14 sn | 24 |
| Dolmabahçe’de Kupa Gecesi | 18 sn | 24 |
| Fener | 8 sn | 24 |
| Son Pencere | 20 sn | 30 |
| Işığa Doğru | 15 sn | 24 |
| İyi Uykular | 13,5 sn | 24 |
| Karlı Dağlar | 15 sn | 24 |
| Manzara Penceresi | 18 sn | 24 |
| Sonbahar Parkı | 18 sn | 24 |

Kıyıdaki kırmızı tramvay için ayrıca 8 saniyelik **Sabah Seferi** örneği var.

## Yazılım testleri

- [Senaryo testi](https://github.com/muspasha97/animasyon-gpt/actions/workflows/prova.yml) → **Run workflow** → **metin** seç. Birden fazla çekimi `|` ile ayır veya arşiv film kimliği seç. GitHub Actions testte MP4 ve kontrol raporunu iki gün tutar. İş akışı veya arşiv çizim kodu main üzerinde değişince arşiv filmleri de süre, kare ve ses kontrolünden geçer.
- [Fizik ve kamera testi](https://github.com/muspasha97/animasyon-gpt/actions/workflows/test.yml) → **Run workflow** ile 8, 20 veya 32 taşı dene. Son seçenek yalnızca simülasyonu doğrular. Summary içinde sonuçlara bak. Motor, panel, test dosyaları veya iş akışı değişince 8 taşlı test çalışır.
- Otomatik işler yazılım doğrulaması içindir. Geliştirme önizlemesi için Codespaces kullan. Telegram iş akışının ayarları [ayrı kılavuzda](TELEGRAM.md).
