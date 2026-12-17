# Kare Atölyesi · GitHub sürümü

Bilgisayarına program veya model kurmadan fizik ve kamera kodunu test et. Bu sürümde testler Blender Bullet ve Cycles CPU kullanır. Bilgisayara model indirmen veya API anahtarı eklemen gerekmez. İş akışı dosyası main dalında değiştiğinde kısa test otomatik çalışır. Diğer testler elle başlatılır.

## GitHub Actions ile test

[Fizik ve kamera testi](https://github.com/muspasha97/animasyon-gpt/actions/workflows/test.yml) → **Run workflow** bölümünden senaryoyu seç.

| Senaryo | Test |
| --- | --- |
| Kısa test | 8 taş, 2 saniye, sesli 48 kare |
| Karşılaştırma | 20 taş, 8 saniye, sesli 192 kare |
| Fizik kontrolü | 32 taş, görüntü üretmeden devrilme sırası |

Test bitince **Summary** içinde ölçümleri oku. MP4, fizik raporu ve Blender günlüğü geçici test çıktısı olarak 1 gün tutulur. Görüntüsüz kontrolde MP4 yoktur. İş başına zaman sınırı 35 dakikadır. Yalnızca projenin yazılım testleri için kullan.

## Tarayıcıda izle

1. [GitHub Codespaces](https://github.com/codespaces/new?repo=1500045767) üzerinden main dalında geliştirme ortamını aç. 2 çekirdekli ortam yeterli. İlk kurulumun tamamlanmasını bekle.
2. Codespaces içindeki terminalde `python3 izle.py` çalıştır. Bu komut 20 taşlı sahneyi test eder ve videoyu önizlemeye açar.
3. **Ports → 8080 → Open in Browser** seç. Bağlantıyı **Private** tut. Sunucu sadece önizleme sayfasını ve videoyu sunar.
4. Bittiğinde terminalde Ctrl+C yap. Kullanılmayan Codespace'i durdur. Depolama kullanımını sonlandırmak için kaydetmek istediğin değişiklikleri repoya gönderdikten sonra Codespace'i silebilirsin.

[GitHub kullanımını](https://github.com/settings/billing) önceden kontrol et. Ücretsiz kullanım sınırlıdır. Ücretli aşımı etkinleştirme. İlgili ürünlerde bütçe sınırında kullanımı durdurma ayarını kontrol et.

## Neyi ölçer?

[Ortak test senaryosu](examples/ortak.txt) özel hazırlanmış domino sahnesidir. Yerçekimi, sürtünme, temas ve hareket fizik motorunda hesaplanır. Kamera, taşların ilk eğilme zamanlarını takip eder. Ses sentezlenir. Serbest metinden her konuyu filme çevirmez. Projedeki deneysel Wan ve Ollama bağlantıları GitHub testlerinde veya tarayıcı önizlemesinde gerçek modellerle çağrılmaz.

Bulut sürümünün hazırlık ortamında birim testleri, kısa film ve önizleme kontrol edildi. GitHub üzerinde ölçülen süreler çalıştırıldığı makineye göre değişebilir.
