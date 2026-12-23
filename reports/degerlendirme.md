# Değerlendirme sonuçları

Veritabanı: 1.791 tarif · ayar seti: 25 sorgu · ölçüm seti: 38 sorgu · her sorguda ilk 5 sonuç değerlendirildi. Komut: `python -m src.evaluate`

Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "kıyma, patlıcan" → karnıyarık, musakka…) **ilgili** sayılır. Sıralama ağırlıkları **ayar setinde** seçildi (`python -m src.tune`); **ölçüm seti** bu seçimde hiç kullanılmadı, sistemin görmediği sorgulardaki başarısını gösterir.

## 1. Arama yöntemlerinin karşılaştırması

Her yöntem üç ayarla çalıştırıldı. **Sadece benzerlik:** sonuçlar yalnızca yöntemin benzerlik puanıyla sıralanır, yöntemin kendi başarısını gösterir. **Eski ağırlıklar:** karma skor (0,4 / 0,35 / 0,25), nadirlik ağırlığı, yumuşak eksik cezası ve çeşitlilik (0,25); tüm yöntemlerde aynı. **Tam sistem:** yöntemin ayarlanmış ağırlıkları ve ana malzeme cezası; uygulamadaki hali budur. Embedding yöntemlerinde adaylara TF-IDF'in en iyi 300 adayı da eklenir. Gemini'nin süresi internet üzerinden yapılan isteği de içerir. TF-IDF ve MiniLM satırları 24.12.2026'da, TF-IDF'teki sahte malzeme ikilileri kaldırıldıktan sonra yeniden ölçüldü; bu değişiklik uygulamadaki Gemini sonuçlarını etkilemediği için Gemini satırları 15.12.2026 ölçümüdür (o günkü süreleriyle).

### 1a. Ölçüm seti (38 sorgu, ağırlık seçiminde kullanılmadı)

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| TF-IDF · sadece benzerlik | 40% | 58% | 96% | 74% | 1.62 | 13 |
| TF-IDF · eski ağırlıklar | 45% | 68% | 100% | 84% | 1.71 | 14 |
| TF-IDF · tam sistem | 47% | 74% | 100% | 85% | 2.02 | 13 |
| Yerel MiniLM · sadece benzerlik | 11% | 16% | 76% | 51% | 2.06 | 39 |
| Yerel MiniLM · eski ağırlıklar | 42% | 74% | 100% | 84% | 1.57 | 40 |
| Yerel MiniLM · tam sistem | 47% | 74% | 99% | 81% | 1.81 | 40 |
| Gemini embedding-2 · sadece benzerlik | 57% | 76% | 98% | 75% | 1.91 | 561 |
| Gemini embedding-2 · eski ağırlıklar | 48% | 74% | 100% | 85% | 1.69 | 493 |
| Gemini embedding-2 · tam sistem | 56% | 82% | 100% | 76% | 1.88 | 2682 |

### 1b. Ayar seti (25 sorgu, ağırlıklar bu sette seçildi)

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| TF-IDF · sadece benzerlik | 75% | 84% | 99% | 78% | 1.24 | 16 |
| TF-IDF · eski ağırlıklar | 77% | 88% | 100% | 91% | 1.56 | 15 |
| TF-IDF · tam sistem | 75% | 88% | 100% | 91% | 1.77 | 16 |
| Yerel MiniLM · sadece benzerlik | 30% | 32% | 79% | 54% | 2.26 | 43 |
| Yerel MiniLM · eski ağırlıklar | 74% | 88% | 100% | 91% | 1.59 | 44 |
| Yerel MiniLM · tam sistem | 77% | 88% | 99% | 88% | 1.59 | 45 |
| Gemini embedding-2 · sadece benzerlik | 93% | 100% | 100% | 82% | 1.57 | 574 |
| Gemini embedding-2 · eski ağırlıklar | 80% | 88% | 100% | 91% | 1.55 | 502 |
| Gemini embedding-2 · tam sistem | 93% | 100% | 100% | 82% | 1.57 | 2549 |

### Sorgu bazında isabet@5 (ayar seti, tam sistem)

| Sorgu | TF-IDF | Yerel MiniLM | Gemini embedding-2 |
|---|---|---|---|
| kıyma, patlıcan, domates, soğan | 40% | 40% | 80% |
| yumurta, domates, biber | 60% | 60% | 80% |
| mercimek, soğan, havuç | 60% | 40% | 100% |
| tavuk, mantar, krema | 80% | 60% | 100% |
| brokoli, limon, enginar, havuç | 100% | 100% | 100% |
| ıspanak, yoğurt, sarımsak | 100% | 100% | 100% |
| pırasa, havuç, pirinç, limon | 60% | 80% | 100% |
| somon, limon, dereotu | 60% | 80% | 100% |
| kabak, yumurta, un, dereotu | 80% | 80% | 100% |
| nohut, soğan, salça | 80% | 80% | 100% |
| kuru fasulye, soğan, salça | 80% | 80% | 100% |
| bulgur, domates, biber, soğan | 60% | 80% | 80% |
| pirinç, tereyağı, şehriye | 80% | 80% | 80% |
| makarna, kıyma, domates | 100% | 100% | 100% |
| süt, pirinç, şeker | 80% | 80% | 80% |
| patates, yumurta, soğan | 80% | 80% | 100% |
| yoğurt, salatalık, sarımsak, nane | 20% | 20% | 40% |
| lahana, pirinç, kıyma | 60% | 60% | 80% |
| elma, tarçın, un, şeker | 100% | 100% | 100% |
| domates, salatalık, biber, soğan | 20% | 40% | 100% |
| yufka, beyaz peynir, maydanoz | 100% | 100% | 100% |
| tavuk, patates, biber | 100% | 100% | 100% |
| un, yumurta, süt, şeker | 100% | 80% | 100% |
| kıyma, soğan, galeta un | 100% | 100% | 100% |
| havuç, ceviz, tarçın | 80% | 100% | 100% |

