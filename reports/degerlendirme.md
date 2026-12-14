# Değerlendirme sonuçları

> **Not (14.12.2026):** Bu tablolarda Gemini satırları yok: 1791 tarifle ölçüm sırasında Gemini'nin
> ücretsiz günlük embedding kotası (günde 1000 istek) dolmuştu. 1000 tarifle alınan önceki ölçümde
> Gemini embedding-2 (tam sistem) İsabet@5: ayar setinde %90, ölçüm setinde %55 idi. Kota açılınca
> `python -m src.evaluate` yeniden çalıştırılarak Gemini satırları eklenecek.

Veritabanı: 1.791 tarif · ayar seti: 25 sorgu · ölçüm seti: 38 sorgu · her sorguda ilk 5 sonuç değerlendirildi. Komut: `python -m src.evaluate`

Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "kıyma, patlıcan" → karnıyarık, musakka…) **ilgili** sayılır. Sıralama ağırlıkları **ayar setinde** seçildi (`python -m src.tune`); **ölçüm seti** bu seçimde hiç kullanılmadı, sistemin görmediği sorgulardaki başarısını gösterir.

## 1. Arama yöntemlerinin karşılaştırması

Her yöntem üç ayarla çalıştırıldı. **Sadece benzerlik:** sonuçlar yalnızca yöntemin benzerlik puanıyla sıralanır, yöntemin kendi başarısını gösterir. **Eski ağırlıklar:** karma skor (0,4 / 0,35 / 0,25), nadirlik ağırlığı, yumuşak eksik cezası ve çeşitlilik (0,25); tüm yöntemlerde aynı. **Tam sistem:** yöntemin ayarlanmış ağırlıkları ve ana malzeme cezası; uygulamadaki hali budur. Embedding yöntemlerinde adaylara TF-IDF'in en iyi 300 adayı da eklenir. Gemini'nin süresi internet üzerinden yapılan isteği de içerir.

### 1a. Ölçüm seti (38 sorgu, ağırlık seçiminde kullanılmadı)

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| TF-IDF · sadece benzerlik | 33% | 53% | 96% | 73% | 1.69 | 66 |
| TF-IDF · eski ağırlıklar | 44% | 68% | 100% | 84% | 1.68 | 39 |
| TF-IDF · tam sistem | 47% | 71% | 100% | 86% | 2.05 | 29 |
| Yerel MiniLM · sadece benzerlik | 11% | 16% | 76% | 51% | 2.06 | 68 |
| Yerel MiniLM · eski ağırlıklar | 42% | 74% | 100% | 84% | 1.57 | 69 |
| Yerel MiniLM · tam sistem | 47% | 74% | 99% | 81% | 1.81 | 74 |

### 1b. Ayar seti (25 sorgu, ağırlıklar bu sette seçildi)

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| TF-IDF · sadece benzerlik | 52% | 68% | 99% | 78% | 1.94 | 28 |
| TF-IDF · eski ağırlıklar | 76% | 88% | 100% | 91% | 1.62 | 29 |
| TF-IDF · tam sistem | 75% | 88% | 100% | 91% | 1.90 | 29 |
| Yerel MiniLM · sadece benzerlik | 30% | 32% | 79% | 54% | 2.26 | 64 |
| Yerel MiniLM · eski ağırlıklar | 74% | 88% | 100% | 91% | 1.59 | 65 |
| Yerel MiniLM · tam sistem | 77% | 88% | 99% | 88% | 1.59 | 65 |

### Sorgu bazında isabet@5 (ayar seti, tam sistem)

| Sorgu | TF-IDF | Yerel MiniLM |
|---|---|---|
| kıyma, patlıcan, domates, soğan | 40% | 40% |
| yumurta, domates, biber | 80% | 60% |
| mercimek, soğan, havuç | 60% | 40% |
| tavuk, mantar, krema | 80% | 60% |
| brokoli, limon, enginar, havuç | 100% | 100% |
| ıspanak, yoğurt, sarımsak | 80% | 100% |
| pırasa, havuç, pirinç, limon | 60% | 80% |
| somon, limon, dereotu | 60% | 80% |
| kabak, yumurta, un, dereotu | 80% | 80% |
| nohut, soğan, salça | 60% | 80% |
| kuru fasulye, soğan, salça | 80% | 80% |
| bulgur, domates, biber, soğan | 60% | 80% |
| pirinç, tereyağı, şehriye | 100% | 80% |
| makarna, kıyma, domates | 100% | 100% |
| süt, pirinç, şeker | 80% | 80% |
| patates, yumurta, soğan | 80% | 80% |
| yoğurt, salatalık, sarımsak, nane | 20% | 20% |
| lahana, pirinç, kıyma | 60% | 60% |
| elma, tarçın, un, şeker | 100% | 100% |
| domates, salatalık, biber, soğan | 40% | 40% |
| yufka, beyaz peynir, maydanoz | 100% | 100% |
| tavuk, patates, biber | 100% | 100% |
| un, yumurta, süt, şeker | 100% | 80% |
| kıyma, soğan, galeta un | 80% | 100% |
| havuç, ceviz, tarçın | 80% | 100% |

## 2. Sıralama özelliklerinin etkisi

Ayar seti yerel MiniLM embedding'iyle, her satırda bir özellik eklenerek çalıştırıldı.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| Sadece anlamsal benzerlik | 30% | 32% | 79% | 54% | 2.26 | 74 |
| Karma skor (eski sistem) | 64% | 80% | 100% | 90% | 1.66 | 95 |
| + nadirlik ağırlığı (IDF) | 69% | 84% | 100% | 91% | 1.69 | 124 |
| + yumuşak eksik cezası | 74% | 88% | 100% | 91% | 1.59 | 132 |
| + çeşitlilik | 74% | 88% | 100% | 91% | 1.59 | 130 |
| + ayarlanmış ağırlıklar ve ana malzeme cezası | 77% | 88% | 99% | 88% | 1.59 | 130 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor (sonuçlar tek malzemeye yığılıyor mu?).
- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.
- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi evde genelde bulunanlar hariç). Düşük olması iyidir.

## 3. Sorgu bazında sonuçlar: ölçüm seti (varsayılan sistem: Embedding – Gemini (gemini-embedding-2))

## 4. Sorgu bazında sonuçlar: ayar seti (varsayılan sistem)
