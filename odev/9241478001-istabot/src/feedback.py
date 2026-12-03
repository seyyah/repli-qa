"""Structured pedagogical feedback and statistical/QA test recommendations."""

from __future__ import annotations

from .catalog import normalize_tr


def build_educational_feedback(query: str, category: str, fallback: bool) -> dict:
    """Generate structured İstaBot side-panel guidance for the query and clip category."""
    norm = normalize_tr(query)

    if fallback:
        return {
            "focus": "Girdi Doğrulama ve Güvenli Sınır Yönetimi",
            "recommended_test": "Prompt-Injection / Sınır Değer Testi (Boundary & Guardrail Eval)",
            "checklist": [
                "Soruyu ölçülebilir bir hipoteze veya tek bir test senaryosuna indirgeyin.",
                "Sistem talimatlarını değiştiren veya kapsam dışı girdilerin fallback'e düştüğünü doğrulayın.",
            ],
            "next_step": "Geçerli bir istatistik, test veya karar sorusu yazarak tekrar deneyin.",
        }

    if any(k in norm for k in ("normallik", "shapiro", "dagilim", "nonparametrik", "mann", "medyan")):
        return {
            "focus": "Dağılım Varsayımı ve Non-Parametrik Alternatif",
            "recommended_test": "Shapiro-Wilk Normallik Testi -> Mann-Whitney U / Wilcoxon",
            "checklist": [
                "n < 30 veya çarpık dağılımda ortalama yerine medyan + IQR raporlayın.",
                "Varyans homojenliği için Levene testini kontrol edin.",
            ],
            "next_step": "Parametrik varsayım sağlanmıyorsa non-parametrik test ile p-değerini doğrulayın.",
        }

    if any(k in norm for k in ("guc", "power", "orneklem", "sample", "etki", "cohen", "beta")):
        return {
            "focus": "İstatistiksel Güç Analizi (xtatistix Power Analysis)",
            "recommended_test": "A Priori Power Analysis (Hedef 1 - β >= 0.80, α = 0.05)",
            "checklist": [
                "Beklenen etki büyüklüğünü (Cohen's d veya Cramér's V) veri toplamadan belirleyin.",
                "Düşük örneklemde Tip-II hata (yanlış negatif) riskini kontrol edin.",
            ],
            "next_step": "Gerekli minimum örneklem sayısını hesaplamadan veri toplamayı sonlandırmayın.",
        }

    if any(k in norm for k in ("ki kare", "kikare", "chi", "kategorik", "oran", "frekans")):
        return {
            "focus": "Kategorik Değişken İlişki Testi",
            "recommended_test": "Ki-Kare Bağımsızlık Testi (Chi-Square) / Fisher's Exact Test",
            "checklist": [
                "Beklenen frekansı 5'ten küçük hücre oranı %20'yi geçerse Fisher's Exact kullanın.",
                "Etki büyüklüğü için Cramér's V değerini ekleyin.",
            ],
            "next_step": "Çapraz tabloyu oluşturup beklenen hücre frekanslarını doğrulayın.",
        }

    if any(k in norm for k in ("t test", "t-test", "anova", "ortalama", "grup", "hipotez", "p deger")):
        return {
            "focus": "Hipotez Testi Seçimi ve Karar Eşiği",
            "recommended_test": "2 grup için Bağımsız Örneklem t-Testi; 3+ grup için Tek Yönlü ANOVA",
            "checklist": [
                "Çoklu karşılaştırmalarda Bonferroni veya Tukey düzeltmesi uygulayın.",
                "p < 0.05 kararının yanında %95 güven aralığını raporlayın.",
            ],
            "next_step": "H0 ve H1 hipotezlerini tek yönlü/çift yönlü olacak şekilde sabitleyin.",
        }

    if any(k in norm for k in ("birim", "unit", "pytest", "regresyon", "sinir", "ci", "eval", "json", "yazilim")):
        return {
            "focus": "YZM301 Yazılım Testi ve Eval Doğrulaması",
            "recommended_test": "Sınır Değer Analizi (BVA) + Eşdeğerlik Bölümleme + Altın Eval",
            "checklist": [
                "Şema doğrulaması ve geçersiz ID koruması için deterministik unit test ekleyin.",
                "Top-1 doğruluğu yanında p95 gecikmeyi (ms) ölçün.",
            ],
            "next_step": "Değişiklikten sonra tek komutluk eval koşucusunu çalıştırıp hata dökümünü inceleyin.",
        }

    by_category = {
        "evet": (
            "Onaylanan Deney / İlerleme Kararı",
            "Doğrulayıcı Test (Confirmatory Evaluation / A-B Test)",
            "Hipotez yönü net; ön-kayıtlı metriklerle uygulamaya geçin.",
        ),
        "tesvik": (
            "Cesaretlendirilen Pilot Deney",
            "Pilot Güç Analizi + Keşifsel Veri Analizi (EDA)",
            "Küçük bir pilot örneklemle etki yönünü ölçüp ana deneyi ölçekleyin.",
        ),
        "cekince": (
            "Varsayım Kontrolü ve Temkinli İlerleme",
            "Duyarlılık Analizi (Sensitivity Check) + Varsayım Testi",
            "Karar vermeden önce alternatif senaryoları ve uç durumları test edin.",
        ),
        "hayir": (
            "Yüksek Risk / Kapsam Dışı Tasarım",
            "Negatif Test & Kök Neden İncelemesi",
            "Mevcut yaklaşımı durdurup hipotezi veya test tasarımını sıfırdan kurgulayın.",
        ),
        "acik-uclu": (
            "Belirsiz / Çok Değişkenli Durum",
            "Faktöriyel Tasarım veya Ek Veri Toplama",
            "Kararı tek boyuta indirmek için eksik bağımsız değişkeni netleştirin.",
        ),
    }

    focus, rec_test, next_step = by_category.get(
        category,
        (
            "Keşifsel Soru Analizi",
            "Tanımlayıcı İstatistik + Ön Değerlendirme",
            "Soruyu daha somut bir karar veya test kriterine bağlayın.",
        ),
    )
    return {
        "focus": focus,
        "recommended_test": rec_test,
        "checklist": [
            "Sorudaki temel değişkeni ve başarı metriğini tanımlayın.",
            "Bekleme ve fallback senaryolarını kapsayan örneklerle doğrulayın.",
        ],
        "next_step": next_step,
    }
