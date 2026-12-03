"""Plan kartı (SPEC §5): metinden gün/ders/zayıf ders çıkarımı + deterministik blok dağıtımı. LLM kullanılmaz."""

from __future__ import annotations

import re

from textnorm import normalize

MAX_BLOCKS_PER_DAY = 6
MAX_DAYS = 14
MAX_COURSES = 8
BASE_DEMAND, WEAK_DEMAND = 2, 4

NUM_WORDS = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
             "on": 10, "onbir": 11, "oniki": 12, "onuc": 13, "ondort": 14}

# Görünen ad -> katlanmış önekler. Sıra önemli değil; metindeki geçiş sırası korunur.
COURSES = {
    "Matematik": ["matematik", "mat "], "Fizik": ["fizik"], "Kimya": ["kimya"], "Biyoloji": ["biyoloji"],
    "Tarih": ["tarih "], "Coğrafya": ["cografya"], "Edebiyat": ["edebiyat"], "Türkçe": ["turkce"],
    "İngilizce": ["ingilizce"], "İstatistik": ["istatistik"], "Algoritma": ["algoritma"],
    "Programlama": ["programlama"], "Veri Yapıları": ["veri yapi"], "Kalkülüs": ["kalkulus", "calculus"],
    "Lineer Cebir": ["lineer cebir"], "Ekonomi": ["ekonomi"], "Fizyoloji": ["fizyoloji"], "Anatomi": ["anatomi"],
    "Hukuk": ["hukuk"], "Muhasebe": ["muhasebe"], "Diferansiyel": ["diferansiyel"], "Devre": ["devre"],
}
WEAK_WORDS = r"(zayif|kotu|berbat|anlamiyorum|beceremiyorum|cok kotu|hic bilmiyorum)"
TODAY = re.compile(r"(?<![a-z0-9])(bugun|birazdan|\d+ saat sonra|(bir|iki|uc|yarim) saat sonra|sinava gidiyorum)")


def _num(tok: str) -> int | None:
    return int(tok) if tok.isdigit() else NUM_WORDS.get(tok)


def extract(text: str) -> dict:
    """{'days_left': int|None, 'courses': [str], 'course_count': int|None, 'weak': [str]}"""
    n = normalize(text)
    days = None
    if TODAY.search(n):
        days = 0
    elif re.search(r"(?<![a-z0-9])yarin", n):
        days = 1
    else:
        m = re.search(r"(?<![a-z0-9])(\d+|[a-z]+) (gun|hafta)", n)
        if m and _num(m.group(1)) is not None:
            days = _num(m.group(1)) * (7 if m.group(2) == "hafta" else 1)
        elif re.search(r"(?<![a-z0-9])haftaya", n):
            days = 7
    padded = f" {n} "
    found = []
    for name, keys in COURSES.items():
        pos = min((padded.find(" " + k) for k in keys if padded.find(" " + k) >= 0), default=-1)
        if pos >= 0:
            found.append((pos, name))
    courses = [name for _, name in sorted(found)]
    m = re.search(r"(?<![a-z0-9])(\d+|[a-z]+) (ders|sinav)", n)
    count = _num(m.group(1)) if m else None
    weak = []
    for name in courses:
        for k in COURSES[name]:
            # Zayıflık kelimesi dersin hemen ardından gelmeli (araya en fazla bir pekiştirici):
            # "istatistikte berbatım" ✓, "algoritma var istatistikte berbatım" → algoritma ✗
            if re.search(r"(?<![a-z0-9])" + re.escape(k.strip()) + r"[a-z]*\s+((cok|hic|biraz|gercekten|asiri)\s+)?" + WEAK_WORDS, n):
                weak.append(name)
                break
    return {"days_left": days, "courses": courses, "course_count": count, "weak": weak}


