# Değerlendirme sonuçları

Test seti: 25 sorgu · veritabanı: 633 tarif · her sorguda ilk 5 sonuç değerlendirildi. Komut: `python -m src.evaluate`

Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "kıyma, patlıcan" → karnıyarık, musakka…) **ilgili** sayılır.

## 1. Arama yöntemlerinin karşılaştırması

Her yöntem iki ayarla çalıştırıldı. **Sadece benzerlik:** sonuçlar yalnızca yöntemin benzerlik puanıyla sıralanır, yöntemin kendi başarısını gösterir. **Tam sistem:** karma skor, nadirlik ağırlığı, yumuşak eksik cezası ve çeşitlilik eklenir; uygulamadaki hali budur. Embedding yöntemlerinde adaylara TF-IDF'in en iyi 300 adayı da eklenir. Gemini'nin süresi internet üzerinden yapılan isteği de içerir.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| TF-IDF · sadece benzerlik | 49% | 60% | 96% | 72% | 1.77 | 27 |
| TF-IDF · tam sistem | 62% | 84% | 100% | 84% | 1.48 | 60 |
| Yerel MiniLM · sadece benzerlik | 30% | 44% | 86% | 52% | 1.75 | 178 |
| Yerel MiniLM · tam sistem | 64% | 84% | 100% | 84% | 1.46 | 184 |
| Gemini embedding-001 · sadece benzerlik | 75% | 92% | 100% | 78% | 1.74 | 426 |
| Gemini embedding-001 · tam sistem | 70% | 84% | 100% | 84% | 1.52 | 406 |
| Gemini embedding-2 · sadece benzerlik | 82% | 92% | 99% | 75% | 1.74 | 440 |
| Gemini embedding-2 · tam sistem | 71% | 84% | 100% | 84% | 1.51 | 435 |

### Sorgu bazında isabet@5 (tam sistem)

| Sorgu | TF-IDF | Yerel MiniLM | Gemini embedding-001 | Gemini embedding-2 |
|---|---|---|---|---|
| kıyma, patlıcan, domates, soğan | 60% | 60% | 60% | 80% |
| yumurta, domates, biber | 0% | 0% | 0% | 0% |
| mercimek, soğan, havuç | 80% | 60% | 80% | 80% |
| tavuk, mantar, krema | 60% | 60% | 60% | 60% |
| brokoli, limon, enginar, havuç | 100% | 100% | 100% | 100% |
| ıspanak, yoğurt, sarımsak | 60% | 60% | 80% | 80% |
| pırasa, havuç, pirinç, limon | 40% | 60% | 80% | 60% |
| somon, limon, dereotu | 80% | 60% | 80% | 80% |
| kabak, yumurta, un, dereotu | 80% | 80% | 80% | 80% |
| nohut, soğan, salça | 40% | 60% | 60% | 60% |
| kuru fasulye, soğan, salça | 80% | 80% | 80% | 80% |
| bulgur, domates, biber, soğan | 60% | 40% | 40% | 40% |
| pirinç, tereyağı, şehriye | 80% | 80% | 100% | 100% |
| makarna, kıyma, domates | 100% | 100% | 100% | 100% |
| süt, pirinç, şeker | 60% | 60% | 60% | 60% |
| patates, yumurta, soğan | 80% | 100% | 100% | 100% |
| yoğurt, salatalık, sarımsak, nane | 0% | 20% | 20% | 20% |
| lahana, pirinç, kıyma | 20% | 20% | 20% | 20% |
| elma, tarçın, un, şeker | 80% | 60% | 80% | 80% |
| domates, salatalık, biber, soğan | 20% | 20% | 40% | 40% |
| yufka, beyaz peynir, maydanoz | 100% | 100% | 100% | 100% |
| tavuk, patates, biber | 100% | 100% | 100% | 100% |
| un, yumurta, süt, şeker | 40% | 60% | 60% | 100% |
| kıyma, soğan, galeta un | 80% | 100% | 100% | 100% |
| havuç, ceviz, tarçın | 60% | 60% | 60% | 60% |

## 2. Sıralama özelliklerinin etkisi

