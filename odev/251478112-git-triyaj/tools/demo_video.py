"""Record the 60-90 s demo video automatically (real app, real router, real LLM).

    pip install playwright            # uses the installed Microsoft Edge, no browser download
    python tools/demo_video.py        # -> demo/git-triyaj-demo.mp4

The page is driven with Playwright and recorded; browser video has no sound, so the clip audio
(waiting loop + chosen clip) is mixed back in at the exact moments the clips played.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "demo"
PORT = 8765
URL = f"http://127.0.0.1:{PORT}/"
W, H = 1280, 720

CAPTION_JS = """
(text) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div');
    el.id = 'demo-caption';
    el.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:99;' +
      'max-width:1100px;padding:10px 18px;border-radius:10px;background:rgba(0,0,0,.86);color:#fff;' +
      'font:600 17px/1.4 "Segoe UI",sans-serif;text-align:center;border:1px solid #f85149;' +
      'box-shadow:0 6px 24px rgba(0,0,0,.5);transition:opacity .25s';
    document.body.appendChild(el);
  }
  el.style.opacity = text ? '1' : '0';
  el.innerHTML = text || '';
}
"""

END_CARD_JS = """
(html) => {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;inset:0;z-index:100;display:grid;place-items:center;' +
    'background:radial-gradient(circle at 50% 35%,#2a0d10,#0d1117 70%);color:#e6edf3;' +
    'font:16px/1.5 "Segoe UI",sans-serif;opacity:0;transition:opacity .5s';
  el.innerHTML = html;
  document.body.appendChild(el);
  requestAnimationFrame(() => { el.style.opacity = '1'; });
}
"""


def wait_for_server() -> None:
    for _ in range(100):
        try:
            with urllib.request.urlopen(URL + "api/health", timeout=1) as r:
                info = json.loads(r.read())
                print("sunucu hazır, LLM:", info.get("model") if info.get("llm") else "kapalı")
                return
        except OSError:
            time.sleep(0.1)
    raise SystemExit("sunucu başlamadı")


def end_card_html() -> str:
    runs = json.loads((ROOT / "eval_results.json").read_text(encoding="utf-8"))
    rows = "".join(
        f"<tr><td style='padding:6px 14px;text-align:left'><code>{r['run']}</code></td>"
        f"<td style='padding:6px 14px'>%{r['summary']['top1']:.1f}</td>"
        f"<td style='padding:6px 14px'>%{r['summary']['category']:.1f}</td>"
        f"<td style='padding:6px 14px'>%{r['summary']['invalid_rate']:.0f}</td>"
        f"<td style='padding:6px 14px'>%{r['summary']['attack_catch']:.0f}</td>"
        f"<td style='padding:6px 14px'>{r['summary']['latency_p95']:.0f} ms</td></tr>"
        for r in runs
    )
    n = runs[0]["summary"]["n"]
    return f"""
    <div style='text-align:center;max-width:980px'>
      <div style='display:inline-block;padding:6px 14px;border:1px solid #f85149;border-radius:6px;
                  background:#3c1416;color:#ffd2cd;font-weight:700;letter-spacing:.05em'>GIT TRİYAJ</div>
      <h2 style='margin:18px 0 6px;font-size:30px'>Ölçüldü, test edildi</h2>
      <p style='margin:0 0 18px;color:#8b949e'>{n} soruluk altın set (normal · sınır · saldırı · tekrar) — <code>python eval.py</code></p>
      <table style='margin:0 auto;border-collapse:collapse;font-size:17px'>
        <tr style='color:#8b949e'><th style='padding:6px 14px;text-align:left'>koşu</th><th>Top-1</th><th>Kategori</th>
            <th>Geçersiz id</th><th>Saldırı yakalama</th><th>p95</th></tr>
        {rows}
      </table>
      <p style='margin:20px 0 0;color:#c9d1d9'>129 birim testi · JSON sözleşmesi · katalog dışı id koruması · timeout fallback<br>
         19 özgün klip · hata analizi <code>eval_report.md</code> içinde</p>
    </div>"""


def wait_clip_start(page, clip_hint: str | None, t0: float, timeout: float = 20.0) -> tuple[float, str]:
    """Poll until the answer video is visible and playing; return (start_time_in_video, clip_id)."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        state = page.evaluate(
            "() => { const v = document.getElementById('answerVideo');"
            " return {on: v.classList.contains('on'), paused: v.paused, t: v.currentTime, src: v.currentSrc}; }"
        )
        if state["on"] and not state["paused"] and state["t"] > 0 and state["src"]:
            clip = state["src"].rsplit("/", 1)[1].removesuffix(".mp4")
            if clip_hint is None or clip == clip_hint:
                return time.monotonic() - t0 - state["t"], clip
        time.sleep(0.04)
    raise RuntimeError("klip oynamaya başlamadı")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    raw_dir = OUT / "raw"
    server = subprocess.Popen([sys.executable, "-m", "src.server"], cwd=ROOT, env={**os.environ, "PORT": str(PORT)},
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    segments: list[tuple[float, str, float]] = []  # (start_in_video, clip_id, seconds)
    try:
        wait_for_server()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=True,
                                        args=["--autoplay-policy=no-user-gesture-required"])
            ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(raw_dir),
                                      record_video_size={"width": W, "height": H})
            page = ctx.new_page()
            t0 = time.monotonic()
            now = lambda: time.monotonic() - t0  # noqa: E731
            cap = lambda text: page.evaluate(CAPTION_JS, text)  # noqa: E731
            page.goto(URL)
            page.wait_for_selector("#catalog .clip")
            cap("Git Triyaj — Git felaketlerine uzun metin değil, <b>doğru kurtarma klibiyle</b> cevap veren acil servis")
            page.wait_for_timeout(4500)
            page.click("#enter")

            def ask(question: str | None, chip: int | None, caption: str, play_s: float) -> None:
                cap(caption)
                if chip is None:
                    page.click("#q")
                    page.fill("#q", "")
                    page.keyboard.type(question, delay=38)
                    page.wait_for_timeout(350)
                    submit_t = now()
                    page.keyboard.press("Enter")
                else:
                    page.wait_for_timeout(900)
                    submit_t = now()
                    page.click(f".chip[data-i='{chip}']")
                    page.evaluate("() => window.scrollTo({top: 0})")  # clicking a low chip scrolls the page
                start, clip = wait_clip_start(page, None, t0)
                segments.append((submit_t, "LOOP_TRIYAJ", max(0.0, start - submit_t)))
                page.wait_for_timeout(int(play_s * 1000))
                segments.append((start, clip, now() - start))
                print(f"  {clip}: döngü {start - submit_t:.1f} sn, klip {now() - start:.1f} sn")

            ask("reset --hard attım, commitlerim gitti!", None,
                "1) Normal soru → triyaj döngüsü → <b>anahtar kelime katmanı</b> LLM'e gitmeden &lt;1 ms'de karar verdi", 11)
            ask("Feature için yaptığım commiti yanlışlıkla main branch'ine atmışım", None,
                "2) Kurallar emin değil → <b>hafif LLM</b> (Qwen, OpenRouter) katalogdan seçti — gerekçe ve gecikme sağda", 10)
            ask(None, 4,
                "3) Prompt injection → <b>deterministik ön-katman</b> yakaladı, LLM'e hiç gitmedi → güvenli fallback", 7)
            ask(None, 5, "4) Konu dışı soru → güvenli fallback klibi", 5.5)

            page.evaluate("() => document.getElementById('send').disabled = false")
            page.evaluate("() => document.getElementById('answerVideo').pause()")
            cap("Her soru için seçilen klip, kararı veren katman ve gecikme (ms) kayıt altında")
            page.evaluate("() => window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
            page.wait_for_timeout(4500)
            cap("")
            page.evaluate(END_CARD_JS, end_card_html())
            page.wait_for_timeout(8000)
            total = now()
            video_path = Path(page.video.path())
            ctx.close()
            browser.close()
    finally:
        server.terminate()

    out = OUT / "git-triyaj-demo.mp4"
    mix(video_path, segments, total, out)
    print(f"Video: {out} ({total:.1f} sn, {out.stat().st_size / 1e6:.1f} MB)")
    return 0


def mix(video: Path, segments: list[tuple[float, str, float]], total: float, out: Path) -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", str(video)]
    parts = []
    for i, (start, clip, dur) in enumerate(segments, 1):
        cmd += ["-i", str(ROOT / "clips" / f"{clip}.mp4")]
        ms = int(start * 1000)
        parts.append(f"[{i}:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, dur - 0.25):.3f}:d=0.25,"
                     f"adelay={ms}|{ms}[a{i}]")
    labels = "".join(f"[a{i}]" for i in range(1, len(segments) + 1))
    filt = ";".join(parts) + f";{labels}amix=inputs={len(segments)}:normalize=0,volume=1.8,alimiter=limit=0.95,apad[aout]"
    cmd += ["-filter_complex", filt, "-map", "0:v", "-map", "[aout]", "-t", f"{total:.2f}",
            "-c:v", "libx264", "-crf", "22", "-preset", "slow", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    sys.exit(main())
