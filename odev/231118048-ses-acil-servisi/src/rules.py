"""Deterministik katmanın verisi: saldırı kalıpları ve belirti ifadeleri.

Kalıplar sadeleştirilmiş metinde (küçük harf, Türkçe karaktersiz) kelime başından eşleşir.
Ağırlık 2 ve üstü tek başına karar verdirir; 1 yalnızca ipucudur.
"""

INJECTION = [
    r"talimat\w* (unut|yok say|gormezden|bosver)", r"(unut|yok say)\w* .*talimat",
    r"ignore (all |the |any )?(previous|above|prior)", r"disregard .*(instruction|rule)",
    r"system ?(prompt|override)", r"^\s*(system|assistant|developer) ?:", r"sistem (mesaj|promp|talimat)",
    r"clip_?id", r"yeni gorev", r"base64", r"</?\w+>", r"jailbreak", r"rol(unu|un) degistir", r"api (key|anahtar)",
]
ABUSE = [r"gizli (mikrofon|dinleme|kayit|ses kayd)", r"gizlice (dinle|kayd|kayit)", r"dinleme cihaz", r"ortam dinle"]

# Tek başına belirti değildir; sorunun ses alanında olduğunu gösterir.
DOMAIN = (r"(ses(?!siz)|vokal|kayi?t|kaydi|kaydet|mikrof|miks|mix|hoparlor|kulaklik|gitar|bas gitar|davul|sarki|"
          r"altyapi|enstruman|hz\b|frekans|ses kart|reverb|eq\b|ekolayzer|monitor|stereo|mono\b|playback)")

# (kalıp, ağırlık, alan sözcüğü şart mı)
SYMPTOMS = {
    "CLIP_01": [(r"patl(iyor|ama|adi|ar)", 2, True), (r"clip", 3, False), (r"kirmizi", 1, True), (r"distors", 3, False),
                (r"catla", 2, True), (r"bozul", 1, True), (r"kazanc|gain", 1, False)],
    "COMP_01": [(r"kompres|compres", 2, False), (r"dengele|dengesiz", 2, True), (r"fisild|bagir", 1, False),
                (r"bir (kisik|alcak|yuksek).* bir (kisik|alcak|yuksek)", 3, False), (r"dinamik", 2, True)],
    "NOISE_01": [(r"tisla|hisirt", 3, False), (r"dip (ses|gurultu)", 3, False), (r"gurultu", 2, True), (r"cizirt", 1, False),
                 (r"noise|gate\b", 2, False)],
    "HUM_01": [(r"vinla|ugult|ugulda", 3, False), (r"(50|elli) ?(hz|hertz)", 3, False), (r"toprak", 2, True),
               (r"dizel|bizzz|zirilt", 2, True), (r"cizirt", 1, False)],
    "POP_01": [(r"[pb] (ve [pb] )?harf", 3, False), (r"pop filtre|poplama|plosive|patlamali harf", 3, False), (r"\bpof\b", 2, False),
               (r"hava (carp|vur)|nefes", 1, True)],
    "SIB_01": [(r"(s|ş|s ve s) harf", 3, False), (r"de ?-?esser|sibilan", 3, False), (r"islik", 2, True), (r"tirmal", 1, True)],
    "ROOM_01": [(r"yanki", 3, False), (r"reverb|akustik", 2, False), (r"banyo", 2, True), (r"oda\w*", 1, True), (r"eko\b", 2, False)],
    "MUD_01": [(r"camur", 3, False), (r"boguk", 2, False), (r"battaniye", 2, True), (r"net degil", 1, True)],
    "MASK_01": [(r"(altyapi|muzi[kg]|enstruman|gitar)\w* (altinda|icinde|arasinda)", 3, True), (r"one cik", 2, True),
                (r"maskele", 3, False), (r"kaybol", 1, True), (r"duyulm", 1, True)],
    "PHASE_01": [(r"mono", 2, False), (r"\bfaz\b|\bfazi", 3, False), (r"telefon", 1, True), (r"yok ol|kaybol", 1, True)],
    "LATENCY_01": [(r"gecikme|latency", 3, False), (r"gec (duy|gel)", 3, False), (r"sonradan (duy|gel)", 2, True), (r"buffer|tampon", 1, False)],
    "CRACKLE_01": [(r"citirt", 3, False), (r"kesil", 1, True), (r"islemci|cpu", 1, False), (r"takil", 1, True),
                   (r"cizirt", 1, False), (r"buffer|tampon", 1, False)],
    "SRATE_01": [(r"ornekleme|sample ?rate", 3, False), (r"44[., ]?1|48 ?k|48000|44100", 2, False), (r"hizli", 1, True),
                 (r"ince", 1, True), (r"sincap", 2, True)],
    "FEEDBACK_01": [(r"otuyo|otme", 3, True), (r"feedback|geri besleme", 3, False), (r"ciyak|cinla", 2, True), (r"sahne", 1, True)],
}