Aynı test seti yerel MiniLM embedding'iyle, her satırda bir özellik eklenerek çalıştırıldı.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| Sadece anlamsal benzerlik | 30% | 44% | 86% | 52% | 1.75 | 183 |
| Karma skor (eski sistem) | 55% | 72% | 97% | 85% | 1.70 | 182 |
| + nadirlik ağırlığı (IDF) | 61% | 72% | 100% | 85% | 1.66 | 184 |
| + yumuşak eksik cezası | 64% | 84% | 100% | 84% | 1.46 | 183 |
| + çeşitlilik | 64% | 84% | 100% | 84% | 1.46 | 183 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor (sonuçlar tek malzemeye yığılıyor mu?).
- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.
- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi evde genelde bulunanlar hariç). Düşük olması iyidir.

## 3. Sorgu bazında sonuçlar (varsayılan sistem: Embedding – Gemini (gemini-embedding-2))

**kıyma, patlıcan, domates, soğan** — isabet 80% (eski sistem: 60%), malzeme kapsama 100%
- ✓ Karnıyarık · kullanılan: kıyma, patlıcan, domates, soğan
- ✗ Köfteli Patlıcan Sarması · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Fırında Kıymalı Patlıcan · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Kızartmasız Kıymalı Patlıcan Musakka · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Fırında Patlıcan Kebabı · kullanılan: kıyma, patlıcan, domates, soğan

**yumurta, domates, biber** — isabet 0% (eski sistem: 0%), malzeme kapsama 100%
- ✗ Biberli Mantarlı Omlet · kullanılan: yumurta, domates, biber
- ✗ Domates Soslu Gnocchi · kullanılan: yumurta, domates, biber
- ✗ Biber Kavurması · kullanılan: domates, biber
- ✗ Karnıyarık Börek · kullanılan: yumurta, domates, biber
- ✗ Kıymalı Kaşarlı Krep · kullanılan: yumurta, domates, biber

**mercimek, soğan, havuç** — isabet 80% (eski sistem: 60%), malzeme kapsama 100%
- ✓ Kırmızı Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Lokanta Usulü Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Vitamin Deposu Çorba (Kereviz, Patates, Havuç ve Mercimek) · kullanılan: mercimek, soğan, havuç
- ✗ Mahluta Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Mercimek Köftesi · kullanılan: mercimek, soğan

**tavuk, mantar, krema** — isabet 60% (eski sistem: 80%), malzeme kapsama 100%
- ✓ Kremalı Mantarlı Tavuklu Makarna · kullanılan: tavuk, mantar, krema
- ✗ Alfredo Soslu Fettuccine · kullanılan: tavuk, mantar, krema
- ✓ Tavuklu Nachos · kullanılan: tavuk, mantar, krema
- ✗ Kremalı Mantar Çorbası · kullanılan: mantar, krema
- ✓ Kekikli Tavuk ve Kremalı Erişte · kullanılan: tavuk, krema

**brokoli, limon, enginar, havuç** — isabet 100% (eski sistem: 100%), malzeme kapsama 100%
- ✓ Zeytinyağlı Brokoli Yemeği · kullanılan: brokoli, havuç
- ✓ Ege Usulü Enginar · kullanılan: limon, enginar
- ✓ Sütlü Brokoli Çorbası · kullanılan: brokoli, havuç
- ✓ Enginar Çorbası · kullanılan: enginar, havuç
- ✓ Brokoli Çorbası · kullanılan: brokoli, havuç

**ıspanak, yoğurt, sarımsak** — isabet 80% (eski sistem: 0%), malzeme kapsama 100%
- ✓ Ispanaklı Çorba · kullanılan: ıspanak, yoğurt
- ✓ Ispanaklı Gül Böreği · kullanılan: ıspanak, yoğurt
- ✓ Yoğurtlu Ispanak Çorbası · kullanılan: ıspanak, yoğurt
- ✗ Pembe Sultan · kullanılan: yoğurt, sarımsak
- ✓ Patatesli Ispanak Graten · kullanılan: ıspanak, sarımsak

**pırasa, havuç, pirinç, limon** — isabet 60% (eski sistem: 20%), malzeme kapsama 100%
- ✓ Pırasa Yemeği · kullanılan: pırasa, havuç, pirinç
- ✓ Yoğurtlu Pırasa ve Havuç Kavurması · kullanılan: pırasa, havuç
- ✗ Fırında Sebzeli Alaska Balığı · kullanılan: pırasa, limon
- ✓ Terbiyeli Pırasa Çorbası · kullanılan: pırasa, havuç
- ✗ İç Pilavlı Tavuk Dolması · kullanılan: havuç, pirinç, limon

