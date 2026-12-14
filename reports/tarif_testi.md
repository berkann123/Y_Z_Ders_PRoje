# 1791 tarif testi

Her tarif, tarifte yazılan ilk 3 temel malzemesiyle (tuz, su, yağ gibi temel malzemeler hariç) aranır; tarifin kendisinin kaçıncı sırada çıktığına bakılır. Tarifler ikiye ayrılır: **ayar yarısı** (çift sıradakiler, ağırlık seçiminde kullanılabilir) ve **ölçüm yarısı** (tek sıradakiler, hiç kullanılmaz). Komut: `python -m src.tarif_testi`

## Arama

| Yöntem | Yarı | Bulma@1 | Bulma@5 | MRR |
|---|---|---|---|---|
| TF-IDF | ölçüm | 76% | 92% | 0.83 |
| TF-IDF | ayar | 75% | 92% | 0.82 |
| Yerel MiniLM | ölçüm | 57% | 81% | 0.67 |
| Yerel MiniLM | ayar | 54% | 80% | 0.65 |

- Sorgudaki malzemelerin hepsini içeren 5'ten fazla tarif olan (ayırt edilemeyen) sorgu oranı: **40%**. Bu sorgularda tarifin ilk 5'e girmesi garanti değildir.
- Gemini'nin ilk sonucu seçmesi bu testte kullanılmadı (her sorgu bir istek olurdu).

## Sözlük ile malzeme ayıklama (Gemini'siz)

Sorgular "Elimde X, Y ve Z var." gibi cümlelere çevrildi; ekli halinde son malzeme çoğul ve iyelik eki alır ("domateslerim").

| Cümle | Malzemelerin hepsi doğru bulunan cümle | Bulunan malzeme oranı |
|---|---|---|
| Yalın | 100% | 100% |
| Ekli | 100% | 100% |


## İlk 10'da bulunamayan, ayırt edilebilir tarifler (TF-IDF)

Toplam 0 tarif. İlk 30:

