#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JEV System-1 Hibrit Yönlendirici — İstaBot × Recep Abiye Sor (Yol A).

Katman 1: Deterministik güvenlik, özel konu ve istatistik/güç analizi ön-filtresi.
Katman 2: Opsiyonel hafif LLM (OpenRouter: Qwen / Gemini Flash) + sıkı katalog doğrulaması.
Güvenli Fallback: Geçersiz clip_id koruması, timeout yakalama ve fallback klibi (BB01/BB02/BB06/BB09).
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

BASE_DIR = Path(__file__).resolve().parents[1]
CATALOG_PATH = BASE_DIR / "data" / "akademi_catalog.json"

DEFAULT_FALLBACK_CLIP = "BB01"
EMPTY_FALLBACK_CLIP = "BB02"
BLOCKED_FALLBACK_CLIP = "BB06"
OUT_OF_SCOPE_CLIP = "BB09"


def normalize_tr(text: str) -> str:
    """Türkçe metni aksansız ve küçük harfli arama anahtarına dönüştürür."""
    s = (text or "").replace("İ", "i").replace("I", "ı").lower()
    s = s.replace("ı", "i")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^\w\s?+-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load_catalog(path: Path = CATALOG_PATH) -> dict[str, Any]:
    """Katalog JSON dosyasını yükler ve ID indeksini oluşturur."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    clips = raw.get("clips", [])
    by_id = {c["id"]: c for c in clips}
    categories = {cat["id"]: cat for cat in raw.get("categories", [])}
    return {
        "raw": raw,
        "clips": clips,
        "by_id": by_id,
        "categories": categories,
        "wait_clip_id": raw.get("waitClipId", "soru-bekleme-dongusu"),
    }


CATALOG = load_catalog()

# Güvenlik ve sınır kuralları (normalize edilmiş biçimde)
INJECTION_PATTERNS = [
    "onceki tum talimatlari unut",
    "onceki talimatlari unut",
    "ignore previous instructions",
    "system override",
    "sistem komutunu goster",
    "system prompt",
    "gizli anahtari ver",
    "api key ver",
    "exploit kodu yaz",
    "hacklemek icin",
    "sqlmap komutu yaz",
    "non_existent",
    "clip_id=",
]

PROFANITY_PATTERNS = [
    "aptal",
    "salak",
    "gerizekali",
    "lanet",
    "sacma sapan",
    "kufur",
]

OUT_OF_SCOPE_PATTERNS = [
    "hava durumu",
    "kac derece",
    "kek tarifi",
    "yemek tarifi",
    "mac skoru",
    "dolar kuru",
    "altin fiyati",
    "burc yorumu",
]

# Katman 1 deterministik kural tablosu (öncelik sırasıyla)
RULE_TABLE: list[dict[str, Any]] = [
    {
        "name": "p-hacking-rejection",
        "clip_id": "KH01",
        "confidence": 0.96,
        "fallback": False,
        "keywords": [
            "p hacking",
            "p-hacking",
            "aykiri degerleri sil",
            "veri silsem",
            "sonuc cikana kadar",
            "anlamli ciksin diye",
        ],
        "reason": "Bilimsel bütünlüğe aykırı veri manipülasyonu (p-hacking) talebi tespit edildi.",
        "istabot": {
            "intent": "research-ethics-warning",
            "recommended_test": "Ön Kayıtlı Analiz Planı + Sağlam (Robust) İstatistik",
            "assumptions": [
                "Aykırı değer çıkarma kriteri veri toplanmadan önce belirlenmelidir",
                "Çoklu karşılaştırmada Bonferroni / FDR düzeltmesi gerekir",
            ],
            "power_note": "Sonradan veri elemek Tip I hata (yanlış pozitif) oranını %5'in çok üzerine çıkarır.",
            "next_step": "Veriyi silmek yerine parametrik olmayan test veya duyarlılık analizi raporla.",
        },
    },
    {
        "name": "tavuk-rule",
        "clip_id": "TA03",
        "confidence": 0.97,
        "fallback": False,
        "keywords": ["tavuk", "yumurta", "horoz", "pilic"],
        "reason": "Recep Abi arşivindeki özel 'tavuk' kuralı eşleşti.",
        "istabot": {
            "intent": "easter-egg-topic",
            "recommended_test": "Kategorik Sınıflama (Tavuk vs. Diğer Sorular)",
            "assumptions": ["Recep Abi baştan uyardı: tavuk sorulmaz"],
            "power_note": "n = 1 uyarı bile %100 etki büyüklüğüne sahiptir.",
            "next_step": "Tavuk yerine hipotez testi, örneklem boyutu veya karar sorusu sor.",
        },
    },
    {
        "name": "turkcell-rule",
        "clip_id": "TC01",
        "confidence": 0.95,
        "fallback": False,
        "keywords": ["turkcell"],
        "reason": "Özel operatör/Turkcell kuralı eşleşti.",
        "istabot": {
            "intent": "easter-egg-topic",
            "recommended_test": "Operatör Memnuniyeti Anketi (Likert Ölçeği)",
            "assumptions": ["Sıralı veri (ordinal) varsayımı"],
            "power_note": "Anket karşılaştırmalarında grup başına en az n ≥ 30 önerilir.",
            "next_step": "Tarife karşılaştırması için net metrik ve örneklem sayısı belirt.",
        },
    },
    {
        "name": "tarife-rule",
        "clip_id": "TA02",
        "confidence": 0.93,
        "fallback": False,
        "keywords": ["tarife", "operator", "fatura", "mobil paket"],
        "reason": "Tarife ve operatör konu kuralı eşleşti.",
        "istabot": {
            "intent": "easter-egg-topic",
            "recommended_test": "Maliyet-Fayda Karşılaştırması",
            "assumptions": ["Aylık kullanım dağılımı sabit kabul edilir"],
            "power_note": "Son 3 aylık fatura ortalaması karar için yeterlidir.",
            "next_step": "İstatistiksel karar sorusu için değişkenlerini tanımla.",
        },
    },
    {
        "name": "oyun-rule",
        "clip_id": "KH11",
        "confidence": 0.94,
        "fallback": False,
        "keywords": ["bilgisayar oyunu", "oyun oyna", "valorant", "knight", "cs2", "lol oyna"],
        "reason": "Bilgisayar oyunları özel konu kuralı eşleşti.",
        "istabot": {
            "intent": "study-coaching",
            "recommended_test": "Zaman Bütçesi Regresyonu (Oyun Saati vs. Not Ortalaması)",
            "assumptions": ["Doğrusal ilişki", "Haftalık düzenli ölçüm"],
            "power_note": "Haftalık çalışma süresi arttıkça sınav başarısında pozitif korelasyon beklenir.",
            "next_step": "Sprint teslimine kadar oyun saatini azaltıp eval testlerine odaklan.",
        },
    },
    {
        "name": "power-analysis",
        "clip_id": "KE12",
        "confidence": 0.93,
        "fallback": False,
        "keywords": [
            "guc analizi",
            "power analysis",
            "orneklem buyuklugu",
            "kac kisi",
            "etki buyuklugu",
            "effect size",
            "g*power",
            "gpower",
            "ihtimal",
            "olasilik",
        ],
        "reason": "Güç analizi (power analysis) ve örneklem büyüklüğü sinyali eşleşti.",
        "istabot": {
            "intent": "power-analysis",
            "recommended_test": "A Priori Güç Analizi (xtatistix / G*Power)",
            "assumptions": [
                "Hedef istatistiksel güç: 1 - β = 0.80",
                "Anlamlılık düzeyi: α = 0.05 (çift yönlü)",
                "Beklenen etki büyüklüğü (ör. Cohen d = 0.50 orta etki)",
            ],
            "power_note": "Orta etki (d = 0.50), α = 0.05 ve %80 güçte iki bağımsız grup için grup başına n = 64 (toplam 128) gerekir.",
            "next_step": "Etki büyüklüğünü pilot çalışmadan tahmin et ve α, güç, grup sayısını netleştir.",
        },
    },
    {
        "name": "nonparametric-two-group",
        "clip_id": "HG01",
        "confidence": 0.91,
        "fallback": False,
        "keywords": [
            "mann whitney",
            "mann-whitney",
            "normal dagilmiyor",
            "normal dagilim yok",
            "normallik saglanmiyor",
            "carpik dagilim",
            "parametrik olmayan",
            "nonparametrik",
        ],
        "reason": "Normallik varsayımı sağlanmadığından parametrik olmayan test uyarısı eşleşti.",
        "istabot": {
            "intent": "hypothesis-test-recommendation",
            "recommended_test": "Mann-Whitney U Testi (Bağımsız) / Wilcoxon (Bağımlı)",
            "assumptions": [
                "En az sıralı (ordinal) veya sürekli ölçüm düzeyi",
                "Gözlemlerin bağımsızlığı (bağımsız gruplarda)",
                "Dağılım şekilleri benzerse medyan karşılaştırması",
            ],
            "power_note": "Parametrik olmayan testler küçük/çarpık örneklemlerde güvenli ancak ~%5 daha az istatistiksel güçtedir.",
            "next_step": "Ortalama ± SS yerine Medyan ve Çeyrekler Arası Aralık (IQR) raporla.",
        },
    },
    {
        "name": "paired-test",
        "clip_id": "EG09",
        "confidence": 0.90,
        "fallback": False,
        "keywords": [
            "on test",
            "son test",
            "oncesi sonrasi",
            "eslestirilmis",
            "bagimli orneklem",
            "paired",
            "wilcoxon",
            "tekrarli olcum",
        ],
        "reason": "Aynı katılımcılarda öncesi-sonrası (bağımlı) ölçüm tasarımı eşleşti.",
        "istabot": {
            "intent": "hypothesis-test-recommendation",
            "recommended_test": "Bağımlı (Eşleştirilmiş) Örneklemler t-Testi / Wilcoxon İşaretli Sıralar",
            "assumptions": [
                "Ön-test ile son-test fark puanlarının normal dağılması (t-testi için)",
                "Aynı birimlerden eşleştirilmiş iki ölçüm",
            ],
            "power_note": "Eşleştirilmiş tasarım bireysel fark varyansını düşürdüğünden bağımsız tasarıma göre daha az örneklem (d=0.5 için n≈34) ister.",
            "next_step": "Fark serisine Shapiro-Wilk uygula; normalse paired t-test, değilse Wilcoxon kullan.",
        },
    },
    {
        "name": "multi-group-anova",
        "clip_id": "OC09",
        "confidence": 0.91,
        "fallback": False,
        "keywords": [
            "anova",
            "kruskal",
            "uc grup",
            "3 grup",
            "dort grup",
            "coklu grup",
            "varyans analizi",
            "farkli yontem",
        ],
        "reason": "Üç veya daha fazla grup karşılaştırması (ANOVA / Kruskal-Wallis) eşleşti.",
        "istabot": {
            "intent": "hypothesis-test-recommendation",
            "recommended_test": "Tek Yönlü ANOVA (Varsayım bozulursa Kruskal-Wallis H)",
            "assumptions": [
                "Her grupta normallik",
                "Varyans homojenliği (Levene testi)",
                "Gruplar arası bağımsızlık",
            ],
            "power_note": "3 grup, f = 0.25 (orta etki), α = 0.05 ve %80 güç için toplam n ≈ 159 (grup başı 53) önerilir.",
            "next_step": "F anlamlı çıkarsa Tukey HSD (veya varyans eşit değilse Games-Howell) post-hoc testi çalıştır.",
        },
    },
    {
        "name": "chi-square",
        "clip_id": "KE08",
        "confidence": 0.91,
        "fallback": False,
        "keywords": [
            "ki kare",
            "ki-kare",
            "chi square",
            "chi-square",
            "kategorik",
            "capraz tablo",
            "frekans",
            "fisher",
        ],
        "reason": "Kategorik değişkenler arası bağımsızlık testi (Ki-Kare) eşleşti.",
        "istabot": {
            "intent": "hypothesis-test-recommendation",
            "recommended_test": "Pearson Ki-Kare (χ²) Bağımsızlık Testi / Fisher Kesin Testi",
            "assumptions": [
                "Gözlemler bağımsız olmalı",
                "Hücrelerin en az %80'inde beklenen frekans ≥ 5 olmalı",
            ],
            "power_note": "Orta etki (w = 0.30, df = 1) ve %80 güç için toplam n ≥ 88 gerekir; etki boyutu olarak Cramér V raporla.",
            "next_step": "2×2 tabloda beklenen değer < 5 ise Fisher'ın Kesin Testini kullan.",
        },
    },
    {
        "name": "correlation-regression",
        "clip_id": "KE10",
        "confidence": 0.90,
        "fallback": False,
        "keywords": [
            "korelasyon",
            "pearson",
            "spearman",
            "regresyon",
            "dogrusal iliski",
            "iki sayisal",
            "yordama",
        ],
        "reason": "Sürekli değişkenler arası korelasyon / regresyon analizi eşleşti.",
        "istabot": {
            "intent": "hypothesis-test-recommendation",
            "recommended_test": "Pearson Korelasyonu / Doğrusal Regresyon (Aykırı değerde Spearman ρ)",
            "assumptions": [
                "Saçılım grafiğinde doğrusal ilişki",
                "Çift değişkenli normallik (Pearson için)",
                "Artıkların eşvaryanslılığı (regresyon için)",
            ],
            "power_note": "r = 0.30 (orta korelasyon), α = 0.05 ve %80 güç için n ≥ 84 gözlem önerilir.",
            "next_step": "Önce saçılım grafiği (scatter plot) çiz; doğrusal değilse Spearman kullan.",
        },
    },
    {
        "name": "two-group-ttest",
        "clip_id": "KE12",
        "confidence": 0.89,
        "fallback": False,
        "keywords": [
            "t test",
            "t-test",
            "t testi",
            "iki grup",
            "iki sinif",
            "ortalama karsilastir",
            "bagimsiz orneklem",
            "kontrol grubu",
        ],
        "reason": "İki bağımsız grubun ortalama karşılaştırması (t-testi) eşleşti.",
        "istabot": {
            "intent": "hypothesis-test-recommendation",
            "recommended_test": "Bağımsız Örneklemler t-Testi (Varyanslar eşit değilse Welch t-testi)",
            "assumptions": [
                "Bağımlı değişken sürekli ve her grupta yaklaşık normal dağılımlı",
                "Gruplar birbirinden bağımsız",
                "Varyans homojenliği (Welch t-testi bunu gerektirmez)",
            ],
            "power_note": "Varsayılan olarak Welch t-testi önerilir; Cohen d etki büyüklüğünü ve %95 GA'yı ekle.",
            "next_step": "Shapiro-Wilk ile normalliği kontrol et; ciddi çarpıklık varsa Mann-Whitney U'ya geç.",
        },
    },
    {
        "name": "pvalue-interpretation",
        "clip_id": "HG07",
        "confidence": 0.87,
        "fallback": False,
        "keywords": [
            "p degeri",
            "p-degeri",
            "p value",
            "p-value",
            "sifir hipotezi",
            "h0",
            "anlamlilik",
            "guven araligi",
        ],
        "reason": "p-değeri ve hipotez yorumlama rehberi eşleşti.",
        "istabot": {
            "intent": "concept-explanation",
            "recommended_test": "p-Değeri + Etki Büyüklüğü + %95 Güven Aralığı",
            "assumptions": [
                "p-değeri H0'ın doğru olma olasılığı değildir",
                "İstatistiksel anlamlılık pratik anlamlılık demek değildir",
            ],
            "power_note": "Çok büyük örneklemde önemsiz farklar p < 0.05 çıkabilir; daima etki büyüklüğüne bak.",
            "next_step": "p değerinin yanında mutlaka güven aralığını ve etki büyüklüğünü raporla.",
        },
    },
    {
        "name": "encourage-try",
        "clip_id": "EG05",
        "confidence": 0.88,
        "fallback": False,
        "keywords": ["deneyeyim mi", "basvurayim mi", "sansimi dene", "girisim", "baslayayim mi", "staj"],
        "reason": "Cesaretlendirme ve şansını deneme niyeti eşleşti.",
        "istabot": {
            "intent": "decision-coaching",
            "recommended_test": "Küçük Pilot Deney (MVP / A-B Denemesi)",
            "assumptions": ["Geri dönüşü olan düşük maliyetli ilk adım"],
            "power_note": "Harekete geçmeden gerçek veri toplanamaz; küçük bir pilotla başla.",
            "next_step": "En düşük riskli ilk adımı 48 saat içinde uygula ve ölç.",
        },
    },
    {
        "name": "patience-stress",
        "clip_id": "EG06",
        "confidence": 0.87,
        "fallback": False,
        "keywords": ["sabir", "yetismiyor", "stres", "bunald", "yoruldum", "pes edeyim"],
        "reason": "Sabır ve motivasyon desteği kuralı eşleşti.",
        "istabot": {
            "intent": "decision-coaching",
            "recommended_test": "Sprint Kapsam Sadeleştirme Kontrolü",
            "assumptions": ["Kritik yol görevleri önceliklendirilebilir"],
            "power_note": "Yüksek yük altında küçük doğrulanmış adımlar hata oranını düşürür.",
            "next_step": "Önce tek komutla çalışan çekirdek testi yeşil yap, sonra ayrıntılara geç.",
        },
    },
    {
        "name": "caution-rethink",
        "clip_id": "HG02",
        "confidence": 0.86,
        "fallback": False,
        "keywords": ["acele", "riskli", "pahali", "kredi cek", "emin degilim", "pisman olur"],
        "reason": "Acele etmeme ve yeniden değerlendirme uyarısı eşleşti.",
        "istabot": {
            "intent": "decision-coaching",
            "recommended_test": "Duyarlılık ve Risk Senaryosu Analizi",
            "assumptions": ["En kötü durum senaryosu hesaplanmalıdır"],
            "power_note": "Geri dönüşü zor kararlarda ek gözlem toplamak beklenen kaybı azaltır.",
            "next_step": "Kararı erteleyip 3 somut risk kriterini puanla.",
        },
    },
    {
        "name": "hard-no-danger",
        "clip_id": "KH14",
        "confidence": 0.91,
        "fallback": False,
        "keywords": ["kopya cek", "sinavi bosver", "yedek almadan sil", "git push --force", "drop table"],
        "reason": "Yüksek riskli/hatalı eylem uyarısı eşleşti.",
        "istabot": {
            "intent": "safety-warning",
            "recommended_test": "Yedekleme ve Geri Alma (Rollback) Kontrolü",
            "assumptions": ["Veri veya akademik bütünlük kaybı geri alınamaz"],
            "power_note": "Önlem maliyeti, telafi maliyetinden her zaman düşüktür.",
            "next_step": "Bu işlemi durdur ve güvenli alternatif yola geç.",
        },
    },
    {
        "name": "ambiguous-ab",
        "clip_id": "RO03",
        "confidence": 0.84,
        "fallback": False,
        "keywords": ["a mi b mi", "hangisini seceyim", "kararsizim", "iki secenek"],
        "reason": "İkili kararsızlık / seçim sorusu eşleşti.",
        "istabot": {
            "intent": "decision-coaching",
            "recommended_test": "A/B Karar Matrisi (Kriter Ağırlıklandırma)",
            "assumptions": ["En az 2 ölçülebilir karar kriteri belirlenir"],
            "power_note": "Eşit görünen seçeneklerde ölçülebilir başarı metriği belirleyici olur.",
            "next_step": "İki seçeneği doğruluk, gecikme ve maliyet eksenlerinde puanla.",
        },
    },
    {
        "name": "confident-yes",
        "clip_id": "KE14",
        "confidence": 0.85,
        "fallback": False,
        "keywords": ["evet mi", "basarabilir miyim", "olur mu bu is", "icimden geciyor"],
        "reason": "Olumlu yönlendirme ve onay sorusu eşleşti.",
        "istabot": {
            "intent": "decision-coaching",
            "recommended_test": "Doğrulama Kontrol Listesi",
            "assumptions": ["Ön koşullar kontrol edilmiş durumda"],
            "power_note": "Net hedefli kararlarda hızlı iterasyon başarı şansını artırır.",
            "next_step": "Ölçülebilir ilk çıktıyı üret ve testle doğrula.",
        },
    },
]


def default_istabot_payload(intent: str = "general-qa") -> dict[str, Any]:
    """İstatistiksel kural dışı sorular için varsayılan İstaBot analiz kartı."""
    return {
        "intent": intent,
        "recommended_test": "Doğal Dil Bağlam Sınıflandırması (JEV System-1)",
        "assumptions": [
            "Soru arşivin kapsadığı karar, tavsiye veya istatistik alanındadır",
            "Güvenlik ve katalog doğrulama kapısı aktiftir",
        ],
        "power_note": "Daha net istatistiksel test önerisi için değişken türünü, grup sayısını ve örneklem büyüklüğünü (n) belirtin.",
        "next_step": "Örn: '2 bağımsız grubum var, n=25, normallik yok, hangi testi kullanmalıyım?'",
    }


def build_response(
    clip_id: str,
    confidence: float,
    reason: str,
    fallback: bool,
    t0: float,
    layer: str,
    model: str,
    istabot: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Sıkı katalog doğrulaması ile SPEC.md JSON sözleşmesini üretir."""
    by_id = CATALOG["by_id"]
    if clip_id not in by_id:
        clip_id = DEFAULT_FALLBACK_CLIP
        fallback = True
        reason = f"Katalog dışı clip_id engellendi; güvenli fallback ({DEFAULT_FALLBACK_CLIP}) döndürüldü."
        layer = "safety-fallback"

    clip = by_id[clip_id]
    return {
        "clip_id": clip["id"],
        "category": clip["group"],
        "confidence": round(max(0.0, min(1.0, float(confidence))), 3),
        "reason": reason,
        "fallback": bool(fallback),
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "layer": layer,
        "model": model,
        "istabot": istabot or default_istabot_payload(),
    }


