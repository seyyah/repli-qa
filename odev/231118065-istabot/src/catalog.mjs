import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const archive = new URL('../../../examples/akademi-lab/', import.meta.url);
const source = readFileSync(new URL('index.html', archive), 'utf8');
const catalogBlock = source.match(/<script\b[^>]*\bid="catalog-data"[^>]*>([\s\S]*?)<\/script>/);
const originals = new Map(JSON.parse(catalogBlock[1]).clips.map(clip => [clip.id, clip]));

function clip(id, title, category, description, example = null) {
  const original = originals.get(id);
  if (!original) throw new Error(`Klip arşivde bulunamadı: ${id}`);
  return {
    id, title, category, description, example,
    video: `/archive/${original.video}`,
    poster: original.poster ? `/archive/${original.poster}` : null,
    transcript: original.transcript,
  };
}

export const wait = clip('hadi-oglum', 'Bekleme döngüsü', 'bekleme', 'Soru değerlendirilirken oynatılır.');

export const topics = [
  clip('EG04', 'Sınır değer', 'sinir-deger', 'Alt ya da üst sınırın hemen yanındaki değerleri dene.', {
    input: 'En az 8 karakter isteyen parola alanına 7, 8 ve 9 karakter gir.',
    expected: '7 karakter reddedilir. 8 ve 9 karakter uzunluk kontrolünden geçer.',
    next: 'Üst uzunluk sınırı varsa bir altını, tam sınırı ve bir üstünü de dene.',
  }),
  clip('KE08', 'Eşdeğer bölgeleme', 'esdeger-bolgeleme', 'Aynı davranışı beklediğin değerleri gruplandır ve her gruptan bir örnek seç.', {
    input: '18–65 yaş aralığı kabul ediliyorsa 12, 40 ve 80 yaşlarını dene.',
    expected: '40 kabul edilir. 12 ve 80 geçerli aralığın dışında kalır.',
    next: 'Boş ve sayı olmayan girdiler için ayrı gruplar tanımla.',
  }),
  clip('HG02', 'Regresyon', 'regresyon', 'Değişiklikten sonra önceki davranışı ve yakın akışları tekrar kontrol et.', {
    input: 'İndirim güncellemesinden sonra indirimsiz ve indirimli iki sepeti ödemeye götür.',
    expected: 'İndirimsiz toplam değişmez. İndirim ilgili sepete bir kez uygulanır.',
    next: 'Daha önce düzeltilen çift indirim hatasının geri dönmediğini kontrol et.',
  }),
  clip('HG01', 'Negatif test', 'negatif-test', 'Geçersiz bir işlemde sistemin beklenen hata davranışını kontrol et.', {
    input: 'Geçerli kullanıcı adı ve yanlış parola ile giriş yapmayı dene.',
    expected: 'Giriş reddedilir. Oturum açılmaz ve anlaşılır bir hata gösterilir.',
    next: 'Boş parola ve geçerli parola ile hata ve başarı yollarını ayrı ayrı dene.',
  }),
  clip('KE12', 'Karar tablosu', 'karar-tablosu', 'Koşulları ve her koşul birleşimindeki sonucu tabloya dök.', {
    input: 'Üyelik ve geçerli kupon için dört var/yok kombinasyonu kur.',
    expected: 'Üyelik indirimi ve ücretsiz kargo, tanımlandıkları koşulda uygulanır.',
    next: 'Her satırı bir test vakasına dönüştür ve iş kuralıyla karşılaştır.',
  }),
  clip('OC02', 'Durum geçişi', 'durum-gecisi', 'Başlangıç durumu ile olayı eşleştir ve ulaşılacak durumu denetle.', {
    input: 'Hazırlanıyor ve teslim edildi durumlarındaki iki siparişi iptal etmeyi dene.',
    expected: 'Bu örnek iş kuralında ilk sipariş iptal edilir. Teslim edilmiş sipariş durumunu korur.',
    next: 'Aynı iptal olayını ikinci kez gönderip son durumun korunduğunu doğrula.',
  }),
];

export const clarify = clip('BB02', 'Soruyu netleştir', 'fallback', 'Test edilecek özelliği ve beklenen davranışı belirt.');
export const outside = clip('BB09', 'Test konusuna dön', 'fallback', 'Bir yazılım özelliği ve onun için denemek istediğin davranış hakkında soru sor.');
export const replies = [...topics, clarify, outside];
export const archiveFiles = new Map([wait, ...replies].flatMap(({ video, poster }) =>
  [video, poster].filter(Boolean).map(path => [path, fileURLToPath(new URL(path.slice('/archive/'.length), archive))]),
));