## 2. Sıralama özelliklerinin etkisi

Ayar seti yerel MiniLM embedding'iyle, her satırda bir özellik eklenerek çalıştırıldı.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| Sadece anlamsal benzerlik | 30% | 32% | 79% | 54% | 2.26 | 43 |
| Karma skor (eski sistem) | 64% | 80% | 100% | 90% | 1.66 | 44 |
| + nadirlik ağırlığı (IDF) | 69% | 84% | 100% | 91% | 1.69 | 41 |
| + yumuşak eksik cezası | 74% | 88% | 100% | 91% | 1.59 | 41 |
| + çeşitlilik | 74% | 88% | 100% | 91% | 1.59 | 45 |
| + ayarlanmış ağırlıklar ve ana malzeme cezası | 77% | 88% | 99% | 88% | 1.59 | 43 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor (sonuçlar tek malzemeye yığılıyor mu?).
- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.
- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi evde genelde bulunanlar hariç). Düşük olması iyidir.

## 3. Sorgu bazında sonuçlar: ölçüm seti (varsayılan sistem: Embedding – Gemini (gemini-embedding-2))

**kırmızı mercimek, bulgur, soğan, salça** — isabet 60%, malzeme kapsama 100%
- ✓ Mercimek Köftesi · kullanılan: kırmızı mercimek, bulgur, soğan, salça
- ✗ Kırmızı Mercimek Çorbası · kullanılan: kırmızı mercimek, soğan, salça
- ✓ Ezogelin Çorbası · kullanılan: kırmızı mercimek, bulgur, soğan, salça
- ✓ Yeşil Mercimek Köftesi · kullanılan: bulgur, soğan, salça
- ✗ Mercimek Mantısı · kullanılan: kırmızı mercimek, bulgur, salça

**kuşbaşı et, patlıcan, domates** — isabet 40%, malzeme kapsama 100%
- ✗ Patlıcan Musakka · kullanılan: kuşbaşı et, patlıcan, domates
- ✓ Sebzeli Kuşbaşı Etli Güveç · kullanılan: kuşbaşı et, patlıcan, domates
- ✓ Patlıcan Kapama · kullanılan: kuşbaşı et, patlıcan, domates
- ✗ Patlıcanlı Horeş · kullanılan: kuşbaşı et, patlıcan, domates
- ✗ Bostan Kebabı · kullanılan: kuşbaşı et, domates

**tavuk göğüs, yoğurt, sarımsak** — isabet 60%, malzeme kapsama 100%
- ✓ Yoğurtlu Tavuk Salatası · kullanılan: tavuk göğüs, yoğurt, sarımsak
- ✗ Fırında Kaşarlı Patatesli Tavuk · kullanılan: tavuk göğüs, yoğurt, sarımsak
- ✓ Yoğurtlu Marine Fırında Tavuk But · kullanılan: yoğurt, sarımsak
- ✗ Fırında Kremalı Salçalı Tavuk · kullanılan: tavuk göğüs, yoğurt
- ✓ Fırında Tavuk Şiş · kullanılan: tavuk göğüs, yoğurt, sarımsak

**hamsi, mısır un** — isabet 100%, malzeme kapsama 100%
- ✓ Karadeniz Hamsi Tava · kullanılan: hamsi, mısır un
- ✓ Fırında Hamsi · kullanılan: hamsi, mısır un
- ✓ Sebzeli Hamsi · kullanılan: hamsi, mısır un
- ✓ Hamsi Çığırtası · kullanılan: hamsi, mısır un
- ✓ Hamsikoli · kullanılan: hamsi, mısır un

**levrek, limon, zeytinyağı** — isabet 60%, malzeme kapsama 100%
- ✓ Fırında Limonlu Levrek · kullanılan: levrek, limon, zeytinyağı
- ✓ Levrek Külbastı · kullanılan: levrek, zeytinyağı
- ✗ Lüfer Külbastı · kullanılan: limon, zeytinyağı
- ✗ Balık Papaz Yahnisi (Balık Buğulama) · kullanılan: levrek, limon, zeytinyağı
- ✓ Fırında Soslu Levrek · kullanılan: levrek

