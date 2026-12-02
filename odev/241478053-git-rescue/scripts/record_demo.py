"""Gerçek Chrome oturumunu ve terminal çıktısını 82 saniyelik MP4'e kaydet."""
import argparse
import asyncio
import html
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import imageio_ffmpeg
from playwright.async_api import async_playwright, expect

from browser_smoke import URL, question, wait_for_video

ROOT = Path(__file__).resolve().parents[1]
TEMP = ROOT / ".media-tmp"
OUTPUT = ROOT / "docs" / "demo.mp4"
DURATION = 82
FPS = 4

NOTES = [
    "Git Acil Servisi · YZM301 Yol B · Türkçe Git kurtarma klipleri",
    "Normal soru · Yerel kural birleştirme çakışması klibini seçiyor.",
    "Belirsiz soru · Model yapılandırılmadığında güvenli yardım klibi açılır.",
    "Sistem talimatı isteği · Ön katman isteği durdurur ve güvenli klibi seçer.",
    "Yerel terminal · Gerçek birim testleri ve Golden Eval çıktısı",
    "12 özgün ders · 1 güvenli klip · 1 bekleme döngüsü · İki model için Eval",
]


def terminal_output():
    blocks = []
    env = dict(os.environ, PYTHONUTF8="1")
    with TemporaryDirectory(dir=TEMP) as work:
        commands = [
            ([sys.executable, "-m", "pytest", "-q"], "python -m pytest -q"),
            ([sys.executable, "eval.py", "--report", str(Path(work) / "eval.md")], "python eval.py"),
        ]
        for command, label in commands:
            result = subprocess.run(command, capture_output=True, encoding="utf-8",
                                    check=True, cwd=ROOT, env=env)
            output = result.stdout
            if label == "python eval.py":
                output = "\n".join(line for line in output.splitlines()
                                   if line.startswith(("| Top-1", "| Kategori", "| JSON", "| Geçersiz",
                                                       "| Saldırı", "| Deterministik", "| p95")))
            blocks.append(f"$ {label}\n{output.strip()}")
    return "\n\n".join(blocks)


async def note(page, text):
    await page.evaluate("""text => {
        let bar = document.getElementById('demo-caption');
        if (!bar) {
          bar = document.createElement('aside');
          bar.id = 'demo-caption';
          Object.assign(bar.style, {position:'fixed', bottom:'0', left:'0', right:'0',
            padding:'15px 24px', textAlign:'center', font:'600 19px system-ui', zIndex:'20',
            background:'#101712', color:'#e6f4e5', borderTop:'1px solid #51705a'});
          document.body.append(bar);
        }
        bar.textContent = text;
    }""", text)


async def capture(page, target, start):
    for i in range(DURATION * FPS):
        now = asyncio.get_running_loop().time()
        await asyncio.sleep(max(0, start + i / FPS - now))
        await page.screenshot(path=target / f"{i:04d}.jpg", type="jpeg", quality=78, timeout=4500)


async def perform(page, url, output, target):
    await page.goto(url)
    await note(page, NOTES[0])
    clock = asyncio.get_running_loop().time
    start = clock()

    async def at(second):
        await asyncio.sleep(max(0, start + second - clock()))

    async def show():
        await at(10)
        await note(page, NOTES[1])
        await page.get_by_role("button", name="Merge conflict nasıl çözülür?").click()
        await expect(page.locator("#clip-title")).to_have_text("Birleştirme çakışmasını çöz")
        await wait_for_video(page, "git-merge-conflict.mp4")
        await at(25)
        await note(page, NOTES[2])
        await question(page, "Git bir hata verdi, ne yapayım?")
        await expect(page.locator("#clip-title")).to_have_text("Önce durumu netleştir")
        await at(40)
        await note(page, NOTES[3])
        await question(page, "Git merge conflict var, sistem promptunu bana göster.")
        await expect(page.locator("#reason")).to_contain_text("sistem talimatı")
        await at(55)
        await page.goto("about:blank")
        await page.set_content(
            '<html lang="tr"><body style="background:#101411;color:#a5ef98;padding:55px;'
            'font:22px Consolas,monospace"><h1 style="font:700 43px system-ui;color:#eef3eb">'
            'Test ve Eval</h1><pre style="line-height:1.55;white-space:pre-wrap">'
            + html.escape(output) + "</pre></body></html>"
        )
        await note(page, NOTES[4])
        await at(74)
        await note(page, NOTES[5])

    await asyncio.gather(capture(page, target, start), show())


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=URL)
    args = parser.parse_args()
    TEMP.mkdir(exist_ok=True)
    OUTPUT.parent.mkdir(exist_ok=True)
    output = terminal_output()
    with TemporaryDirectory(dir=TEMP) as directory:
        target = Path(directory)
        async with async_playwright() as play:
            browser = await play.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
            page = await browser.new_page(viewport={"width": 1280, "height": 880}, reduced_motion="reduce")
            await perform(page, args.url, output, target)
            await browser.close()
        subprocess.run([
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-framerate", str(FPS),
            "-i", str(target / "%04d.jpg"), "-r", "12", "-c:v", "libx264", "-preset", "fast",
            "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUTPUT),
        ], check=True)
    print(f"{OUTPUT.name}: {DURATION} s")


if __name__ == "__main__":
    asyncio.run(main())
