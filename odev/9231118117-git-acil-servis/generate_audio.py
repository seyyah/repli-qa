"""Gerçek Edge TTS seslerini üretir; ağ erişimi gerektirir."""
import asyncio, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".ttsdeps"))
import edge_tts

AUDIO_SCRIPTS = {
 "GIT_REFLOG_01":"Kaybolan commit için önce git reflog komutuyla referans geçmişini inceleyin. Doğru noktayı bulduktan sonra yeni bir dal oluşturarak güvenle geri dönün.",
 "GIT_RESET_01":"Yanlış reset hard yaptıysanız yeni komut yazmadan önce reflog ile eski HEAD değerini bulun. Kurtarmayı kendi dalınızda doğrulayın.",
 "GIT_REVERT_01":"Paylaşılan bir commit için geçmişi yeniden yazmak yerine git revert kullanın. Bu işlem ters değişikliği yeni ve izlenebilir bir commit olarak ekler.",
 "GIT_CONFLICT_01":"Merge conflict durumunda çatışma işaretlerini okuyun, doğru içeriği seçin, dosyayı kaydedin ve çözümü test ederek commit edin.",
 "GIT_STASH_01":"Yarım kalan değişiklikleri branch değiştirmeden önce git stash ile saklayın. Döndüğünüzde stash pop ile geri alıp sonucu kontrol edin.",
 "GIT_BRANCH_01":"Yanlış branch üzerinde çalıştıysanız panik yapmayın. Değişiklikleri güvenli bir branch'e taşıyın ve hedef branch'i doğrulayın.",
 "GIT_CHERRY_01":"Başka branch'ten yalnızca bir commit gerekiyorsa commit kimliğini doğrulayın ve git cherry-pick ile taşıyın. Ardından testleri çalıştırın.",
 "GIT_FORCE_01":"Force push paylaşılan geçmişi bozabilir. Önce remote durumu inceleyin, ekip arkadaşlarınızla iletişim kurun ve mümkünse force-with-lease kullanın.",
 "GIT_REMOTE_01":"Push sorunu için git remote -v ile origin adresini kontrol edin. Doğru depo ve yetkiyle çalıştığınızı doğrulamadan URL değiştirmeyin.",
 "GIT_COMMIT_01":"Son commit mesajını düzeltmek için git commit amend kullanabilirsiniz. Commit çoktan paylaşılmışsa geçmişi değiştirmeden önce ekibinizle anlaşın.",
 "GIT_IGNORE_01":"Gizli dosyaları gitignore'a ekleyin. Daha önce izlenmiş bir dosyayı yalnızca ignore etmek yetmez; izleme listesinden güvenle çıkarmalısınız.",
 "GIT_LOG_01":"Geçmişi anlamak için git log ile commit sırasını inceleyin. Kısa kimlik, yazar ve mesaj bilgisi doğru kurtarma adımını seçmenize yardım eder.",
 "GIT_SAFE_01":"Bu istek için güvenli bir yönlendirme yok. Komut çalıştırmadan önce depo durumunu, branch'i ve yedeğinizi kontrol edin.",
 "WAITING_LOOP":"Seçiliyor.",
}

async def main():
    output = ROOT / "assets" / "audio"; output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for clip_id, text in AUDIO_SCRIPTS.items():
        filename = f"{clip_id}.mp3"; target = output / filename
        await edge_tts.Communicate(text, voice="tr-TR-EmelNeural", rate="-5%").save(str(target))
        if target.stat().st_size < 1000: raise RuntimeError(f"Geçersiz küçük ses dosyası: {target}")
        manifest[clip_id] = {"file": f"assets/audio/{filename}", "transcript": text}
        print(f"oluşturuldu: {target} ({target.stat().st_size} bayt)")
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__": asyncio.run(main())