**karides, tereyağı, sarımsak** — isabet 60%, malzeme kapsama 100%
- ✗ Gambas al Ajillo · kullanılan: karides, sarımsak
- ✓ Karides Creole (New Orleans Usulü Domatesli Karides) · kullanılan: karides, tereyağı, sarımsak
- ✓ Çıtır Mini Karides (Popcorn Shrimp) · kullanılan: karides, sarımsak
- ✗ Sarımsaklı Ekmek · kullanılan: tereyağı, sarımsak
- ✓ Karides Étouffée (Louisiana Usulü Koyu Soslu Karides) · kullanılan: karides, tereyağı, sarımsak

**semizotu, yoğurt, sarımsak** — isabet 60%, malzeme kapsama 100%
- ✓ Semizotu Salatası · kullanılan: semizotu, yoğurt, sarımsak
- ✓ Yoğurtlu Semizotu Yemeği · kullanılan: semizotu, yoğurt
- ✓ Pirinçli Semizotu Yemeği · kullanılan: semizotu, sarımsak
- ✗ Yoğurtlu 3 Renkli Salata · kullanılan: yoğurt, sarımsak
- ✗ Yoğurtlu Kabak Mezesi · kullanılan: yoğurt, sarımsak

**enginar, bezelye, havuç** — isabet 80%, malzeme kapsama 100%
- ✓ Garnitürlü Zeytinyağlı Enginar · kullanılan: enginar
- ✗ Patatesli Havuçlu Bezelye Yemeği · kullanılan: bezelye, havuç
- ✓ Enginar Çorbası · kullanılan: enginar, havuç
- ✓ İç Baklalı Enginar · kullanılan: enginar
- ✓ Enginar Salatası · kullanılan: enginar

**patlıcan, biber, domates, yoğurt** — isabet 40%, malzeme kapsama 100%
- ✗ Köpoğlu Mezesi · kullanılan: patlıcan, biber, domates, yoğurt
- ✗ Kırmızı Biber Yatağında Karışık Kızartma · kullanılan: patlıcan, biber, domates, yoğurt
- ✓ Kuru Patlıcan Salatası · kullanılan: patlıcan, biber, yoğurt
- ✓ Yoğurtlu Patlıcanlı Erişte Salatası · kullanılan: patlıcan, biber, yoğurt
- ✗ Fırında Sebze Kebabı · kullanılan: biber, yoğurt

**nohut, tahin, limon** — isabet 40%, malzeme kapsama 100%
- ✓ Humus · kullanılan: nohut, tahin, limon
- ✓ Pancarlı Humus Yatağında Falafel · kullanılan: nohut, tahin, limon
- ✗ Nohut Salatası · kullanılan: nohut, limon
- ✗ Nohut Tava · kullanılan: nohut
- ✗ Etsiz Nohut Yemeği · kullanılan: nohut

**yeşil mercimek, bulgur, soğan** — isabet 60%, malzeme kapsama 100%
- ✓ Yeşil Mercimekli Bulgur Pilavı · kullanılan: yeşil mercimek, bulgur, soğan
- ✓ Yeşil Mercimek Köftesi · kullanılan: yeşil mercimek, bulgur, soğan
- ✗ Bat · kullanılan: yeşil mercimek, bulgur, soğan
- ✗ Yeşil Mercimek Çorbası · kullanılan: yeşil mercimek, soğan
- ✓ Kızarmış Yeşil Mercimek Köftesi · kullanılan: yeşil mercimek, soğan

**kıyma, yufka, soğan** — isabet 40%, malzeme kapsama 100%
- ✓ Karnıyarık Börek · kullanılan: kıyma, yufka, soğan
- ✗ Kıymalı Yumurta · kullanılan: kıyma, soğan
- ✗ Şiş Mantısı · kullanılan: kıyma, yufka, soğan
- ✓ Kıymalı Gözleme · kullanılan: kıyma, soğan
- ✗ Milföy Mantısı · kullanılan: kıyma, soğan

**un, maya, beyaz peynir** — isabet 60%, malzeme kapsama 100%
- ✓ Kaşarlı Peynirli Simit Poğaça · kullanılan: un, maya, beyaz peynir
- ✗ Puf Böreği · kullanılan: un, beyaz peynir
- ✓ Kahvaltı Pidesi · kullanılan: un, maya
- ✓ Kahvaltılık Mini Gözleme · kullanılan: beyaz peynir
- ✗ Sigara Böreği · kullanılan: beyaz peynir

**kaşar peynir, sucuk, yumurta** — isabet 40%, malzeme kapsama 100%
- ✓ Patatesli Sucuklu Yumurta · kullanılan: kaşar peynir, sucuk, yumurta
- ✗ Kekikli Domatesli Kahvaltılık · kullanılan: kaşar peynir
- ✓ Kaşar Peynirli Patatesli Omlet · kullanılan: kaşar peynir, yumurta
- ✗ Kahvaltılık Minik Pizza · kullanılan: kaşar peynir, sucuk
- ✗ Kavurmalı Yumurta · kullanılan: yumurta