**somon, limon, dereotu** — isabet 80% (eski sistem: 40%), malzeme kapsama 100%
- ✓ Fırında Patatesli ve Soslu Somon · kullanılan: somon, limon, dereotu
- ✓ Hollandaise Soslu Somon Fileto · kullanılan: somon, limon
- ✓ Mantarlı Ispanak Yatağında Somon · kullanılan: somon, limon
- ✗ Ege Usulü Enginar · kullanılan: limon, dereotu
- ✓ Somon Şiş · kullanılan: somon

**kabak, yumurta, un, dereotu** — isabet 80% (eski sistem: 60%), malzeme kapsama 100%
- ✓ Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✓ Fırında Patatesli Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✓ Kabak Çorbası · kullanılan: kabak, un, dereotu
- ✓ Fırında Peynirli Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✗ Hidiv Çorbası · kullanılan: kabak, yumurta, un, dereotu

**nohut, soğan, salça** — isabet 60% (eski sistem: 60%), malzeme kapsama 100%
- ✓ Etsiz Nohut Yemeği · kullanılan: nohut, soğan, salça
- ✓ Etli Nohut · kullanılan: nohut, soğan, salça
- ✗ Hedik Çorbası · kullanılan: nohut, soğan, salça
- ✓ Arpacık Soğanlı Misket Köfteli Nohut · kullanılan: nohut, soğan, salça
- ✗ Salçalı Buğday Çorbası · kullanılan: nohut, soğan, salça

**kuru fasulye, soğan, salça** — isabet 80% (eski sistem: 80%), malzeme kapsama 100%
- ✓ Etsiz Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ Etli Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ Sucuklu Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ İspir Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✗ Vardabit Paçası · kullanılan: kuru fasulye, salça

**bulgur, domates, biber, soğan** — isabet 40% (eski sistem: 40%), malzeme kapsama 100%
- ✓ Sebzeli Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Patlıcanlı Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✗ Pirpirim Aşı · kullanılan: bulgur, domates, biber, soğan
- ✗ Zeytinyağlı Patlıcan · kullanılan: domates, biber, soğan
- ✗ Kahvaltılık Peynir Salatası · kullanılan: domates, biber, soğan

**pirinç, tereyağı, şehriye** — isabet 100% (eski sistem: 80%), malzeme kapsama 100%
- ✓ Şehriyeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Zerdeçallı Şehriyeli Nohutlu Basmati Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Sebzeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Ali Paşa Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tel Şehriyeli Bulgur Pilavı · kullanılan: tereyağı, şehriye

**makarna, kıyma, domates** — isabet 100% (eski sistem: 100%), malzeme kapsama 100%
- ✓ Kıymalı Makarna · kullanılan: makarna, kıyma, domates
- ✓ Köfteli Domatesli Makarna · kullanılan: makarna, kıyma, domates
- ✓ Domatesli Makarna · kullanılan: makarna, domates
- ✓ Mantı Makarna · kullanılan: makarna, kıyma
- ✓ Kırmızı Biberli Makarna · kullanılan: makarna, domates

**süt, pirinç, şeker** — isabet 60% (eski sistem: 60%), malzeme kapsama 100%
- ✓ Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Fırında Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Pekmezli Kadayıflı Sütlaç · kullanılan: süt, pirinç, şeker
- ✗ Pirinç Unlu Glutensiz Islak Kek · kullanılan: süt, pirinç, şeker
- ✗ Pirinç Yufkasıyla Peynirli Tava Böreği · kullanılan: süt, pirinç

**patates, yumurta, soğan** — isabet 100% (eski sistem: 80%), malzeme kapsama 100%
- ✓ Yumurtalı Patates Tava · kullanılan: patates, yumurta
- ✓ Tavada Patates Böreği · kullanılan: patates, yumurta, soğan
- ✓ Patates Köftesi (Kıbrıs Köftesi) · kullanılan: patates, yumurta, soğan
- ✓ Terbiyeli Patates Çorbası · kullanılan: patates, yumurta, soğan
- ✓ Kahvaltılık Patates Kavurması · kullanılan: patates, yumurta, soğan

**yoğurt, salatalık, sarımsak, nane** — isabet 20% (eski sistem: 20%), malzeme kapsama 100%
- ✗ Semizotu Salatası · kullanılan: yoğurt, salatalık, sarımsak
- ✗ Mülayim Çorbası · kullanılan: yoğurt, sarımsak, nane
- ✗ Yoğurtlu Tavuk Salatası · kullanılan: yoğurt, salatalık, sarımsak
- ✗ Sıraysır Katma · kullanılan: yoğurt, nane
- ✓ Haydari · kullanılan: yoğurt, sarımsak, nane

