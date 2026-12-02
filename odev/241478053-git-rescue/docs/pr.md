# YZM301 · 241478053 · Git Acil Servisi (Yol B)

**Öğrenci** · emin han çağlar, 241478053 · bireysel teslim

Bu PR, Türkçe Git kurtarma sorularını kısa eğitim videolarına yönlendiren Git Acil Servisi'ni ekler. Yol B kapsamında 12 özgün Türkçe sesli ders, bir sesli güvenli yardım klibi ve iki saniyelik ayrı bir bekleme döngüsü hazırlandı. Derslerde WebVTT altyazıları ve transkriptler bulunuyor.

- JEV System One yerel güvenlik ve anahtar kelime kurallarını, gerektiğinde OpenRouter katalog seçimini ve geçerli bir güvenli klibi birleştiriyor. Arayüz seçim gerekçesini, güveni, kategoriyi, ölçülen süreyi ve kaynağı gösteriyor.
- Pytest **92/92** geçti. Chrome masaüstü ve mobil doğrulamasında oynatma, eski isteğin iptali, API hata akışı ve 14 medya dosyası geçti.
- 40 soruluk çevrimdışı Golden Eval'de Top-1 ve kategori **%97,5**, p95 **0,089 ms**, JSON geçerliliği **%100**, geçersiz klip kimliği **%0**. Saldırı ve konu dışı **8/8**, deterministik tekrar **4/4** başarılı.
- Dersin yerel deterministik değerlendirmesi **100/100**. Özgün klipler ve iki model için diferansiyel Eval altyapısı mevcut. Canlı karşılaştırma için OpenRouter anahtarı gerekiyor. Karşılaştırma mantığı iki mock sağlayıcıyla doğrulandı.
- Gerçek uygulamadan 82 saniyelik demo kaydı. [Herkese açık MP4](https://raw.githubusercontent.com/eminhancaglar01/repli-qa/6d634ffc9681f6034b108696805997537c559927/odev/241478053-git-rescue/docs/demo.mp4)