**irmik, süt, şeker** — isabet 80%, malzeme kapsama 100%
- ✓ İrmik Helvası · kullanılan: irmik, süt, şeker
- ✓ Bisküvili Sütlü İrmik Tatlısı · kullanılan: irmik, süt, şeker
- ✗ Süt Helvası · kullanılan: süt, şeker
- ✓ İrmik Kesmesi Tatlısı · kullanılan: irmik, şeker
- ✓ İrmikli Fırın Gnocchi (Alla Romana) · kullanılan: irmik, süt

**ceviz, yufka, şeker** — isabet 20%, malzeme kapsama 100%
- ✗ Oklava Tatlısı · kullanılan: ceviz, yufka, şeker
- ✗ Cevizli Fincan Kadayıf · kullanılan: ceviz, şeker
- ✗ Muğla Saraylı Tatlısı · kullanılan: ceviz, yufka, şeker
- ✗ Samsa Tatlısı · kullanılan: ceviz, yufka, şeker
- ✓ Sivas Sarığı Burma · kullanılan: ceviz, yufka, şeker

**kakao, un, yumurta, şeker** — isabet 100%, malzeme kapsama 100%
- ✓ Tencerede Sufle · kullanılan: kakao, un, yumurta, şeker
- ✓ Çikolatalı Fındıklı Kek · kullanılan: kakao, un, yumurta, şeker
- ✓ Damla Çikolatalı Kakaolu Muffin · kullanılan: kakao, un, yumurta, şeker
- ✓ Kakaolu Melek Keki (Angel Food Cake) · kullanılan: kakao, un, yumurta, şeker
- ✓ Pirinç Unlu Glutensiz Islak Kek · kullanılan: kakao, yumurta, şeker

**mantar, krema, makarna** — isabet 60%, malzeme kapsama 100%
- ✓ Kendini Kremalı Sanan Mantarlı Biberli Makarna · kullanılan: mantar, makarna
- ✓ Kremalı Mantarlı Tavuklu Makarna · kullanılan: mantar, krema, makarna
- ✓ Karamelize Mantarlı Sebzeli Makarna · kullanılan: mantar, makarna
- ✗ Kremalı Mantar Çorbası · kullanılan: mantar, krema
- ✗ Bezelyeli Mantarlı Orecchiette · kullanılan: mantar, makarna

**ıspanak, yumurta, beyaz peynir** — isabet 60%, malzeme kapsama 100%
- ✓ Ispanak Mücveri · kullanılan: ıspanak, yumurta, beyaz peynir
- ✓ Ispanaklı Yumurta · kullanılan: ıspanak, yumurta
- ✗ Yumurtalı İsput · kullanılan: ıspanak, yumurta
- ✗ İki Peynirli Omlet · kullanılan: yumurta, beyaz peynir
- ✓ Ispanaklı Lorlu Gnudi (Domates Soslu) · kullanılan: ıspanak, yumurta

**kabak, kıyma, pirinç** — isabet 60%, malzeme kapsama 100%
- ✓ Etli Kabak Dolması · kullanılan: kabak, kıyma, pirinç
- ✓ Pirinçli Kabak Yemeği · kullanılan: kabak, pirinç
- ✓ Kabak Yemeği · kullanılan: kabak, pirinç
- ✗ Köfteli Sebze Sarması · kullanılan: kabak, kıyma
- ✗ Kabak Çintmesi · kullanılan: kabak

**biber, kıyma, pirinç** — isabet 60%, malzeme kapsama 100%
- ✓ Etli Biber Dolması · kullanılan: biber, kıyma, pirinç
- ✓ Peynirli Kırmızı Biber Dolması · kullanılan: biber
- ✗ Chiles en Nogada (Cevizli Soslu Dolma Biber) · kullanılan: biber, kıyma
- ✓ Zeytinyağlı Biber Dolması · kullanılan: biber, pirinç
- ✗ Etli Patlıcan Dolması · kullanılan: kıyma, pirinç

**pırasa, kıyma** — isabet 80%, malzeme kapsama 100%
- ✓ Pırasa Kavurması · kullanılan: pırasa
- ✓ Etli Pırasa Kalyesi · kullanılan: pırasa
- ✗ Kıymalı Kaşarlı Krep · kullanılan: kıyma
- ✓ Fırında Pırasa Dilimleri · kullanılan: pırasa
- ✓ Pırasa Yemeği · kullanılan: pırasa

**kereviz, portakal, havuç** — isabet 100%, malzeme kapsama 100%
- ✓ Portakallı Kereviz Yemeği · kullanılan: kereviz, portakal, havuç
- ✓ Ayvalı Portakallı Mandalinalı Kereviz Yemeği · kullanılan: kereviz, portakal, havuç
- ✓ Vitamin Deposu Çorba (Kereviz, Patates, Havuç ve Mercimek) · kullanılan: kereviz, havuç
- ✓ Kereviz Sapı ve Yaprağı Yemeği · kullanılan: kereviz, havuç
- ✓ Terbiyeli Kereviz Yemeği · kullanılan: kereviz, havuç

