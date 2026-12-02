# Değerlendirme sonuçları

Test seti: 25 sorgu · veritabanı: 20.000 tarif · her sorguda ilk 5 sonuç değerlendirildi. Komut: `python -m src.evaluate`

Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "kıyma, patlıcan" → karnıyarık, musakka…) **ilgili** sayılır.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| Sadece anlamsal benzerlik | 40% | 40% | 79% | 57% | 1.57 | 325 |
| Karma skor (eski sistem) | 87% | 84% | 99% | 97% | 0.82 | 57 |
| + nadirlik ağırlığı (IDF) | 89% | 84% | 99% | 97% | 0.84 | 71 |
| + yumuşak eksik cezası | 91% | 84% | 99% | 99% | 0.50 | 63 |
| + çeşitlilik | 91% | 84% | 100% | 99% | 0.50 | 61 |
| Yeni sistem: TF-IDF ile (varsayılan) | 92% | 100% | 100% | 97% | 0.78 | 28 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor (sonuçlar tek malzemeye yığılıyor mu?).
- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.
- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi evde genelde bulunanlar hariç). Düşük olması iyidir.

## Sorgu bazında sonuçlar (yeni sistem)

**kıyma, patlıcan, domates, soğan** — isabet 60% (eski: 80%), malzeme kapsama 100%
- ✓ Kızartma Yapmadan Fırında Patlıcan Oturtma · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Patlıcanlı Patatesli Musakka · kullanılan: kıyma, patlıcan, domates, soğan
- ✗ Patlıcanlı Yelpaze Kebabı · kullanılan: kıyma, patlıcan, domates, soğan
- ✗ Antep Usulü Patlıcan Kebap · kullanılan: kıyma, patlıcan, domates
- ✓ Tencerede Nefis Karnıyarık · kullanılan: kıyma, patlıcan, domates, soğan

**yumurta, domates, biber** — isabet 80% (eski: 100%), malzeme kapsama 100%
- ✓ Kahvaltı Menemeni · kullanılan: yumurta, domates, biber
- ✓ Buharda Yumurta · kullanılan: yumurta, domates, biber
- ✓ Menemen Kaşarlı · kullanılan: yumurta, domates, biber
- ✗ Beyaz Peynirli Sebzeli Omlet · kullanılan: yumurta, domates, biber
- ✓ Annemin Menemeni · kullanılan: yumurta, domates, biber

**mercimek, soğan, havuç** — isabet 100% (eski: 60%), malzeme kapsama 100%
- ✓ Süzme Yeşil Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Filinlendirilmiş Yeşil Mercimek Salatası · kullanılan: mercimek, soğan, havuç
- ✓ Sarışın Mercimek Çorbam · kullanılan: mercimek, soğan, havuç
- ✓ Zencefilli Mercimek Çorbası Tarifi · kullanılan: mercimek, soğan, havuç
- ✓ Süzme Mercimek Çorbası · kullanılan: mercimek, soğan, havuç

**tavuk, mantar, krema** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kremalı Tavuklu Mantar (Rus Düğün Yemeği) · kullanılan: tavuk, mantar, krema
- ✓ Tavuklu Mantarlı Krep · kullanılan: tavuk, mantar, krema
- ✓ Kremalı Tavuk Mantar Sote · kullanılan: tavuk, mantar, krema
- ✓ Kremalı Tavuk Bonfile (Videolu) · kullanılan: tavuk, mantar, krema
- ✓ Kremalı Mantarlı Tavuk Yemeği Parmak Yedirtir · kullanılan: tavuk, mantar, krema

**brokoli, limon, enginar, havuç** — isabet 80% (eski: 100%), malzeme kapsama 100%
- ✓ Zeytinyağlı Enginar (Düdüklü Tencerede 5 Dk) · kullanılan: limon, enginar, havuç
- ✓ Brokoli Salatası (sağlıklı Leziz Ve Tabiki Pratik ) · kullanılan: brokoli, limon, havuç
- ✗ Bahar Salatası · kullanılan: brokoli, limon, enginar, havuç
- ✓ Haşlanmış Brokoli Garnitür · kullanılan: brokoli, limon, havuç
- ✓ Portakallı Enginar (2 Kişilik) · kullanılan: limon, enginar, havuç

**ıspanak, yoğurt, sarımsak** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Ispanaklı Soğuk Çorba · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Sarımsaklı Yoğurtlu Ispanak Kavurması · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Ispanaklı Yoğurtlu Köfte · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Yumurtalı Ispanak (Mutlaka Deneyin) (Videolu) · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Yoğurtlu Ispanak Kavurma · kullanılan: ıspanak, yoğurt, sarımsak

