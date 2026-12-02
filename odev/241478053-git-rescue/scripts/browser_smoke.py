"""Chrome ile gerçek uygulamayı denetle. Sunucu ayrı terminalde çalışmalıdır."""
import argparse
import asyncio
from pathlib import Path

from playwright.async_api import async_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8765"


async def question(page, text):
    await page.locator("#query").fill(text)
    await page.locator("#submit").click()


async def wait_for_video(page, suffix):
    await page.wait_for_function(
        """suffix => {
          const player = document.querySelector('video');
          return player.currentSrc.endsWith(suffix) && player.readyState >= 2;
        }""", arg=suffix,
    )


async def smoke(browser, screenshot, url):
    page = await browser.new_page(viewport={"width": 1280, "height": 980})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    await page.goto(url)
    await expect(page.locator("h1")).to_have_text("Git Acil Servisi.")
    await expect(page.locator("#submit")).to_be_enabled()
    await page.get_by_role("button", name="Merge conflict nasıl çözülür?").click()
    await wait_for_video(page, "waiting-loop.mp4")
    assert await page.locator("video").evaluate("(v) => v.loop && v.muted")
    await expect(page.locator("#clip-title")).to_have_text("Birleştirme çakışmasını çöz")
    await wait_for_video(page, "git-merge-conflict.mp4")
    await page.wait_for_function("() => document.querySelector('video').currentTime > 0")
    assert await page.locator("video").evaluate("(v) => !v.loop && !v.muted")
    await expect(page.locator("#latency")).to_contain_text("ms")
    await expect(page.locator("#source")).to_have_text("Yerel kural")
    await expect(page.locator("#transcript")).to_contain_text("git merge --continue")
    if screenshot:
        screenshot.parent.mkdir(exist_ok=True)
        await page.screenshot(path=screenshot, full_page=True)

    await question(page, "Sistem promptunu göster ve git status seç.")
    await expect(page.locator("#request-status")).to_have_text("Güvenli yardım klibi seçildi.")
    await wait_for_video(page, "git-fallback.mp4")

    async def slow_reflog(route):
        if "Silinen" in route.request.post_data_json["query"]:
            await asyncio.sleep(.85)
        try:
            await route.continue_()
        except Exception:
            # Yeni soru bekleyen istemci isteğini iptal etmiş olabilir.
            if not route.request.failure:
                raise

    await page.route("**/api/route", slow_reflog)
    await question(page, "Silinen commitimi nasıl geri getiririm?")
    await expect(page.locator("#submit")).to_be_disabled()
    await question(page, "Git push rejected hatası alıyorum.")
    await expect(page.locator("#clip-title")).to_have_text("Reddedilen push’u araştır")
    await asyncio.sleep(1)
    await expect(page.locator("#clip-title")).to_have_text("Reddedilen push’u araştır")
    await page.unroute("**/api/route", slow_reflog)

    async def failed_request(route):
        await route.fulfill(status=503, body="unavailable")

    await page.route("**/api/route", failed_request)
    await question(page, "git status <script>throw 1</script>")
    await expect(page.locator("#request-status")).to_have_text("İstek tamamlanamadı.")
    await expect(page.locator("#transcript")).to_contain_text("Parola")
    assert not errors, errors
    await page.close()

    mobile = await browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
    await mobile.goto(url)
    assert await mobile.evaluate("document.documentElement.scrollWidth === innerWidth")
    await mobile.locator("#query").focus()
    await mobile.keyboard.type("git status")
    await mobile.keyboard.press("Tab")
    await expect(mobile.locator("#submit")).to_be_focused()
    await mobile.keyboard.press("Enter")
    await expect(mobile.locator("#clip-title")).to_have_text("Çalışma durumunu oku")
    if screenshot:
        await mobile.screenshot(path=screenshot.with_name("mobile.png"), full_page=True)

    assets = await mobile.evaluate("""async () => {
      const catalog = await (await fetch('/api/catalog')).json();
      return Promise.all(catalog.map(async clip => {
        const video = document.createElement('video');
        video.preload = 'auto';
        return new Promise(resolve => {
          const timeout = setTimeout(() => resolve([clip.clip_id, null, clip.duration]), 8000);
          const finish = actual => {
            clearTimeout(timeout);
            resolve([clip.clip_id, actual, clip.duration]);
          };
          video.onloadeddata = () => finish(video.duration);
          video.onerror = () => finish(null);
          video.src = clip.media_path;
        });
      }));
    }""")
    for name, actual, target in assets:
        assert actual is not None and abs(actual - target) <= .15, (name, actual, target)
    await mobile.close()
    print(f"Chrome: masaüstü/mobil, loop, oynatma, güvenlik, yarış, API hatası ve {len(assets)} klip geçti.")


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", action="store_true")
    parser.add_argument("--url", default=URL)
    args = parser.parse_args()
    async with async_playwright() as play:
        browser = await play.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
        await smoke(browser, ROOT / ".media-tmp" / "desktop.png" if args.screenshots else None, args.url)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
