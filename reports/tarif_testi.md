# 1791 tarif testi

Her tarif, ilk 3 ve ilk 5 temel malzemesiyle (tuz, su, yağ gibi temel malzemeler hariç), malzemeler **karışık sırayla** yazılarak aranır. Tarifler ikiye ayrılır: **ayar yarısı** (çift sıradakiler, ağırlık seçiminde kullanılabilir) ve **ölçüm yarısı** (tek sıradakiler, hiç kullanılmaz). Komut: `python -m src.tarif_testi --gemini`

- **Bulma@1, @5:** aranan tarifin kendisi 1. sırada mı, ilk 5'te mi.
- **Uygun@1, @5:** yazılan malzemelerin hepsini kullanan bir tarif 1. sırada mı, ilk 5'te mi (aranan tarif olması gerekmez).

## Arama (bütün tarifler)

| Yöntem | Yazılan malzeme | Tarifler | Sorgu | Bulma@1 | Bulma@5 | MRR | Uygun@1 | Uygun@5 |
|---|---|---|---|---|---|---|---|---|
| TF-IDF | 3 | ölçüm yarısı | 895 | 67% | 87% | 0.76 | 98% | 100% |
| TF-IDF | 3 | ayar yarısı | 896 | 64% | 87% | 0.74 | 98% | 100% |
| TF-IDF | 5 | ölçüm yarısı | 895 | 89% | 97% | 0.93 | 98% | 100% |
| TF-IDF | 5 | ayar yarısı | 896 | 89% | 97% | 0.93 | 99% | 100% |
| Yerel MiniLM | 3 | ölçüm yarısı | 895 | 57% | 81% | 0.67 | 91% | 100% |
| Yerel MiniLM | 3 | ayar yarısı | 896 | 54% | 80% | 0.65 | 89% | 100% |
| Yerel MiniLM | 5 | ölçüm yarısı | 895 | 81% | 95% | 0.88 | 91% | 100% |
| Yerel MiniLM | 5 | ayar yarısı | 896 | 82% | 95% | 0.88 | 91% | 100% |

- 3 malzemeli sorguların **40%** kadarında, yazılanların hepsini içeren 5'ten fazla tarif var. Bu sorgularda aranan tarifin ilk 5'e girmesi garanti değildir.
- 5 malzemeli sorguların **13%** kadarında, yazılanların hepsini içeren 5'ten fazla tarif var. Bu sorgularda aranan tarifin ilk 5'e girmesi garanti değildir.

## Gemini ile aynı 270 tarifte karşılaştırma

Gemini'nin ücretsiz kotası bütün tariflere yetmediği için ölçüm yarısından eşit aralıklarla seçilen tarifler kullanıldı. Gemini'nin ilk sonucu seçmesi kapalıdır (her sorgu bir istek olurdu).

| Yöntem | Yazılan malzeme | Tarifler | Sorgu | Bulma@1 | Bulma@5 | MRR | Uygun@1 | Uygun@5 |
|---|---|---|---|---|---|---|---|---|
| Gemini embedding-2 | 3 | seçilenler | 270 | 58% | 79% | 0.67 | 82% | 98% |
| Gemini embedding-2 | 5 | seçilenler | 270 | 79% | 93% | 0.85 | 89% | 99% |
| TF-IDF | 3 | seçilenler | 270 | 69% | 88% | 0.77 | 98% | 100% |
| TF-IDF | 5 | seçilenler | 270 | 88% | 96% | 0.92 | 99% | 100% |
| Yerel MiniLM | 3 | seçilenler | 270 | 58% | 81% | 0.68 | 93% | 100% |
| Yerel MiniLM | 5 | seçilenler | 270 | 82% | 94% | 0.87 | 92% | 100% |

## Sözlük ile malzeme ayıklama (Gemini'siz)

Sorgular "Elimde X, Y ve Z var." gibi cümlelere çevrildi; ekli halinde son malzeme çoğul ve iyelik eki alır ("domateslerim").

| Cümle | Malzeme | Malzemelerin hepsi doğru bulunan cümle | Bulunan malzeme oranı |
|---|---|---|---|
| Yalın | 3 | 100.0% | 100.0% |
| Ekli | 3 | 99.9% | 100.0% |
| Yalın | 5 | 100.0% | 100.0% |
| Ekli | 5 | 99.9% | 100.0% |

Ayıklanamayan örnekler (toplam 2, ilk 15):

- "Elimde pudra şeker, krema ve çileklerim var." → pudra şeker, krema, çilekler
- "Evde limon suyu ve çileklerim var, ne pişirebilirim?" → limon suyu, çilekler

## 5 malzemeyle ilk 10'da bulunamayan, ayırt edilebilir tarifler (TF-IDF)

Toplam 1 tarif. İlk 30:

- Soğanlı Turta (Zwiebelkuchen) (Hamur İşleri) · sorgu: soğan, tereyağı, un, kuru maya, süt
