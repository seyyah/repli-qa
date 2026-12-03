#!/usr/bin/env python3
"""Git Rescue özgün eğitim videoları, posterleri ve transkriptleri üreticisi.

Pillow (PIL) + imageio-ffmpeg (H.264 MP4) kullanarak 1280x720 çözünürlükte,
koyu terminal temalı, lacivert/mavi vurgulu ve Türkçe içerikli 15 klip üretir.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import cv2
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = PROJECT_ROOT / "assets" / "manifest.json"
WIDTH = 1280
HEIGHT = 720
FPS = 5

# Renk Paleti (Koyu Terminal + Lacivert/Mavi)
BG_DARK = (11, 17, 32)         # #0B1120
PANEL_BG = (17, 24, 39)        # #111827
TERM_BG = (9, 13, 24)          # #090D18
NAVY_LINE = (30, 58, 138)      # #1E3A8A
BORDER = (37, 52, 84)          # #253454
BLUE_ACCENT = (56, 189, 248)   # #38BDF8
BLUE_SOFT = (96, 165, 250)     # #60A5FA
TEXT_MAIN = (248, 250, 252)    # #F8FAFC
TEXT_MUTED = (148, 163, 184)   # #94A3B8
GREEN_OK = (52, 211, 153)      # #34D399
AMBER_WARN = (251, 191, 36)    # #FBBF24
RED_ALERT = (248, 113, 113)    # #F87171

# Her klip için eğitici terminal adımları, görsel şema tipi ve transkript
CLIP_SCRIPTS: Dict[str, Dict[str, Any]] = {
    "GIT_INIT_01": {
        "subtitle": "Yeni Bir Git Deposu Başlatma",
        "commands": [
            ("$ mkdir git-rescue-demo && cd git-rescue-demo", TEXT_MAIN),
            ("$ git init", BLUE_ACCENT),
            ("Initialized empty Git repository in .../git-rescue-demo/.git/", GREEN_OK),
            ("$ ls -la", TEXT_MAIN),
            ("drwxr-xr-x  .git/   # Tüm geçmiş ve ayarlar burada saklanır", TEXT_MUTED),
        ],
        "note": "git init mevcut klasörü bozmadan gizli .git/ dizinini oluşturur.",
        "warning": None,
        "diagram": "init",
        "transcript": (
            "Yeni bir projeye Git eklemek için proje klasörüne girip git init komutunu çalıştırırız.\n"
            "Bu komut, projenin tüm sürüm geçmişini, dallarını ve yapılandırmasını tutan gizli .git klasörünü oluşturur.\n"
            "Mevcut dosyalarınıza dokunulmaz; artık git status ve git add ile takip başlatabilirsiniz."
        ),
    },
    "GIT_STAGE_01": {
        "subtitle": "Working Directory -> Staging Area",
        "commands": [
            ("$ git status -s", TEXT_MAIN),
            ("?? app.py", AMBER_WARN),
            ("$ git add app.py", BLUE_ACCENT),
            ("$ git status -s", TEXT_MAIN),
            ("A  app.py   # Staging Area'da commite hazır!", GREEN_OK),
        ],
        "note": "git add değişiklikleri doğrudan commitlemez; önce seçici olarak Staging Area'ya alır.",
        "warning": None,
        "diagram": "stage",
        "transcript": (
            "Git'te değişiklikler doğrudan kaydedilmez; önce Staging Area adı verilen hazırlık alanına alınır.\n"
            "git add dosya_adi komutuyla yalnızca istediğiniz dosyaları bir sonraki commite hazırlarsınız.\n"
            "Bu sayede yarım kalan kodları dışarıda bırakıp temiz ve odaklı commitler oluşturabilirsiniz."
        ),
    },
    "GIT_COMMIT_01": {
        "subtitle": "Anlamlı Commit Oluşturma ve --amend",
        "commands": [
            ("$ git commit -m \"feat: kullanıcı giriş doğrulaması eklendi\"", BLUE_ACCENT),
            ("[main 8a3f1c2] feat: kullanıcı giriş doğrulaması eklendi", GREEN_OK),
            (" 1 file changed, 24 insertions(+)", TEXT_MUTED),
            ("$ git commit --amend -m \"feat: giriş doğrulaması ve testler\"", BLUE_SOFT),
            ("[main 9b4e2d1] feat: giriş doğrulaması ve testler", GREEN_OK),
        ],
        "note": "Son commit mesajını düzeltmek için --amend yalnızca henüz pushlanmamış commitlerde kullanılmalıdır.",
        "warning": "Paylaşılan (pushlanmış) commitlerde --amend geçmişi değiştirir!",
        "diagram": "commit",
        "transcript": (
            "Staging Area'daki değişiklikleri kalıcı bir anlık görüntüye dönüştürmek için git commit -m kullanılır.\n"
            "Eğer son commit mesajında hata yaptıysanız veya bir dosyayı unuttuysanız git commit --amend ile son commiti güncelleyebilirsiniz.\n"
            "Ancak uzak depoya gönderilmiş commitlerde amend kullanmaktan kaçının; ekip arkadaşlarınızın geçmişiyle çakışabilir."
        ),
    },
    "GIT_LOG_01": {
        "subtitle": "Durum ve Geçmişi Okunaklı İnceleme",
        "commands": [
            ("$ git status", TEXT_MAIN),
            ("On branch main | nothing to commit, working tree clean", GREEN_OK),
            ("$ git log --oneline --graph --decorate -n 4", BLUE_ACCENT),
            ("* 9b4e2d1 (HEAD -> main) feat: giriş doğrulaması", BLUE_SOFT),
            ("* 4c1a0e9 fix: oturum süresi hatası", TEXT_MUTED),
            ("* 1f7d8b3 init: proje iskeleti", TEXT_MUTED),
        ],
        "note": "--oneline --graph bayrakları karmaşık dal geçmişini tek bakışta okumanızı sağlar.",
        "warning": None,
        "diagram": "log",
        "transcript": (
            "Herhangi bir kurtarma işleminden önce nerede olduğunuzu görmek için git status çalıştırın.\n"
            "Ardından git log --oneline --graph --decorate komutuyla commit geçmişini ve dalların yapısını özet halinde inceleyebilirsiniz.\n"
            "Bu iki komut, yanlış işlem yapmadan önce durumu netleştirmenin en güvenli yoludur."
        ),
    },
    "GIT_RESET_01": {
        "subtitle": "soft / mixed / hard Reset Farkları",
        "commands": [
            ("$ git reset --soft HEAD~1   # Commit geri alınır, kod Stage'de kalır", GREEN_OK),
            ("$ git reset --mixed HEAD~1  # Varsayılan: kod Working Tree'de kalır", BLUE_SOFT),
            ("$ git reset --hard HEAD~1   # DİKKAT: Çalışma dizini de silinir!", RED_ALERT),
            ("HEAD is now at 4c1a0e9 fix: oturum süresi hatası", AMBER_WARN),
        ],
        "note": "--soft ve --mixed kodunuzu korur; --hard ise kaydedilmemiş değişiklikleri kalıcı olarak silebilir.",
        "warning": "UYARI: git reset --hard veri kaybına yol açabilir ve paylaşılan dallarda ekip çalışmasını bozar!",
        "diagram": "reset",
        "transcript": (
            "git reset komutu HEAD işaretçisini önceki bir commite taşır.\n"
            "--soft yalnızca commiti geri alır, değişiklikleriniz staging alanında kalır. --mixed ise değişiklikleri çalışma dizininde tutar.\n"
            "Ancak git reset --hard hem commiti hem de çalışma dizinindeki kaydedilmemiş değişiklikleri siler.\n"
            "Ekip arkadaşlarınızla paylaştığınız dallarda reset yerine git revert kullanın; aksi halde veri kaybı ve geçmiş çakışması yaşarsınız."
        ),
    },
    "GIT_REVERT_01": {
        "subtitle": "Geçmişi Bozmadan Güvenli Geri Alma",
        "commands": [
            ("$ git log --oneline -n 2", TEXT_MAIN),
            ("e3a19f0 (HEAD -> main) hatalı konfigürasyon", AMBER_WARN),
            ("$ git revert e3a19f0", BLUE_ACCENT),
            ("[main 7d2c4a8] Revert \"hatalı konfigürasyon\"", GREEN_OK),
        ],
        "note": "git revert eski commiti silmez; onun tersini uygulayan yeni ve güvenli bir commit ekler.",
        "warning": None,
        "diagram": "revert",
        "transcript": (
            "Paylaşılan bir main veya develop dalında hatalı bir commiti geri almanız gerektiğinde en güvenli yöntem git revert komutudur.\n"
            "git revert geçmişi yeniden yazmaz; seçilen commitin yaptığı değişikliklerin tam tersini uygulayan yeni bir commit oluşturur.\n"
            "Böylece ekip arkadaşlarınızın yerel kopyalarıyla hiçbir çakışma yaşanmaz."
        ),
    },
    "GIT_BRANCH_01": {
        "subtitle": "Dal Oluşturma ve Detached HEAD Çözümü",
        "commands": [
            ("$ git switch -c feature/login   # Yeni dal oluştur ve geç", BLUE_ACCENT),
            ("Switched to a new branch 'feature/login'", GREEN_OK),
            ("# Detached HEAD durumundaysan:", TEXT_MUTED),
            ("$ git switch -c kurtarma-dali   # Commitleri dala bağla", BLUE_SOFT),
        ],
        "note": "Detached HEAD içinde yapılan commitleri kaybetmemek için hemen git switch -c ile yeni dal açın.",
        "warning": None,
        "diagram": "branch",
        "transcript": (
            "Yeni özellikler geliştirirken ana dalı temiz tutmak için git switch -c dal_adi ile yeni bir branch oluşturun.\n"
            "Eğer yanlışlıkla bir commit hash'ine checkout yapıp Detached HEAD durumuna düştüyseniz panik yapmayın.\n"
            "Bulunduğunuz noktada git switch -c yeni-dal çalıştırarak yaptığınız tüm commitleri güvenle bir dala bağlayabilirsiniz."
        ),
    },
    "GIT_MERGE_01": {
        "subtitle": "Özellik Dalını Ana Dala Birleştirme",
        "commands": [
            ("$ git switch main", TEXT_MAIN),
            ("$ git merge feature/login", BLUE_ACCENT),
            ("Merge made by the 'ort' strategy.", GREEN_OK),
            (" login.py | 42 ++++++++++++++++++++++++++++++++++++++++++", TEXT_MUTED),
        ],
        "note": "Önce hedef dala (main) geçilir, ardından birleştirilecek dal git merge ile içeri alınır.",
        "warning": None,
        "diagram": "merge",
        "transcript": (
            "Bir özellik dalındaki işiniz bittiğinde önce git switch main ile ana dala geçin.\n"
            "Ardından git merge ozellik_dali komutunu çalıştırarak iki dalın geçmişini birleştirin.\n"
            "Ana dalda yeni commit yoksa Fast-Forward, her iki dalda da geliştirme varsa otomatik bir Merge Commit oluşturulur."
        ),
    },
    "GIT_CONFLICT_01": {
        "subtitle": "Merge Conflict İşaretçilerini Çözme",
        "commands": [
            ("<<<<<<< HEAD (main)", RED_ALERT),
            ("timeout = 30", TEXT_MAIN),
            ("=======", AMBER_WARN),
            ("timeout = 60", BLUE_SOFT),
            (">>>>>>> feature/api", BLUE_ACCENT),
            ("$ git add config.py && git commit -m \"conflict çözüldü\"", GREEN_OK),
        ],
        "note": "İşaretçileri (<<<<, ====, >>>>) temizleyip doğru kodu bıraktıktan sonra git add ve git commit yapın.",
        "warning": None,
        "diagram": "conflict",
        "transcript": (
            "İki dal aynı dosyanın aynı satırını değiştirdiğinde Git otomatik birleştirme yapamaz ve Merge Conflict oluşur.\n"
            "Dosyayı açtığınızda <<<<<<< HEAD ve >>>>>>> dal_adi arasındaki iki sürümü görürsünüz.\n"
            "İhtiyacınız olan kodu seçip çakışma işaretçilerini tamamen silin, ardından git add ve git commit ile birleştirmeyi tamamlayın."
        ),
    },
    "GIT_REBASE_01": {
        "subtitle": "Doğrusal Geçmiş İçin Rebase",
        "commands": [
            ("$ git switch feature/ui", TEXT_MAIN),
            ("$ git rebase main", BLUE_ACCENT),
            ("Successfully rebased and updated refs/heads/feature/ui.", GREEN_OK),
            ("# Commitler güncel main ucuna taşındı", TEXT_MUTED),
        ],
        "note": "Rebase kendi yerel dalınızı temizler; başkalarının kullandığı ortak dallarda uygulanmamalıdır.",
        "warning": "UYARI: Rebase commit hash'lerini değiştirir! Paylaşılan dallarda rebase yapmayın.",
        "diagram": "rebase",
        "transcript": (
            "git rebase, özellik dalınızdaki commitleri sanki main dalının en güncel halinden başlatılmış gibi yeniden uygular.\n"
            "Bu sayede gereksiz merge commitleri olmadan temiz ve doğrusal bir geçmiş elde edersiniz.\n"
            "Önemli kural: Rebase commit kimliklerini değiştirdiği için yalnızca kendi yerel dalınızda kullanın; paylaşılan dallarda uygulamayın."
        ),
    },
    "GIT_STASH_01": {
        "subtitle": "Yarım Kalan İşleri Geçici Saklama",
        "commands": [
            ("$ git stash push -m \"wip: form validasyonu\"", BLUE_ACCENT),
            ("Saved working directory and index state On main: wip", GREEN_OK),
            ("$ git switch hotfix/urgent", TEXT_MAIN),
            ("$ git switch main && git stash pop", BLUE_SOFT),
            ("Dropped refs/stash@{0} — Değişiklikler geri yüklendi!", GREEN_OK),
        ],
        "note": "git stash pop değişikliği geri yükler ve listeden siler; git stash apply ise kopyasını listede tutar.",
        "warning": None,
        "diagram": "stash",
        "transcript": (
            "Kod yazarken acil başka bir dala geçmeniz gerekirse yarım işi commitlemek zorunda değilsiniz.\n"
            "git stash push komutuyla değişikliklerinizi geçici bir rafa kaldırıp temiz bir çalışma dizini elde edebilirsiniz.\n"
            "İşiniz bitip geri döndüğünüzde git stash pop ile sakladığınız tüm değişiklikleri geri getirebilirsiniz."
        ),
    },
    "GIT_REMOTE_01": {
        "subtitle": "Push, Pull ve Force Push Riskleri",
        "commands": [
            ("$ git pull --rebase origin main   # Önce günceli al", BLUE_ACCENT),
            ("$ git push origin feature/api     # Güvenli gönderim", GREEN_OK),
            ("$ git push --force                # TEHLİKE: Ekibin işini ezebilir!", RED_ALERT),
            ("$ git push --force-with-lease     # Güvenli alternatif", BLUE_SOFT),
        ],
        "note": "Uzak depo reddederse önce git pull yapın; zorunlu durumlarda --force yerine --force-with-lease kullanın.",
        "warning": "UYARI: git push --force ekip arkadaşlarınızın uzak depodaki commitlerini kalıcı olarak silebilir!",
        "diagram": "remote",
        "transcript": (
            "Uzak depoyla çalışırken önce git pull ile güncel değişiklikleri alıp ardından git push ile kendi commitlerinizi gönderin.\n"
            "Eğer push rejected hatası alırsanız asla refleks olarak git push --force çalıştırmayın; bu komut ekibinizin commitlerini ezebilir.\n"
            "Geçmişi güncellemeniz şartsa uzak dalı kontrol eden --force-with-lease bayrağını tercih edin."
        ),
    },
    "GIT_RECOVERY_01": {
        "subtitle": "Reflog İle Kaybolan Commitleri Kurtarma",
        "commands": [
            ("$ git reflog -n 4", BLUE_ACCENT),
            ("a1b2c3d HEAD@{0}: reset: moving to HEAD~2", AMBER_WARN),
            ("f9e8d7c HEAD@{1}: commit: kritik ödeme modülü", GREEN_OK),
            ("$ git switch -c kurtarma f9e8d7c", BLUE_SOFT),
            ("Switched to a new branch 'kurtarma' — Kayıp commit kurtarıldı!", GREEN_OK),
        ],
        "note": "Git yerel işlemleri reflog içinde günlerce saklar; yanlış reset sonrası ilk bakılacak yer reflog'dur.",
        "warning": None,
        "diagram": "recovery",
        "transcript": (
            "Yanlışlıkla git reset --hard attığınızda veya bir dalı sildiğinizde commitler hemen yok olmaz.\n"
            "git reflog komutu HEAD'in son hareketlerini kronolojik olarak listeler ve kayıp sandığınız commit hash'ini gösterir.\n"
            "Bulduğunuz hash ile git switch -c kurtarma <hash> çalıştırarak tüm çalışmanızı kurtarabilirsiniz."
        ),
    },
    "FALLBACK_01": {
        "subtitle": "Güvenli Yönlendirme — Kapsam Kontrolü",
        "commands": [
            ("$ git-rescue --analyze-query", TEXT_MAIN),
            ("[INFO] Soru Git Rescue kapsamı dışında veya belirsiz.", AMBER_WARN),
            ("[SAFE] Güvenli fallback klibi seçildi: FALLBACK_01", BLUE_ACCENT),
            ("# Örnek: 'git reset --hard attım' veya 'merge conflict'", TEXT_MUTED),
        ],
        "note": "Kapsam dışı, çok kısa veya güvenlik filtresine takılan sorgularda sistem güvenli fallback'e geçer.",
        "warning": None,
        "diagram": "fallback",
        "transcript": (
            "Sorduğunuz soru Git Rescue eğitim kapsamı dışında, çok kısa veya güvenlik filtresine takılmış görünüyor.\n"
            "Lütfen sorunuzu 'git reset --hard yaptım nasıl kurtarırım?' veya 'merge conflict nasıl çözülür?' şeklinde netleştirin.\n"
            "Size en uygun eğitici klibi ve gerekçesini hemen paylaşacağım."
        ),
    },
    "WAITING_LOOP": {
        "subtitle": "JEV System One · Sorgu Analiz Ediliyor",
        "commands": [
            ("$ git-rescue --route --system-one", BLUE_ACCENT),
            ("[1/3] Deterministik ön katman taranıyor...", TEXT_MAIN),
            ("[2/3] Git Rescue kataloğu eşleştiriliyor...", BLUE_SOFT),
            ("[3/3] En uygun video klibi hazırlanıyor...", GREEN_OK),
        ],
        "note": "Soru analiz edilirken bekleme döngüsü kesintisiz oynatılır.",
        "warning": None,
        "diagram": "waiting",
        "transcript": (
            "Sorunuz Git Rescue System One yönlendirme motoru tarafından analiz ediliyor.\n"
            "Önce deterministik güvenlik ve anahtar kelime katmanı kontrol ediliyor, ardından en alakalı eğitim klibi seçiliyor."
        ),
    },
}


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts") / name,
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ]
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


FONT_TITLE = load_font("segoeuib.ttf", 34)
FONT_SUB = load_font("segoeui.ttf", 20)
FONT_BADGE = load_font("consolab.ttf", 18)
FONT_TERM = load_font("consola.ttf", 20)
FONT_TERM_BOLD = load_font("consolab.ttf", 20)
FONT_NOTE = load_font("segoeui.ttf", 19)
FONT_SMALL = load_font("consola.ttf", 16)


def draw_rounded_rect(draw: ImageDraw.ImageDraw, xy, radius: int, fill, outline=None, width: int = 1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_diagram(draw: ImageDraw.ImageDraw, diagram: str, progress: float) -> None:
    """Sağ panelde konuya özel Git branch / durum görselleştirmesi çizer."""
    px0, py0, px1, py1 = 820, 125, 1235, 560
    draw_rounded_rect(draw, (px0, py0, px1, py1), 14, PANEL_BG, BORDER, 2)
    draw.text((px0 + 22, py0 + 18), "GIT GÖRSELLEŞTİRME", font=FONT_SMALL, fill=BLUE_ACCENT)
    draw.line((px0 + 20, py0 + 48, px1 - 20, py0 + 48), fill=BORDER, width=1)

    cx = (px0 + px1) // 2
    cy = (py0 + py1) // 2 + 15

    if diagram == "waiting":
        # Dönen radar / nabız halkaları
        for i in range(3):
            r = 45 + i * 38 + int(8 * math.sin(progress * math.tau + i))
            color = BLUE_ACCENT if i == 0 else NAVY_LINE
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, width=3)
        angle = progress * math.tau * 2
        dx = int(math.cos(angle) * 115)
        dy = int(math.sin(angle) * 115)
        draw.line((cx, cy, cx + dx, cy + dy), fill=BLUE_ACCENT, width=4)
        draw.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=BLUE_ACCENT)
        draw.text((px0 + 95, py1 - 45), "JEV System One Aktif", font=FONT_SUB, fill=TEXT_MAIN)
        return

    if diagram == "fallback":
        draw.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), outline=AMBER_WARN, width=4)
        draw.text((cx - 10, cy - 22), "!", font=FONT_TITLE, fill=AMBER_WARN)
        draw.text((px0 + 65, py1 - 60), "Güvenli Fallback Koruması", font=FONT_SUB, fill=AMBER_WARN)
        return

    # Genel commit düğümleri çizimi (animasyonlu vurgu)
    nodes = [
        (px0 + 95, py0 + 135, "C1", BLUE_SOFT),
        (px0 + 205, py0 + 135, "C2", BLUE_SOFT),
        (px0 + 315, py0 + 135, "C3", GREEN_OK if diagram not in ("reset", "conflict") else AMBER_WARN),
    ]
    draw.line((nodes[0][0], nodes[0][1], nodes[2][0], nodes[2][1]), fill=NAVY_LINE, width=5)

    if diagram in ("branch", "merge", "conflict", "rebase"):
        # Üst/alt özellik dalı çizgisi
        bx1, by1 = px0 + 205, py0 + 255
        bx2, by2 = px0 + 315, py0 + 255
        draw.line((nodes[1][0], nodes[1][1], bx1, by1), fill=BLUE_ACCENT, width=4)
        draw.line((bx1, by1, bx2, by2), fill=BLUE_ACCENT, width=4)
        if diagram == "merge":
            draw.line((bx2, by2, nodes[2][0] + 45, nodes[2][1]), fill=GREEN_OK, width=4)
        nodes.append((bx1, by1, "F1", BLUE_ACCENT))
        nodes.append((bx2, by2, "F2", RED_ALERT if diagram == "conflict" else BLUE_ACCENT))

    active_idx = min(len(nodes) - 1, int(progress * len(nodes)))
    for idx, (nx, ny, label, col) in enumerate(nodes):
        r = 26 if idx == active_idx else 22
        fill_col = col if idx <= active_idx else PANEL_BG
        draw.ellipse((nx - r, ny - r, nx + r, ny + r), fill=fill_col, outline=col, width=3)
        draw.text((nx - 12, ny - 11), label, font=FONT_BADGE, fill=BG_DARK if idx <= active_idx else TEXT_MAIN)

    # Alt bilgi etiketi
    labels = {
        "init": ".git/ deposu hazır",
        "stage": "Working -> Stage -> Repo",
        "commit": "HEAD -> main (Yeni Commit)",
        "log": "main geçmişi izleniyor",
        "reset": "HEAD geri taşındı (--hard riskli!)",
        "revert": "Yeni ters commit eklendi (Güvenli)",
        "branch": "HEAD -> feature/login",
        "merge": "Dallar main üzerinde birleşti",
        "conflict": "Çakışma noktası işaretlendi",
        "rebase": "Commitler main ucuna taşındı",
        "stash": "Değişiklikler stash@{0} rafında",
        "remote": "local <-> origin/main",
        "recovery": "reflog -> kurtarma dalı",
    }
    caption = labels.get(diagram, "Git Rescue")
    draw.text((px0 + 24, py1 - 55), caption, font=FONT_SUB, fill=TEXT_MAIN)


def render_frame(clip: Dict[str, Any], script: Dict[str, Any], frame_idx: int, total_frames: int) -> Image.Image:
    progress = frame_idx / max(1, total_frames - 1)
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_DARK)
    draw = ImageDraw.Draw(img)

    # Üst Başlık Bandı
    draw.rectangle((0, 0, WIDTH, 92), fill=PANEL_BG)
    draw.line((0, 92, WIDTH, 92), fill=NAVY_LINE, width=3)
    draw.text((45, 16), clip["title"], font=FONT_TITLE, fill=TEXT_MAIN)
    draw.text((45, 58), script["subtitle"], font=FONT_SUB, fill=BLUE_SOFT)

    # Sağ üst rozetler
    badge_text = f"{clip['clip_id']}  |  {clip['category']}"
    draw_rounded_rect(draw, (860, 24, 1235, 66), 8, NAVY_LINE, BLUE_ACCENT, 1)
    draw.text((880, 34), badge_text, font=FONT_BADGE, fill=TEXT_MAIN)

    # Sol Terminal Penceresi
    tx0, ty0, tx1, ty1 = 45, 125, 790, 480
    draw_rounded_rect(draw, (tx0, ty0, tx1, ty1), 14, TERM_BG, BORDER, 2)
    draw.rectangle((tx0 + 2, ty0 + 2, tx1 - 2, ty0 + 38), fill=(20, 30, 52))
    for i, dot_col in enumerate([(239, 68, 68), (245, 158, 11), (16, 185, 129)]):
        draw.ellipse((tx0 + 18 + i * 22, ty0 + 13, tx0 + 30 + i * 22, ty0 + 25), fill=dot_col)
    draw.text((tx0 + 95, ty0 + 10), "git-rescue-terminal (eğitim simülasyonu)", font=FONT_SMALL, fill=TEXT_MUTED)

    commands = script["commands"]
    visible_lines = max(1, min(len(commands), int(progress * (len(commands) + 0.8)) + 1))
    y_cursor = ty0 + 58
    for line_text, line_col in commands[:visible_lines]:
        draw.text((tx0 + 22, y_cursor), line_text, font=FONT_TERM, fill=line_col)
        y_cursor += 46

    # Alt Açıklama ve Uyarı Kutusu
    draw_rounded_rect(draw, (45, 500, 790, 645), 12, PANEL_BG, BORDER, 2)
    draw.text((65, 516), script["note"], font=FONT_NOTE, fill=TEXT_MAIN)
    if script.get("warning"):
        draw_rounded_rect(draw, (65, 566, 770, 625), 8, (55, 22, 22), RED_ALERT, 2)
        draw.text((80, 583), script["warning"], font=FONT_SMALL, fill=AMBER_WARN)
    else:
        draw.text((65, 578), "İpucu: Gerçek depoda işlem öncesi 'git status' ile durumu doğrulayın.", font=FONT_SMALL, fill=BLUE_SOFT)

    # Sağ Görselleştirme Paneli
    draw_diagram(draw, script["diagram"], progress)

    # Alt İlerleme Çubuğu
    bar_y = 678
    draw.rectangle((45, bar_y, 1080, bar_y + 10), fill=PANEL_BG)
    fill_w = int(45 + (1080 - 45) * progress)
    draw.rectangle((45, bar_y, fill_w, bar_y + 10), fill=BLUE_ACCENT)

    dur = int(clip["duration_seconds"])
    cur_sec = min(dur, int(progress * dur))
    draw.text((1105, bar_y - 6), f"00:{cur_sec:02d} / 00:{dur:02d}", font=FONT_SMALL, fill=TEXT_MUTED)
    return img


def generate_clip_assets(clip: Dict[str, Any], ffmpeg_exe: str) -> bool:
    clip_id = clip["clip_id"]
    script = CLIP_SCRIPTS[clip_id]

    video_file = PROJECT_ROOT / clip["video_path"]
    transcript_file = PROJECT_ROOT / clip["transcript_path"]
    poster_file = PROJECT_ROOT / clip["poster_path"]

    video_file.parent.mkdir(parents=True, exist_ok=True)
    transcript_file.parent.mkdir(parents=True, exist_ok=True)
    poster_file.parent.mkdir(parents=True, exist_ok=True)

    # 1. Transkript
    transcript_file.write_text(script["transcript"].strip() + "\n", encoding="utf-8")

    # 2. Poster (temsili orta-son kare)
    total_frames = int(clip["duration_seconds"]) * FPS
    poster_frame = render_frame(clip, script, total_frames - 1, total_frames)
    poster_frame.save(poster_file, format="PNG")

    # 3. MP4 Video (imageio-ffmpeg üzerinden H.264)
    cmd = [
        ffmpeg_exe,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-crf", "24",
        "-preset", "ultrafast",
        str(video_file),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None
    for idx in range(total_frames):
        frame = render_frame(clip, script, idx, total_frames)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        print(f"[HATA] {clip_id} ffmpeg kodu {ret}", file=sys.stderr, flush=True)
        return False

    # 4. OpenCV ile gerçek MP4 doğrulaması
    cap = cv2.VideoCapture(str(video_file))
    ok = cap.isOpened()
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) if ok else 0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) if ok else 0
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) if ok else 0
    ret_read, _ = cap.read() if ok else (False, None)
    cap.release()

    valid = ok and ret_read and frame_count > 0 and w == WIDTH and h == HEIGHT and video_file.stat().st_size > 1000
    print(f"[{'OK' if valid else 'FAIL'}] {clip_id} -> {video_file.name} ({frame_count} kare, {w}x{h}, {video_file.stat().st_size} bayt)")
    return valid


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    clips: List[Dict[str, Any]] = manifest["clips"]
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"FFmpeg aracı: {ffmpeg_exe}")
    print(f"Toplam üretilecek klip: {len(clips)}")

    all_ok = True
    for clip in clips:
        if not generate_clip_assets(clip, ffmpeg_exe):
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