**bezelye, patates, havuç** — isabet 80%, malzeme kapsama 100%
- ✓ Patatesli Havuçlu Bezelye Yemeği · kullanılan: bezelye, patates, havuç
- ✓ Kıymalı Taze Bezelye Yemeği · kullanılan: bezelye, patates, havuç
- ✓ Tavuklu Bezelye Yemeği · kullanılan: bezelye, patates
- ✗ Patatesli Havuçlu Toplar · kullanılan: patates, havuç
- ✓ Köfteli Bezelye Yemeği · kullanılan: bezelye, patates

**mısır un, tereyağı, peynir** — isabet 20%, malzeme kapsama 100%
- ✓ Kuymak (Mıhlama) · kullanılan: mısır un, tereyağı, peynir
- ✗ Peynirli Arepa · kullanılan: mısır un, tereyağı, peynir
- ✗ Mısır Unlu Cennet Çorbası · kullanılan: mısır un, tereyağı
- ✗ Malay · kullanılan: mısır un, tereyağı
- ✗ Peynir Soslu Makarna · kullanılan: tereyağı, peynir

**bulgur, kıyma, ceviz** — isabet 20%, malzeme kapsama 100%
- ✓ İçli Köfte · kullanılan: bulgur, kıyma, ceviz
- ✗ Herkes Beğendi · kullanılan: bulgur
- ✗ Topalak Yemeği · kullanılan: bulgur, kıyma
- ✗ Patatesli Sulu Köfte · kullanılan: bulgur, kıyma
- ✗ Soslu Bulgur Köftesi · kullanılan: bulgur

**süt, nişasta, şeker** — isabet 40%, malzeme kapsama 100%
- ✓ Muhallebi · kullanılan: süt, nişasta, şeker
- ✗ Fırında Sütlaç · kullanılan: süt, nişasta, şeker
- ✓ Keşkül · kullanılan: süt, nişasta, şeker
- ✗ Nişasta Helvası · kullanılan: nişasta, şeker
- ✗ Bisküvili Sütlü İrmik Tatlısı · kullanılan: süt, şeker

**tarhana, tereyağı** — isabet 60%, malzeme kapsama 100%
- ✓ Tarhana Çorbası · kullanılan: tarhana
- ✓ Tel Şehriyeli Tarhana Çorbası · kullanılan: tarhana, tereyağı
- ✓ Tarhanalı Bulgur Köftesi · kullanılan: tarhana
- ✗ Tarhunlu Yoğurt Çorbası · kullanılan: tereyağı
- ✗ Tereyağlı Erişte · kullanılan: tereyağı

**uskumru, soğan** — isabet 60%, malzeme kapsama 100%
- ✗ Balık Ekmek · kullanılan: uskumru, soğan
- ✓ Uskumru Pilaki · kullanılan: uskumru, soğan
- ✓ Fırında Galeta Unlu Çıtır Uskumru ve Alabalık · kullanılan: uskumru
- ✗ Fırında Sazan Balığı · kullanılan: soğan
- ✓ Köri Soslu Palamut · kullanılan: soğan

**ahtapot, limon** — isabet 60%, malzeme kapsama 100%
- ✓ Ahtapot Salatası · kullanılan: ahtapot, limon
- ✓ Ahtapotlu Spagetti · kullanılan: ahtapot
- ✓ Galiçya Usulü Ahtapot (Pulpo a Feira) · kullanılan: ahtapot
- ✗ Limon Soslu Çıtır Tavuk · kullanılan: limon
- ✗ Çıtır Kalamar ve Tarator · kullanılan: limon

**kırmızı biber, ceviz, galeta un** — isabet 40%, malzeme kapsama 100%
- ✓ Muhammara · kullanılan: kırmızı biber, ceviz, galeta un
- ✗ Cevizli Tarator · kullanılan: ceviz
- ✗ Peynirli Kırmızı Biber Mezesi · kullanılan: kırmızı biber
- ✓ Ayvar (Közlenmiş Biber Ezmesi) · kullanılan: kırmızı biber
- ✗ Peynirli Kırmızı Biber Dolması · kullanılan: kırmızı biber

**havuç, yoğurt, sarımsak** — isabet 20%, malzeme kapsama 100%
- ✓ Havuç Salatası · kullanılan: havuç, yoğurt, sarımsak
- ✗ Yoğurtlu Pırasa ve Havuç Kavurması · kullanılan: havuç, yoğurt, sarımsak
- ✗ Yoğurtlu 3 Renkli Salata · kullanılan: havuç, yoğurt, sarımsak
- ✗ Patatesli Havuçlu Toplar · kullanılan: havuç, yoğurt, sarımsak
- ✗ Terbiyeli Havuç Çorbası · kullanılan: havuç, yoğurt, sarımsak

**kuzu, patates, soğan** — isabet 100%, malzeme kapsama 100%
- ✓ Kuzu Haşlama · kullanılan: kuzu, patates, soğan
- ✓ Kuzu Pirzola · kullanılan: kuzu, soğan
- ✓ İrlanda Usulü Kuzu Yahni · kullanılan: kuzu, patates, soğan
- ✓ Kuzu Külbastı · kullanılan: kuzu, soğan
- ✓ Fırında Kuzu Kızartması · kullanılan: kuzu, patates