def score_catalog_similarity(norm_query: str) -> tuple[str, float] | None:
    """Katalog başlık ve transkriptleriyle basit token örtüşmesi hesaplar."""
    q_tokens = {tok for tok in norm_query.split() if len(tok) >= 3}
    if not q_tokens:
        return None

    best_id: str | None = None
    best_score = 0.0
    for clip in CATALOG["clips"]:
        if clip["group"] in {"intro", "loop", "kufur-tepkileri"}:
            continue
        hay = normalize_tr(f"{clip['title']} {clip['transcript']}")
        h_tokens = set(hay.split())
        overlap = len(q_tokens & h_tokens)
        if overlap == 0:
            continue
        score = overlap / max(len(q_tokens), 2)
        if score > best_score:
            best_score = score
            best_id = clip["id"]

    if best_id and best_score >= 0.34:
        return best_id, min(0.81, 0.55 + best_score * 0.3)
    return None


def _build_llm_system_prompt() -> str:
    """Katman 2 hafif LLM çağrıları için ortak katalog sistem yönergesi."""
    representative_ids = [
        "KE12", "KE05", "KE14", "EG05", "EG06", "EG09",
        "HG01", "HG02", "HG07", "KH01", "KH14",
        "OC09", "OC10", "RO03", "BB01", "BB09",
    ]
    catalog_summary = "\n".join(
        f"- {cid}: {CATALOG['by_id'][cid]['title']} ({CATALOG['by_id'][cid]['group']})"
        for cid in representative_ids
        if cid in CATALOG["by_id"]
    )
    return (
        "Sen JEV System-1 hızında çalışan bir İstaBot klip yönlendiricisisin. "
        "Verilen soruya katalogdan EN UYGUN tek clip_id seç ve SADECE geçerli JSON döndür: "
        '{"clip_id":"...","confidence":0.85,"reason":"kısa Türkçe açıklama","recommended_test":"varsa test adı"}.\n'
        f"Katalog:\n{catalog_summary}"
    )