**pırasa, havuç, pirinç, limon** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Zeytinyağlı Salçasız Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Portakal Sulu Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Pratik Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Salçalı Pırasa Yemeği · kullanılan: pırasa, havuç, pirinç
- ✓ Zeytinyağlı Mandalina Soslu Pırasa · kullanılan: pırasa, havuç, pirinç, limon

**somon, limon, dereotu** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Tavada Somon Balığı Tarifi · kullanılan: somon, limon, dereotu
- ✓ Dereotlu Soslu Fırında Somon · kullanılan: somon, limon, dereotu
- ✓ Kolay Izgara Somon · kullanılan: somon, limon
- ✓ Paket Somon · kullanılan: somon, limon, dereotu
- ✓ Labneli Somon Ezme · kullanılan: somon, limon, dereotu

**kabak, yumurta, un, dereotu** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kabak Mucver · kullanılan: kabak, yumurta, un, dereotu
- ✓ Mücver Tadında Tava Böreği (10 Dakikada Hazır) · kullanılan: kabak, yumurta, un, dereotu
- ✓ Kabaklı Ve Havuçlu Mücver · kullanılan: kabak, yumurta, un, dereotu
- ✓ Mücver Tarifi · kullanılan: kabak, yumurta, un, dereotu
- ✓ Soğanlı Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu

**nohut, soğan, salça** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Tencerede Nohut Yemeği · kullanılan: nohut, soğan, salça
- ✓ Sade Sulu Nohut · kullanılan: nohut, soğan, salça
- ✓ Kolay Etsiz Nohut Tarifi · kullanılan: nohut, soğan, salça
- ✓ Etsiz Nohut Yemeği Güveçte · kullanılan: nohut, soğan, salça
- ✓ Nohutlu Havuç Salatası · kullanılan: nohut, soğan, salça

**kuru fasulye, soğan, salça** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Fasulye Kurusu Kavurması · kullanılan: kuru fasulye, soğan, salça
- ✓ Etsiz Kuru Fasülye · kullanılan: kuru fasulye, soğan, salça
- ✓ Lokum Gibı Kuru Fasulyem · kullanılan: kuru fasulye, soğan, salça
- ✓ Kuru Fasulye Tarifi · kullanılan: kuru fasulye, soğan, salça
- ✓ Sütlü Kuru Fasulye (Yarılmadan) · kullanılan: kuru fasulye, soğan, salça

**bulgur, domates, biber, soğan** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Sebzeli Şehriyeli Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Acılı Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Tereyağlı Mis Gibi Tane Tane Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Sebzeli Pilavım · kullanılan: bulgur, domates, biber, soğan
- ✓ Kıymetlimiz Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan

**pirinç, tereyağı, şehriye** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Duvak Pilavını Aratmayan Pilav Üstü Tavuk · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Kavurmalı Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Şehriyeli Pilav (Tam Ölçülü) · kullanılan: pirinç, tereyağı, şehriye
- ✓ Pirinç Pilavı (Ustasından Tane Tane) · kullanılan: pirinç, tereyağı, şehriye
- ✓ Şehriyeli Pilav · kullanılan: pirinç, tereyağı, şehriye

**makarna, kıyma, domates** — isabet 100% (eski: 60%), malzeme kapsama 100%
- ✓ Beşamel Soslu Makarna · kullanılan: makarna, kıyma, domates
- ✓ Mantı Tadında Makarna (Videolu) · kullanılan: makarna, kıyma
- ✓ Tavuk Kıymalı Makarna · kullanılan: makarna, kıyma, domates
- ✓ Bolonez Tagliatelle · kullanılan: makarna, kıyma, domates
- ✓ Kıymalı Sebzeli Çubuk Makarna · kullanılan: makarna, kıyma, domates

**süt, pirinç, şeker** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Fırında Sütlaç (Nişastasız) · kullanılan: süt, pirinç, şeker
- ✓ Babaanne Sütlacı · kullanılan: süt, pirinç, şeker
- ✓ Üç Malzemeli Anne Sütlacı · kullanılan: süt, pirinç, şeker
- ✓ Zahmetsiz Ve Bol Bereketli Fırın Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Çok Kolay Sütlaç · kullanılan: süt, pirinç, şeker

**patates, yumurta, soğan** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Çerçeveli Omlet · kullanılan: patates, yumurta
- ✓ Kahvaltık Kaşarlı Patates Tava · kullanılan: patates, yumurta, soğan
- ✓ Yumurtalı Patates Kızartması · kullanılan: patates, yumurta
- ✓ Patates Sufle · kullanılan: patates, yumurta, soğan
- ✓ İspanyol Omleti Tortilla Tarifi · kullanılan: patates, yumurta, soğan

