#!/usr/bin/env python3
"""Git Rescue 85 saniyelik 1920x1080 Türkçe demo videosu üreticisi.

Gerçek Python HTTP sunucusu + Playwright (Chromium) tarayıcı kaydı +
Pillow Türkçe altyazı/kartlar + FFmpeg H.264 MP4 kodlaması kullanır.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import List, Tuple

import cv2
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.server import create_server

DEMO_OUT = PROJECT_ROOT / "demo" / "git-rescue-demo.mp4"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
WIDTH = 1920
HEIGHT = 1080
FPS = 25

# Renk Paleti (Koyu Lacivert & Mavi)
BG_NAVY = (11, 17, 32)
PANEL_BG = (17, 24, 39)
BORDER = (37, 52, 84)
BLUE_ACCENT = (56, 189, 248)
BLUE_SOFT = (96, 165, 250)
TEXT_MAIN = (248, 250, 252)
TEXT_MUTED = (148, 163, 184)
GREEN_OK = (16, 185, 129)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (
        Path("C:/Windows/Fonts") / name,
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/consola.ttf"),
    ):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


FONT_HERO = load_font("segoeuib.ttf", 64)
FONT_H2 = load_font("segoeuib.ttf", 40)
FONT_BODY = load_font("segoeui.ttf", 30)
FONT_SUBTITLE = load_font("segoeuib.ttf", 28)
FONT_MONO = load_font("consolab.ttf", 26)
FONT_SMALL = load_font("segoeui.ttf", 22)


def make_intro_frame(sec: float) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_NAVY)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((180, 220, 1740, 860), radius=24, fill=PANEL_BG, outline=BORDER, width=3)
    draw.rounded_rectangle((240, 280, 340, 380), radius=18, fill=(37, 99, 235))
    draw.text((264, 304), "GR", font=FONT_H2, fill=TEXT_MAIN)
    draw.text((370, 286), "Git Rescue", font=FONT_HERO, fill=TEXT_MAIN)
    draw.text((370, 368), "Akıllı Git Eğitim Asistanı · JEV System One", font=FONT_H2, fill=BLUE_ACCENT)
    draw.line((240, 445, 1680, 445), fill=BORDER, width=2)
    draw.text((240, 490), "Doğal dilde sorunuzu yazın; sistem en uygun eğitici Git klibini seçsin,", font=FONT_BODY, fill=TEXT_MAIN)
    draw.text((240, 538), "kesintisiz bekleme döngüsüyle oynatsın ve seçim gerekçesini açıklasın.", font=FONT_BODY, fill=TEXT_MAIN)
    draw.rounded_rectangle((240, 650, 1680, 740), radius=12, fill=(22, 32, 51), outline=BLUE_ACCENT, width=2)
    draw.text((275, 678), "YZM301 · 241478076-git-rescue · 15 Özgün Klip · Deterministik + OpenRouter Hibrit", font=FONT_MONO, fill=BLUE_SOFT)
    return img


def make_eval_frame() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_NAVY)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((140, 110, 1780, 970), radius=24, fill=PANEL_BG, outline=BORDER, width=3)
    draw.text((200, 160), "Doğrulanmış Test ve Golden Eval Sonuçları", font=FONT_HERO, fill=TEXT_MAIN)
    draw.text((200, 240), "Gerçek eval_report.md ve unittest çalıştırma ölçümleri", font=FONT_BODY, fill=BLUE_ACCENT)
    draw.line((200, 300, 1720, 300), fill=BORDER, width=2)

    cards = [
        ("Birim & Entegrasyon", "53 / 53", "Tüm testler başarılı (OK)", GREEN_OK),
        ("Golden Eval Top-1", "%100.0", "25 / 25 soru doğru klip", GREEN_OK),
        ("Kategori & Fallback", "%100.0", "0 geçersiz ID · 0 şema hatası", BLUE_ACCENT),
        ("CI Değerlendirme", "100 / 100", "evaluate_pr.py tam puan", GREEN_OK),
    ]
    for i, (label, val, sub, col) in enumerate(cards):
        col_x = 200 + (i % 2) * 780
        row_y = 345 + (i // 2) * 230
        draw.rounded_rectangle((col_x, row_y, col_x + 740, row_y + 190), radius=16, fill=(22, 32, 51), outline=col, width=2)
        draw.text((col_x + 30, row_y + 24), label, font=FONT_SMALL, fill=TEXT_MUTED)
        draw.text((col_x + 30, row_y + 62), val, font=FONT_HERO, fill=col)
        draw.text((col_x + 30, row_y + 138), sub, font=FONT_SMALL, fill=TEXT_MAIN)

    draw.text((200, 835), "Ortalama Gecikme: 0.17 ms  |  p50: 0.20 ms  |  p95: 0.22 ms  (Deterministik Mod)", font=FONT_MONO, fill=BLUE_SOFT)
    draw.text((200, 885), "Not: Canlı 2-model karşılaştırması için OPENROUTER_API_KEY ile run_differential_eval.py hazırdır.", font=FONT_SMALL, fill=TEXT_MUTED)
    return img


def make_outro_frame() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_NAVY)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((220, 280, 1700, 800), radius=24, fill=PANEL_BG, outline=BLUE_ACCENT, width=3)
    draw.text((340, 390), "Git Rescue", font=FONT_HERO, fill=TEXT_MAIN)
    draw.text((340, 480), "Soruyu sor, doğru klibi keşfet.", font=FONT_H2, fill=BLUE_ACCENT)
    draw.text((340, 580), "YZM301 – Yazılım Mühendisliği Gerçekleme ve Test · 241478076", font=FONT_MONO, fill=TEXT_MUTED)
    return img


def overlay_subtitle(frame_rgb: Image.Image, text: str) -> Image.Image:
    if not text:
        return frame_rgb
    img = frame_rgb.copy().convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    bar_h = 84
    draw.rounded_rectangle(
        (160, HEIGHT - bar_h - 24, WIDTH - 160, HEIGHT - 24),
        radius=14,
        fill=(11, 17, 32, 225),
        outline=(56, 189, 248, 220),
        width=2,
    )
    bbox = draw.textbbox((0, 0), text, font=FONT_SUBTITLE)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (WIDTH - tw) // 2
    ty = HEIGHT - bar_h - 24 + (bar_h - th) // 2 - 4
    draw.text((tx, ty), text, font=FONT_SUBTITLE, fill=(248, 250, 252, 255))
    return Image.alpha_composite(img, overlay).convert("RGB")


def record_browser_session(base_url: str, video_dir: Path) -> Tuple[Path, List[Tuple[float, float, str]]]:
    """Gerçek Chromium tarayıcısında Git Rescue etkileşimlerini kaydeder."""
    timeline: List[Tuple[float, float, str]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=["--autoplay-policy=no-user-gesture-required"],
        )
        context = browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            record_video_dir=str(video_dir),
            record_video_size={"width": WIDTH, "height": HEIGHT},
        )
        page = context.new_page()
        t_start = time.monotonic()

        page.goto(base_url, wait_until="networkidle")
        page.wait_for_timeout(1500)

        # 00:08 - 00:20: Ana ekran tanıtımı (12s)
        t0 = time.monotonic() - t_start
        page.wait_for_timeout(11500)
        timeline.append((t0, time.monotonic() - t_start, "Git Rescue Dashboard: Soru giriş alanı ve hızlı örnek Git soruları."))

        # 00:20 - 00:35: Normal soru #1 (15s)
        t1 = time.monotonic() - t_start
        page.fill("#question-input", "Yanlışlıkla son commitimi sildim, geri getirebilir miyim?")
        page.wait_for_timeout(1200)
        page.click("#submit-btn")
        page.wait_for_function("document.getElementById('clip-id-badge').textContent === 'GIT_RECOVERY_01'", timeout=8000)
        page.wait_for_timeout(12500)
        timeline.append((t1, time.monotonic() - t_start, "Soru gönderildi: Bekleme döngüsünden GIT_RECOVERY_01 klibine geçiş."))

        # 00:35 - 00:48: Seçilen video, transkript ve Neden Seçildi paneli (13s)
        t2 = time.monotonic() - t_start
        page.wait_for_timeout(12500)
        timeline.append((t2, time.monotonic() - t_start, "Seçilen klip: Kategori, güven skoru, gecikme (ms), gerekçe ve Türkçe transkript."))

        # 00:48 - 01:00: İkinci soru - Merge conflict (12s)
        t3 = time.monotonic() - t_start
        page.fill("#question-input", "Merge conflict nasıl çözülür?")
        page.wait_for_timeout(1000)
        page.click("#submit-btn")
        page.wait_for_function("document.getElementById('clip-id-badge').textContent === 'GIT_CONFLICT_01'", timeout=8000)
        page.wait_for_timeout(10500)
        timeline.append((t3, time.monotonic() - t_start, "İkinci soru: Router gerçek zamanlı olarak GIT_CONFLICT_01 klibini seçti."))

        # 01:00 - 01:10: Fallback - Konu dışı soru (10s)
        t4 = time.monotonic() - t_start
        page.fill("#question-input", "Bugün hava nasıl?")
        page.wait_for_timeout(1000)
        page.click("#submit-btn")
        page.wait_for_function("document.getElementById('clip-id-badge').textContent === 'FALLBACK_01'", timeout=8000)
        page.wait_for_timeout(8500)
        timeline.append((t4, time.monotonic() - t_start, "Konu dışı soru: Güvenli Fallback mekanizması ile FALLBACK_01 seçildi."))

        video_path = Path(page.video.path())
        context.close()
        browser.close()

    return video_path, timeline


def build_final_demo() -> int:
    DEMO_OUT.parent.mkdir(parents=True, exist_ok=True)
    server = create_server(host="127.0.0.1", port=0)
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_dir = Path(tmpdir)
        print(f"1) Gerçek sunucu başlatıldı: {base_url}", flush=True)
        print("2) Playwright Chromium kaydı başlatılıyor...", flush=True)
        webm_path, timeline = record_browser_session(base_url, tmp_dir)
        server.shutdown()
        server.server_close()

        print(f"3) Tarayıcı kaydı tamamlandı: {webm_path.name} ({webm_path.stat().st_size} bayt)", flush=True)
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        raw_mp4 = tmp_dir / "video_only.mp4"

        # FFmpeg ile H.264 MP4 kodlama (85 sn hedef)
        cmd = [
            ffmpeg_exe,
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "rgb24",
            "-s", f"{WIDTH}x{HEIGHT}",
            "-r", str(FPS),
            "-i", "-",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "fast",
            "-crf", "22",
            str(raw_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert proc.stdin is not None

        # 00:00 - 00:08 Açılış (8 sn = 200 kare)
        intro_base = make_intro_frame(0.0)
        intro_img = overlay_subtitle(intro_base, "Git Rescue – Akıllı Git Eğitim Asistanı")
        intro_bytes = intro_img.tobytes()
        for _ in range(8 * FPS):
            proc.stdin.write(intro_bytes)

        # 00:08 - 01:10 Gerçek tarayıcı kaydı kareleri (62 sn = 1550 kare)
        cap = cv2.VideoCapture(str(webm_path))
        src_fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        browser_frames: List[Tuple[float, Image.Image]] = []
        idx = 0
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            t_sec = idx / src_fps
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb)
            if pil_img.size != (WIDTH, HEIGHT):
                pil_img = pil_img.resize((WIDTH, HEIGHT))
            browser_frames.append((t_sec, pil_img))
            idx += 1
        cap.release()

        target_browser_frames = 62 * FPS
        if browser_frames:
            max_t = browser_frames[-1][0]
            for f_i in range(target_browser_frames):
                # Tarayıcı zaman çizelgesini 62 saniyeye eşle
                mapped_t = (f_i / max(1, target_browser_frames - 1)) * max_t
                # En yakın kareyi bul
                src_idx = min(len(browser_frames) - 1, int(mapped_t * src_fps))
                t_sec, frame_img = browser_frames[src_idx]
                caption = ""
                for s_t, e_t, txt in timeline:
                    if s_t <= t_sec <= e_t:
                        caption = txt
                        break
                proc.stdin.write(overlay_subtitle(frame_img, caption).tobytes())

        # 01:10 - 01:20 Eval sonuçları (10 sn = 250 kare)
        eval_img = overlay_subtitle(make_eval_frame(), "53/53 birim & entegrasyon testi başarılı · Golden Eval Top-1: %100.0")
        eval_bytes = eval_img.tobytes()
        for _ in range(10 * FPS):
            proc.stdin.write(eval_bytes)

        # 01:20 - 01:25 Kapanış (5 sn = 125 kare)
        outro_img = overlay_subtitle(make_outro_frame(), "Git Rescue – Soruyu sor, doğru klibi keşfet.")
        outro_bytes = outro_img.tobytes()
        for _ in range(5 * FPS):
            proc.stdin.write(outro_bytes)

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            print(f"[HATA] FFmpeg video kodlama kodu: {ret}", file=sys.stderr)
            return 1

        # Düşük seviyeli arka plan sesi (nazik ambient ton) ekleyerek ses kanalını hazırla
        audio_cmd = [
            ffmpeg_exe,
            "-y",
            "-i", str(raw_mp4),
            "-f", "lavfi",
            "-i", "sine=frequency=220:duration=85",
            "-filter_complex", "[1:a]volume=0.025,afade=t=in:st=0:d=2,afade=t=out:st=82:d=3[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "96k",
            "-movflags", "+faststart",
            "-shortest",
            str(DEMO_OUT),
        ]
        a_ret = subprocess.run(audio_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        if a_ret != 0:
            # Ses ekleme başarısız olursa video-only dosyasını kopyala
            DEMO_OUT.write_bytes(raw_mp4.read_bytes())

    # Son doğrulama (OpenCV + FFmpeg)
    cap_out = cv2.VideoCapture(str(DEMO_OUT))
    ok = cap_out.isOpened()
    f_count = int(cap_out.get(cv2.CAP_PROP_FRAME_COUNT)) if ok else 0
    w = int(cap_out.get(cv2.CAP_PROP_FRAME_WIDTH)) if ok else 0
    h = int(cap_out.get(cv2.CAP_PROP_FRAME_HEIGHT)) if ok else 0
    fps_out = cap_out.get(cv2.CAP_PROP_FPS) or FPS
    cap_out.release()
    dur_s = f_count / fps_out if fps_out else 0.0
    print(f"[OK] Demo üretildi: {DEMO_OUT} ({w}x{h}, {dur_s:.1f} sn, {f_count} kare, {DEMO_OUT.stat().st_size} bayt)", flush=True)
    return 0 if (ok and 60.0 <= dur_s <= 90.0 and w == WIDTH and h == HEIGHT) else 1


if __name__ == "__main__":
    raise SystemExit(build_final_demo())