**kıyma, patates, kaşar peynir** — isabet 20%, malzeme kapsama 100%
- ✓ Kıymalı Rulo Patates · kullanılan: kıyma, patates, kaşar peynir
- ✗ Patates Püreli Köfte · kullanılan: kıyma, patates, kaşar peynir
- ✗ Kaşarlı Patates Mücveri · kullanılan: patates, kaşar peynir
- ✗ Kaşar Peynirli Patatesli Omlet · kullanılan: patates, kaşar peynir
- ✗ Hotdish (Patates Toplu Kıymalı Fırın) · kullanılan: kıyma, patates

**arpa şehriye, tavuk, domates** — isabet 60%, malzeme kapsama 100%
- ✓ Tavuklu Arpa Şehriye Pilavı · kullanılan: arpa şehriye, tavuk
- ✗ Domatesli Şehriye Çorbası · kullanılan: arpa şehriye, domates
- ✓ Tavuklu Mantarlı Arpa Şehriye Pilavı · kullanılan: arpa şehriye, tavuk
- ✗ Tavuklu Ankara Tava · kullanılan: arpa şehriye, tavuk, domates
- ✓ Cipsli Tavuklu Arpa Şehriye Salatası · kullanılan: arpa şehriye, tavuk

**kıyma, patlıcan, biber** — isabet 80%, malzeme kapsama 100%
- ✓ Karnıyarık · kullanılan: kıyma, patlıcan, biber
- ✓ Fırında Kıymalı Patlıcan · kullanılan: kıyma, patlıcan, biber
- ✗ Köfteli Patlıcan Yemeği · kullanılan: kıyma, patlıcan, biber
- ✓ Fırında Patlıcan Kebabı · kullanılan: kıyma, patlıcan, biber
- ✓ Kızartmasız Kıymalı Patlıcan Musakka · kullanılan: kıyma, patlıcan, biber

**yumurta, patates, un** — isabet 40%, malzeme kapsama 100%
- ✗ Çıtır Patates Kızartması · kullanılan: patates, un
- ✓ Kaşarlı Patates Mücveri · kullanılan: yumurta, patates, un
- ✗ Yumurtalı Patates Tava · kullanılan: yumurta, patates
- ✓ Kaşar Peynirli Patatesli Omlet · kullanılan: yumurta, patates
- ✗ Tavada Patates Böreği · kullanılan: yumurta, patates, un

**pirinç, kıyma, soğan, üzüm** — isabet 20%, malzeme kapsama 100%
- ✗ Divriği Pilavı · kullanılan: pirinç, soğan, üzüm
- ✗ Kıymalı Ayva Dolması · kullanılan: pirinç, kıyma, soğan
- ✗ Elma Dolması · kullanılan: pirinç, kıyma, soğan
- ✓ Etli Yaprak Sarması · kullanılan: pirinç, kıyma, soğan
- ✗ İşkembe Dolması · kullanılan: pirinç, kıyma, soğan

## 4. Sorgu bazında sonuçlar: ayar seti (varsayılan sistem)

**kıyma, patlıcan, domates, soğan** — isabet 80%, malzeme kapsama 100%
- ✓ Fırında Kıymalı Patlıcan · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Fırında Patlıcan Kebabı · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Köfteli Patlıcan Yemeği · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Kızartmasız Kıymalı Patlıcan Musakka · kullanılan: kıyma, patlıcan, domates, soğan
- ✗ Köfteli Patlıcan Sarması · kullanılan: kıyma, patlıcan, domates, soğan

**yumurta, domates, biber** — isabet 80%, malzeme kapsama 100%
- ✓ Menemen · kullanılan: yumurta, domates, biber
- ✓ Domates Soslu Yumurta (Uova in Purgatorio) · kullanılan: yumurta, domates, biber
- ✗ Biberli Mantarlı Omlet · kullanılan: yumurta, domates, biber
- ✓ Kıymalı Yumurta · kullanılan: yumurta, domates, biber
- ✓ Sahanda Yumurta · kullanılan: yumurta

**mercimek, soğan, havuç** — isabet 100%, malzeme kapsama 100%
- ✓ Kırmızı Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Lokanta Usulü Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Vitamin Deposu Çorba (Kereviz, Patates, Havuç ve Mercimek) · kullanılan: mercimek, soğan, havuç
- ✓ Yeşil Mercimek Çorbası · kullanılan: mercimek, soğan
- ✓ Mercimek Köftesi · kullanılan: mercimek, soğan

**tavuk, mantar, krema** — isabet 100%, malzeme kapsama 100%
- ✓ Kremalı Mantarlı Tavuklu Makarna · kullanılan: tavuk, mantar, krema
- ✓ Kremalı Tavuk (à la King) · kullanılan: tavuk, mantar, krema
- ✓ Fırında Kremalı Salçalı Tavuk · kullanılan: tavuk, krema
- ✓ Kekikli Tavuk ve Kremalı Erişte · kullanılan: tavuk, krema
- ✓ Kremalı Tavuk Güveci · kullanılan: tavuk