def build(text: str) -> dict:
    ex = extract(text)
    days, courses, weak = ex["days_left"], ex["courses"], ex["weak"]
    notes = []
    if not courses and ex["course_count"]:
        courses = [f"Ders {i + 1}" for i in range(ex["course_count"])]
    base = {"days_left": days, "courses": courses, "weak": weak, "overflow": False, "note": "", "days": []}
    if days == 0:
        base.update(status="exam_today", note="Sınav bugün: kısa tekrar · mola · malzeme (kimlik, kalem). Yeni konu yok.")
        return base
    if days is None or not courses:
        missing = [x for x, ok in (("kaç gün kaldığını", days is not None), ("hangi dersler olduğunu", bool(courses))) if not ok]
        base.update(status="needs_info", note="Plan için " + " ve ".join(missing) + " yaz.")
        return base
    if days > MAX_DAYS:
        days, notes = MAX_DAYS, [f"{MAX_DAYS} günden uzun planlar {MAX_DAYS} güne kırpıldı."]
    if len(courses) > MAX_COURSES:
        courses, notes = courses[:MAX_COURSES], notes + [f"İlk {MAX_COURSES} ders alındı."]
    # Öncelik: zayıf dersler önce, sonra metindeki sıra (deterministik).
    order = sorted(courses, key=lambda c: (c not in weak, courses.index(c)))
    capacity = (days - 1) * MAX_BLOCKS_PER_DAY
    demand = {c: WEAK_DEMAND if c in weak else BASE_DEMAND for c in order}
    alloc = {c: 0 for c in order}
    overflow = days > 1 and sum(demand.values()) > capacity   # tek gün: zaten yalnızca tekrar
    if days == 1:
        pass                                  # yeni konu yok; aşağıda yalnızca tekrar günü üretilir
    elif not overflow:
        alloc = dict(demand)
    elif capacity > 0:
        for c in order[:capacity]:
            alloc[c] = 1
        left = capacity - sum(alloc.values())
        while left > 0:                       # zayıf ders 2 pay, diğerleri 1 pay (round-robin)
            progressed = False
            for c in order:
                for _ in range(2 if c in weak else 1):
                    if left > 0 and alloc[c] < demand[c]:
                        alloc[c] += 1
                        left -= 1
                        progressed = True
            if not progressed:
                break
    base["overflow"] = overflow
    if overflow:
        notes.append("Hepsine yetmiyor; öncelik sırası: " + ", ".join(order) + ".")
    # Yeni konu bloklarını günlere yay (aralıklı çalışma): önce dersler arasında round-robin sıra kurulur,
    # sonra her blok "bu dersin en az olduğu, en boş" güne konur. Böylece her ders birden çok güne yayılır.
    remaining, seq = dict(alloc), []
    while any(remaining.values()):
        for c in order:
            if remaining[c] > 0:
                seq.append(c)
                remaining[c] -= 1
    study_days = [[] for _ in range(days - 1)]
    for c in seq:                             # bu dersin en az olduğu, en boş, en erken gün (deterministik)
        candidates = [d for d in study_days if len(d) < MAX_BLOCKS_PER_DAY]
        min(candidates, key=lambda d: (d.count(c), len(d), study_days.index(d))).append(c)
    for day in study_days:                    # gün içinde yüksek öncelikli ders önce
        day.sort(key=order.index)
    out_days = []
    for i, day in enumerate(study_days, start=1):
        if day:
            out_days.append({"day": i, "blocks": _with_breaks([{"course": c, "kind": "new"} for c in day])})
    review = [{"course": c, "kind": "review"} for c in order[:MAX_BLOCKS_PER_DAY]]
    out_days.append({"day": days, "blocks": _with_breaks(review) + [{"course": "", "kind": "sleep"}]})
    base.update(status="ok", days_left=days, courses=courses, days=out_days, note=" ".join(notes))
    return base


def _with_breaks(blocks: list[dict]) -> list[dict]:
    out = []
    for i, b in enumerate(blocks):
        out.append(b)
        if i % 2 == 1 and i != len(blocks) - 1:
            out.append({"course": "", "kind": "break"})
    return out