**lahana, pirinç, kıyma** — isabet 20% (eski sistem: 0%), malzeme kapsama 100%
- ✗ Kadınbudu Köfte · kullanılan: pirinç, kıyma
- ✓ Zeytinyağlı Lahana Dolması · kullanılan: lahana, pirinç
- ✗ Köfteli Erzurum Çorbası · kullanılan: pirinç, kıyma
- ✗ Sütlaç · kullanılan: pirinç
- ✗ Lebeniye Çorbası · kullanılan: pirinç, kıyma

**elma, tarçın, un, şeker** — isabet 80% (eski sistem: 60%), malzeme kapsama 100%
- ✓ Elmalı Portakallı Turta · kullanılan: elma, tarçın, un, şeker
- ✓ Yalancı Tavuk Göğsü · kullanılan: tarçın, un, şeker
- ✗ Waffle · kullanılan: tarçın, un, şeker
- ✓ Havuçlu Cevizli Tarçınlı Kek · kullanılan: tarçın, un, şeker
- ✓ İçi Dolu Parmak Tatlısı · kullanılan: tarçın, un, şeker

**domates, salatalık, biber, soğan** — isabet 40% (eski sistem: 20%), malzeme kapsama 100%
- ✗ Tavuk Tantuni · kullanılan: domates, salatalık, biber, soğan
- ✓ Peynirli Salatalık Yelkenleri · kullanılan: domates, salatalık
- ✗ Zeytinyağlı Patlıcan · kullanılan: domates, biber, soğan
- ✓ Kahvaltılık Peynir Salatası · kullanılan: domates, biber, soğan
- ✗ Fırında Soslu Levrek · kullanılan: domates, biber, soğan

**yufka, beyaz peynir, maydanoz** — isabet 100% (eski sistem: 100%), malzeme kapsama 100%
- ✓ Sigara Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Kırpık Tava Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Gonca Gül Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Tavada Su Böreği · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Kahvaltılık Mini Gözleme · kullanılan: yufka, beyaz peynir, maydanoz

**tavuk, patates, biber** — isabet 100% (eski sistem: 100%), malzeme kapsama 100%
- ✓ Fırında Tavuk But · kullanılan: tavuk, patates, biber
- ✓ Tavuklu Türlü · kullanılan: tavuk, patates, biber
- ✓ Patates Püresinde Tavuk Sote · kullanılan: tavuk, patates, biber
- ✓ Beşamel Soslu Fırında Tavuklu Makarna · kullanılan: tavuk, patates, biber
- ✓ Fırında Sebzeli Tavuk · kullanılan: tavuk, patates, biber

**un, yumurta, süt, şeker** — isabet 100% (eski sistem: 20%), malzeme kapsama 100%
- ✓ Pankek · kullanılan: un, yumurta, süt, şeker
- ✓ Waffle · kullanılan: un, yumurta, süt, şeker
- ✓ Tencerede Sufle · kullanılan: un, yumurta, süt, şeker
- ✓ Kahvaltılık Krep · kullanılan: un, yumurta, süt
- ✓ 3 Kaşık Tatlısı · kullanılan: un, yumurta, süt, şeker

**kıyma, soğan, galeta un** — isabet 100% (eski sistem: 100%), malzeme kapsama 100%
- ✓ Derin Dondurucuda Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ İnegöl Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ Arpacık Soğanlı Misket Köfteli Nohut · kullanılan: kıyma, soğan, galeta un
- ✓ Rosto Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ Fırında Çanak Köfte · kullanılan: kıyma, soğan, galeta un

**havuç, ceviz, tarçın** — isabet 60% (eski sistem: 40%), malzeme kapsama 100%
- ✓ Havuçlu Cevizli Tarçınlı Kek · kullanılan: havuç, ceviz, tarçın
- ✓ İçi Dolu Parmak Tatlısı · kullanılan: ceviz, tarçın
- ✓ Elmalı Portakallı Turta · kullanılan: ceviz, tarçın
- ✗ Bafra Nokulu · kullanılan: ceviz, tarçın
- ✗ Ton Balıklı Golden Bowl · kullanılan: havuç, ceviz