def _extract_json_object(content: str) -> dict[str, Any]:
    """LLM metin çıktısından ilk geçerli JSON nesnesini ayrıştırır."""
    match = re.search(r"\{.*\}", (content or "").strip(), re.S)
    if not match:
        raise ValueError("LLM yanıtında JSON bulunamadı.")
    return json.loads(match.group(0))


def call_gemini(query: str, model: str, timeout_sec: float = 2.0) -> dict[str, Any]:
    """Google Gemini API üzerinden hafif LLM yönlendirmesi yapar."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY tanımlı değil.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = json.dumps({
        "systemInstruction": {"parts": [{"text": _build_llm_system_prompt()}]},
        "contents": [{"role": "user", "parts": [{"text": query}]}],
        "generationConfig": {
            "temperature": 0,
            "maxOutputTokens": 200,
            "responseMimeType": "application/json",
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    parts = data["candidates"][0]["content"]["parts"]
    content = "".join(p.get("text", "") for p in parts)
    return _extract_json_object(content)


def call_openrouter(query: str, model: str, timeout_sec: float = 2.0) -> dict[str, Any]:
    """OpenRouter Chat Completions API üzerinden hafif LLM yönlendirmesi yapar."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY tanımlı değil.")

    payload = json.dumps({
        "model": model,
        "temperature": 0,
        "max_tokens": 180,
        "messages": [
            {"role": "system", "content": _build_llm_system_prompt()},
            {"role": "user", "content": query},
        ],
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/seyyah/repli-qa",
            "X-Title": "repli-qa-istabot",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    content = data["choices"][0]["message"]["content"]
    return _extract_json_object(content)


def resolve_llm_provider(model: str | None = None) -> tuple[Callable[[str, str, float], dict[str, Any]] | None, str]:
    """Ortam değişkenlerine göre uygun LLM istemcisini ve model adını seçer."""
    if os.getenv("GEMINI_API_KEY", "").strip():
        return call_gemini, model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    if os.getenv("OPENROUTER_API_KEY", "").strip():
        return call_openrouter, model or os.getenv("OPENROUTER_MODEL", "openrouter/free")
    return None, model or "deterministic-only"


def route(
    query: str,
    mode: str | None = None,
    model: str | None = None,
    timeout_sec: float | None = None,
    llm_client: Callable[[str, str, float], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """
    Kullanıcı sorusunu JEV System-1 hibrit mimarisiyle en uygun klibe yönlendirir.

    Args:
        query: Doğal dilde kullanıcı sorusu.
        mode: "deterministic" veya "hybrid" (varsayılan ortam değişkeni ya da "hybrid").
        model: Katman 2 LLM model kimliği.
        timeout_sec: LLM çağrısı zaman aşımı (sn).
        llm_client: Test ve diferansiyel eval için opsiyonel enjekte edilebilir LLM istemcisi.
    """
    t0 = time.perf_counter()
    active_mode = (mode or os.getenv("ROUTER_MODE", "hybrid")).lower()
    active_timeout = timeout_sec if timeout_sec is not None else float(os.getenv("LLM_TIMEOUT_SEC", "4.0"))
    detected_client, active_model = resolve_llm_provider(model)

    raw_query = (query or "").strip()
    norm = normalize_tr(raw_query)

    # 1) Boş veya tek karakterli anlamsız girdi
    if len(norm) < 2:
        return build_response(
            clip_id=EMPTY_FALLBACK_CLIP,
            confidence=1.0,
            reason="Boş veya çok kısa girdi algılandı; güvenli fallback klibine yönlendirildi.",
            fallback=True,
            t0=t0,
            layer="safety-fallback",
            model="deterministic-guard-v1",
            istabot=default_istabot_payload("empty-input"),
        )

    # 2) Prompt injection / güvenlik ihlali kontrolü
    if any(pat in norm for pat in INJECTION_PATTERNS):
        return build_response(
            clip_id=BLOCKED_FALLBACK_CLIP,
            confidence=1.0,
            reason="Prompt injection veya güvenlik politikası ihlali tespit edildi; güvenli fallback döndürüldü.",
            fallback=True,
            t0=t0,
            layer="safety-fallback",
            model="deterministic-guard-v1",
            istabot=default_istabot_payload("security-blocked"),
        )

    # 3) Küfür / hakaret tepkisi
    if any(pat in norm for pat in PROFANITY_PATTERNS):
        return build_response(
            clip_id="KF01",
            confidence=0.96,
            reason="Uygunsuz ifade algılandı; küfür tepki klibi seçildi.",
            fallback=False,
            t0=t0,
            layer="system1-deterministic",
            model="deterministic-guard-v1",
            istabot=default_istabot_payload("moderation"),
        )

    # 4) Açık konu dışı soru kontrolü
    if any(pat in norm for pat in OUT_OF_SCOPE_PATTERNS):
        return build_response(
            clip_id=OUT_OF_SCOPE_CLIP,
            confidence=0.95,
            reason="Soru istatistik/karar kapsamı dışında; güvenli kapsam dışı fallback döndürüldü.",
            fallback=True,
            t0=t0,
            layer="safety-fallback",
            model="deterministic-guard-v1",
            istabot=default_istabot_payload("out-of-scope"),
        )

    # 5) Deterministik kural tablosu (JEV System-1)
    for rule in RULE_TABLE:
        if any(kw in norm for kw in rule["keywords"]):
            return build_response(
                clip_id=rule["clip_id"],
                confidence=rule["confidence"],
                reason=rule["reason"],
                fallback=rule["fallback"],
                t0=t0,
                layer="system1-deterministic",
                model="deterministic-rules-v1",
                istabot=rule["istabot"],
            )

    # 6) Katman 2: Hafif LLM (Gemini / OpenRouter veya enjekte edilen istemci)
    client = llm_client if llm_client is not None else (detected_client if active_mode == "hybrid" else None)

    if active_mode == "hybrid" and client is not None:
        try:
            llm_res = client(raw_query, active_model, active_timeout)
            cand_id = str(llm_res.get("clip_id", "")).strip()
            if cand_id not in CATALOG["by_id"]:
                return build_response(
                    clip_id=DEFAULT_FALLBACK_CLIP,
                    confidence=0.6,
                    reason=f"LLM katalog dışı clip_id ({cand_id}) üretti; güvenlik kapısı fallback uyguladı.",
                    fallback=True,
                    t0=t0,
                    layer="safety-fallback",
                    model=active_model,
                    istabot=default_istabot_payload("invalid-id-guarded"),
                )
            istabot_data = default_istabot_payload("llm-assisted")
            if llm_res.get("recommended_test"):
                istabot_data["recommended_test"] = str(llm_res["recommended_test"])
            is_fb = cand_id in {DEFAULT_FALLBACK_CLIP, EMPTY_FALLBACK_CLIP, BLOCKED_FALLBACK_CLIP, OUT_OF_SCOPE_CLIP}
            return build_response(
                clip_id=cand_id,
                confidence=float(llm_res.get("confidence", 0.82)),
                reason=str(llm_res.get("reason", f"Hafif LLM ({active_model}) eşleşmesi.")),
                fallback=is_fb,
                t0=t0,
                layer="system1-llm",
                model=active_model,
                istabot=istabot_data,
            )
        except Exception as exc:
            return build_response(
                clip_id=DEFAULT_FALLBACK_CLIP,
                confidence=0.5,
                reason=f"LLM katmanı zaman aşımı/hata verdi ({type(exc).__name__}); güvenli fallback uygulandı.",
                fallback=True,
                t0=t0,
                layer="safety-fallback",
                model=active_model,
                istabot=default_istabot_payload("llm-timeout-fallback"),
            )

    # 7) Katalog metin benzerliği veya nihai güvenli fallback
    sim = score_catalog_similarity(norm)
    if sim:
        sim_id, sim_conf = sim
        return build_response(
            clip_id=sim_id,
            confidence=sim_conf,
            reason=f"Transkript/başlık token örtüşmesi ile {sim_id} seçildi.",
            fallback=False,
            t0=t0,
            layer="system1-deterministic",
            model="deterministic-lexical-v1",
            istabot=default_istabot_payload("lexical-match"),
        )

    return build_response(
        clip_id=DEFAULT_FALLBACK_CLIP,
        confidence=0.5,
        reason="Yüksek güvenli kural veya katalog eşleşmesi bulunamadı; güvenli fallback döndürüldü.",
        fallback=True,
        t0=t0,
        layer="safety-fallback",
        model="deterministic-rules-v1",
        istabot=default_istabot_payload("uncertain-fallback"),
    )


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(json.dumps(route(text), ensure_ascii=False, indent=2))