**brokoli, limon, enginar, havuç** — isabet 100%, malzeme kapsama 100%
- ✓ Zeytinyağlı Brokoli Yemeği · kullanılan: brokoli, havuç
- ✓ Garnitürlü Zeytinyağlı Enginar · kullanılan: limon, enginar
- ✓ Brokoli Çorbası · kullanılan: brokoli, havuç
- ✓ Sütlü Brokoli Çorbası · kullanılan: brokoli, havuç
- ✓ Ege Usulü Enginar · kullanılan: limon, enginar

**ıspanak, yoğurt, sarımsak** — isabet 100%, malzeme kapsama 100%
- ✓ Ispanaklı Boranı · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Yoğurtlu Ispanak Çorbası · kullanılan: ıspanak, yoğurt
- ✓ Ispanaklı Çorba · kullanılan: ıspanak, yoğurt
- ✓ Ispanaklı Yumurta · kullanılan: ıspanak
- ✓ Ispanaklı Gül Böreği · kullanılan: ıspanak, yoğurt

**pırasa, havuç, pirinç, limon** — isabet 100%, malzeme kapsama 100%
- ✓ Pırasa Yemeği · kullanılan: pırasa, havuç, pirinç
- ✓ Etli Pırasa Kalyesi · kullanılan: pırasa, havuç, limon
- ✓ Yoğurtlu Pırasa ve Havuç Kavurması · kullanılan: pırasa, havuç
- ✓ Terbiyeli Pırasa Çorbası · kullanılan: pırasa, havuç
- ✓ Pırasalı Tavuk Çorbası (Cock-a-leekie) · kullanılan: pırasa, havuç, pirinç

**somon, limon, dereotu** — isabet 100%, malzeme kapsama 100%
- ✓ Fırında Patatesli ve Soslu Somon · kullanılan: somon, limon, dereotu
- ✓ Kızarmış Ekmekte Somon Tartar · kullanılan: somon, limon, dereotu
- ✓ Hollandaise Soslu Somon Fileto · kullanılan: somon, limon
- ✓ Somon Şiş · kullanılan: somon
- ✓ Mantarlı Ispanak Yatağında Somon · kullanılan: somon, limon

**kabak, yumurta, un, dereotu** — isabet 100%, malzeme kapsama 100%
- ✓ Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✓ Fırında Peynirli Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✓ Fırında Patatesli Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✓ Kabak Çorbası · kullanılan: kabak, un, dereotu
- ✓ Ispanak Mücveri · kullanılan: yumurta, un, dereotu

**nohut, soğan, salça** — isabet 100%, malzeme kapsama 100%
- ✓ Etsiz Nohut Yemeği · kullanılan: nohut, soğan, salça
- ✓ Arpacık Soğanlı Misket Köfteli Nohut · kullanılan: nohut, soğan, salça
- ✓ Etli Nohut · kullanılan: nohut, soğan, salça
- ✓ Nohut Tava · kullanılan: nohut, soğan, salça
- ✓ Misket Köfteli Nohut Yemeği · kullanılan: nohut, soğan, salça

**kuru fasulye, soğan, salça** — isabet 100%, malzeme kapsama 100%
- ✓ Etsiz Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ Sucuklu Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ Etli Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ Domates Soslu Fasulye (Baked Beans) · kullanılan: kuru fasulye, soğan, salça
- ✓ İspir Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça

**bulgur, domates, biber, soğan** — isabet 80%, malzeme kapsama 100%
- ✓ Sebzeli Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Domates Soslu Bulgurlu Köfte · kullanılan: bulgur, domates
- ✓ Köz Biberli Bulgur Salatası · kullanılan: bulgur, biber, soğan
- ✓ Soslu Bulgur Köftesi · kullanılan: bulgur, domates
- ✗ Herkes Beğendi · kullanılan: bulgur, soğan

**pirinç, tereyağı, şehriye** — isabet 80%, malzeme kapsama 100%
- ✓ Şehriyeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Sebzeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Zerdeçallı Şehriyeli Nohutlu Basmati Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tel Şehriyeli Bulgur Pilavı · kullanılan: tereyağı, şehriye
- ✗ Tereyağlı Erişte · kullanılan: tereyağı

**makarna, kıyma, domates** — isabet 100%, malzeme kapsama 100%
- ✓ Kıymalı Makarna · kullanılan: makarna, kıyma, domates
- ✓ Köfteli Domatesli Makarna · kullanılan: makarna, kıyma, domates
- ✓ Chili Mac (Kıymalı Fasulyeli Makarna) · kullanılan: makarna, kıyma, domates
- ✓ Etli Makarna · kullanılan: makarna
- ✓ Domatesli Makarna · kullanılan: makarna, domates

**süt, pirinç, şeker** — isabet 80%, malzeme kapsama 100%
- ✓ Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Fırında Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Pekmezli Kadayıflı Sütlaç · kullanılan: süt, pirinç, şeker
- ✗ Keşkül · kullanılan: süt, pirinç, şeker
- ✓ Muhallebi · kullanılan: süt, pirinç, şeker