**yoğurt, salatalık, sarımsak, nane** — isabet 80% (eski: 100%), malzeme kapsama 100%
- ✓ Naneli Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Soğuk Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✗ Ferahlatıcı Yoğurtlu Salata · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ İftara Serinletici Cacık Tarifi · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Yazdan Kalma Salatalık İle Sarımsaklı Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane

**lahana, pirinç, kıyma** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Etli Lahana Sarma · kullanılan: lahana, pirinç, kıyma
- ✓ Pratik Lahana Sarması · kullanılan: lahana, pirinç, kıyma
- ✓ Elbistan Lahana Sarması Videolu · kullanılan: lahana, pirinç, kıyma
- ✗ Adım Adım Fotoğraflı Kıymalı Kapuska Tarifi · kullanılan: lahana, pirinç, kıyma
- ✓ Nefis Lahana Sarma · kullanılan: lahana, pirinç, kıyma

**elma, tarçın, un, şeker** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Ağızda Dağılan Bisküvi Kıvamında Enfes Elmalı Turta ( Videolu) · kullanılan: elma, tarçın, un, şeker
- ✓ Tarçınlı Elmalı Rulo Kek · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Pasta (Videolu) · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Kek (Yumuşak Pandispanya ) · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Galette (videolu) · kullanılan: elma, tarçın, un, şeker

**domates, salatalık, biber, soğan** — isabet 80% (eski: 60%), malzeme kapsama 100%
- ✓ Tavuklu Çoban Salata · kullanılan: domates, salatalık, biber, soğan
- ✗ Çingene Pilavı · kullanılan: domates, salatalık, biber, soğan
- ✓ Mevsim Salatası Tam Kıvamında · kullanılan: domates, salatalık, biber, soğan
- ✓ Çok Lezzetli Baharatlı Naneli Salata · kullanılan: domates, salatalık, biber, soğan
- ✓ Acılı Ezme (Lahmacun Yanına Nefis) · kullanılan: domates, salatalık, biber, soğan

**yufka, beyaz peynir, maydanoz** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Tavada Çabuk Gözleme · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Tava Böreği ( Ev yapımı şebit /sac ekmeği / açma ekmek ile ) · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Baklavalık Yufkadan Porsiyonluk Peynirli Börek · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Muazzam Peynirli Börek · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Kruvasan Tadında Galeta Unlu Börek · kullanılan: yufka, beyaz peynir, maydanoz

**tavuk, patates, biber** — isabet 80% (eski: 100%), malzeme kapsama 100%
- ✓ Pizza Tavasında Nar Gibi Tavuk · kullanılan: tavuk, patates, biber
- ✓ Tavuk Patates ( Fırında) · kullanılan: tavuk, patates
- ✓ Tencerede Tavuklu Patates Tava Yemeği · kullanılan: tavuk, patates, biber
- ✓ Kağıtta Tavuk · kullanılan: tavuk, patates, biber
- ✗ Fırın Ağzı · kullanılan: tavuk, patates, biber

**un, yumurta, süt, şeker** — isabet 80% (eski: 40%), malzeme kapsama 100%
- ✓ Muzlu Crepe (Krep) · kullanılan: un, yumurta, süt, şeker
- ✓ Damla Çikolatalı Kekler · kullanılan: un, yumurta, süt, şeker
- ✗ Erişte Tarifi · kullanılan: un, yumurta, süt
- ✓ Sadece 3 Malzeme İle Enfes Muhallebi · kullanılan: un, süt, şeker
- ✓ Nefis Pancake · kullanılan: un, yumurta, süt, şeker

**kıyma, soğan, galeta un** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Kokteyl Köfte Kanepeleri · kullanılan: kıyma, soğan, galeta un
- ✗ Yağlı Kağıtta Kıymadan Yaprak Döner · kullanılan: kıyma, soğan, galeta un
- ✓ Misket Köfteli Enginar · kullanılan: kıyma, soğan, galeta un
- ✓ Fırında Köfte Patates (Videolu) · kullanılan: kıyma, soğan, galeta un
- ✓ Köfteli Arpa Şehriye Çorbası · kullanılan: kıyma, soğan, galeta un

**havuç, ceviz, tarçın** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Masum Atıştırmalık 2 Hurmalı Havuçlu Bar Videolu · kullanılan: havuç, ceviz, tarçın
- ✓ Çikolatalı Havuçlu Cevizli Süper Kek · kullanılan: havuç, ceviz, tarçın
- ✓ Margarinsiz Havuçlu Islak Kurabiye · kullanılan: havuç, ceviz, tarçın
- ✓ Fit Havuçlu Tarçınlı Kek · kullanılan: havuç, ceviz, tarçın
- ✓ Krem Şantili Cevizli Tarçınlı Havuçlu Kek · kullanılan: havuç, ceviz, tarçın