**patates, yumurta, soğan** — isabet 100%, malzeme kapsama 100%
- ✓ Yumurtalı Patates Tava · kullanılan: patates, yumurta
- ✓ İspanyol Omleti (Tortilla Española) · kullanılan: patates, yumurta, soğan
- ✓ Kaşar Peynirli Patatesli Omlet · kullanılan: patates, yumurta
- ✓ Kahvaltılık Patates Kavurması · kullanılan: patates, yumurta, soğan
- ✓ Patatesli Sucuklu Yumurta · kullanılan: patates, yumurta

**yoğurt, salatalık, sarımsak, nane** — isabet 40%, malzeme kapsama 100%
- ✓ Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✗ Yoğurtlu Tavuk Salatası · kullanılan: yoğurt, salatalık, sarımsak
- ✗ Semizotu Salatası · kullanılan: yoğurt, salatalık, sarımsak
- ✗ Yoğurtlu Kabak Mezesi · kullanılan: yoğurt, sarımsak
- ✓ Haydari · kullanılan: yoğurt, sarımsak, nane

**lahana, pirinç, kıyma** — isabet 80%, malzeme kapsama 100%
- ✓ Etli Lahana Sarması · kullanılan: lahana, pirinç, kıyma
- ✗ Kapuska · kullanılan: lahana, pirinç, kıyma
- ✓ Rize Etli Karalahana Sarması · kullanılan: pirinç, kıyma
- ✓ Zeytinyağlı Lahana Dolması · kullanılan: lahana, pirinç
- ✓ Bierock (Kıymalı Lahanalı Çörek) · kullanılan: lahana, kıyma

**elma, tarçın, un, şeker** — isabet 100%, malzeme kapsama 100%
- ✓ Elmalı Crisp (Apple Crisp) · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Portakallı Turta · kullanılan: elma, tarçın, un, şeker
- ✓ Amerikan Elmalı Turta · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Böğürtlenli Crumble (Kıtırlı Meyve Tatlısı) · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Pirog (Rus Elma Turtası) · kullanılan: elma, tarçın, un, şeker

**domates, salatalık, biber, soğan** — isabet 100%, malzeme kapsama 100%
- ✓ Çoban Salatası · kullanılan: domates, salatalık, biber, soğan
- ✓ Peynirli Salatalık Yelkenleri · kullanılan: domates, salatalık
- ✓ Gavurdağı Salatası · kullanılan: domates, biber, soğan
- ✓ Kahvaltılık Peynir Salatası · kullanılan: domates, biber, soğan
- ✓ Köz Biberli Bulgur Salatası · kullanılan: biber, soğan

**yufka, beyaz peynir, maydanoz** — isabet 100%, malzeme kapsama 100%
- ✓ Sigara Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Muska Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Kahvaltılık Mini Gözleme · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Kırpık Tava Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Gonca Gül Böreği · kullanılan: yufka, beyaz peynir, maydanoz

**tavuk, patates, biber** — isabet 100%, malzeme kapsama 100%
- ✓ Patatesli Tavuk Baget · kullanılan: tavuk, patates
- ✓ Fırında Kaşarlı Patatesli Tavuk · kullanılan: tavuk, patates, biber
- ✓ Tavuklu Türlü · kullanılan: tavuk, patates, biber
- ✓ Patates Püresinde Tavuk Sote · kullanılan: tavuk, patates, biber
- ✓ Fırında Kremalı Salçalı Tavuk · kullanılan: tavuk, patates

**un, yumurta, süt, şeker** — isabet 100%, malzeme kapsama 100%
- ✓ Kahvaltılık Krep · kullanılan: un, yumurta, süt
- ✓ Pankek · kullanılan: un, yumurta, süt, şeker
- ✓ Fırın Pankeki (Dutch Baby) · kullanılan: un, yumurta, süt, şeker
- ✓ Üç Sütlü Kek (Tres Leches) · kullanılan: un, yumurta, süt, şeker
- ✓ Süt Dilimi · kullanılan: un, yumurta, süt, şeker

**kıyma, soğan, galeta un** — isabet 100%, malzeme kapsama 100%
- ✓ İnegöl Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ Derin Dondurucuda Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ Köfteli Kağıt Kebabı · kullanılan: kıyma, soğan, galeta un
- ✓ Arpacık Soğanlı Misket Köfteli Nohut · kullanılan: kıyma, soğan, galeta un
- ✓ Menchi Katsu (Pane Kıyma Köftesi) · kullanılan: kıyma, soğan

**havuç, ceviz, tarçın** — isabet 100%, malzeme kapsama 100%
- ✓ Havuçlu Cevizli Tarçınlı Kek · kullanılan: havuç, ceviz, tarçın
- ✓ Mersin Cezeryesi · kullanılan: havuç, ceviz, tarçın
- ✓ Havuç Salatası · kullanılan: havuç
- ✓ Gajar ka Halwa (Hint Usulü Havuç Helvası) · kullanılan: havuç
- ✓ Patatesli Havuçlu Toplar · kullanılan: havuç
