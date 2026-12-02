# Değerlendirme sonuçları

Test seti: 25 sorgu · veritabanı: 20.000 tarif · her sorguda ilk 5 sonuç değerlendirildi. Komut: `python -m src.evaluate`

Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "kıyma, patlıcan" → karnıyarık, musakka…) **ilgili** sayılır.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| Sadece anlamsal benzerlik | 40% | 40% | 79% | 57% | 1.57 | 284 |
| Karma skor (eski sistem) | 87% | 84% | 99% | 97% | 0.82 | 245 |
| + nadirlik ağırlığı (IDF) | 89% | 84% | 99% | 97% | 0.84 | 316 |
| + yumuşak eksik cezası | 91% | 84% | 99% | 99% | 0.50 | 263 |
| + çeşitlilik (yeni sistem) | 91% | 84% | 100% | 99% | 0.50 | 249 |
| Yeni sistem, TF-IDF ile | 92% | 100% | 100% | 97% | 0.78 | 118 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor (sonuçlar tek malzemeye yığılıyor mu?).
- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.
- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi evde genelde bulunanlar hariç). Düşük olması iyidir.

## Sorgu bazında sonuçlar (yeni sistem)

**kıyma, patlıcan, domates, soğan** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Kızartmadan Patlıcan Musakka · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Kışlık Patlıcandan Karnıyarık · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Patlıcanlı Musakka · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Mantarlı Musakka · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Nefis Patlıcan Musakka · kullanılan: kıyma, patlıcan, domates, soğan

**yumurta, domates, biber** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Annemin Menemeni · kullanılan: yumurta, domates, biber
- ✓ Menemen Bol Biberli · kullanılan: yumurta, domates, biber
- ✓ Kahvaltı Menemeni · kullanılan: yumurta, domates, biber
- ✓ Güveçte Menemen (Videolu) · kullanılan: yumurta, domates, biber
- ✓ Menemen Kaşarlı · kullanılan: yumurta, domates, biber

**mercimek, soğan, havuç** — isabet 60% (eski: 60%), malzeme kapsama 100%
- ✗ İç Baklalı Çorba · kullanılan: mercimek, soğan, havuç
- ✗ Semizotu Sotesi · kullanılan: mercimek, soğan, havuç
- ✓ Anne Usulü Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Sarışın Mercimek Çorbam · kullanılan: mercimek, soğan, havuç
- ✓ Patatesli Mercimek Çorbası · kullanılan: mercimek, soğan, havuç

**tavuk, mantar, krema** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Fırında Tavuklu Mantar · kullanılan: tavuk, mantar, krema
- ✓ Tavuklu Mantarlı Krep · kullanılan: tavuk, mantar, krema
- ✓ Kremalı Tavuk Bonfile (Videolu) · kullanılan: tavuk, mantar, krema
- ✓ Kremalı Mantarlı Köri Soslu Tavuk · kullanılan: tavuk, mantar, krema
- ✓ Körili Mantarlı Tavuk · kullanılan: tavuk, mantar, krema

**brokoli, limon, enginar, havuç** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Brokoli Salatası (sağlıklı Leziz Ve Tabiki Pratik ) · kullanılan: brokoli, limon, havuç
- ✓ Nefis Zeytinyağlı Mantarlı Enginar (Bu Tarif Başka Yerde Yok) (Videolu) · kullanılan: limon, enginar, havuç
- ✓ Brokoli Mantı · kullanılan: brokoli, limon, havuç
- ✓ Haşlanmış Brokoli Garnitür · kullanılan: brokoli, limon, havuç
- ✓ Karışık Brüksel Lahanası Ve Brokoli Salatası · kullanılan: brokoli, limon, havuç

**ıspanak, yoğurt, sarımsak** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Yoğurtlu Ispanak Kavurma · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Sarımsaklı Yoğurtlu Ispanak Kavurması · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Nefis Ispanak Yoğurtlaması (Videolu) · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Yumurtalı Ispanak (Mutlaka Deneyin) (Videolu) · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Ispanak Ve Pırasa Kavurması · kullanılan: ıspanak, yoğurt, sarımsak

**pırasa, havuç, pirinç, limon** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Nefismi Nefis Tatlı Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Pratik Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Zeytinyağlı Salçasız Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Leziz Pırasa Yemeği · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Nohutlu Pırasa · kullanılan: pırasa, havuç, pirinç, limon

**somon, limon, dereotu** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Paket Somon · kullanılan: somon, limon, dereotu
- ✓ Labneli Somon Ezme · kullanılan: somon, limon, dereotu
- ✓ Tavada Somon Balığı Tarifi · kullanılan: somon, limon, dereotu
- ✓ Tütsülenmiş Somonlu Avokadolu Kuskus · kullanılan: somon, limon, dereotu
- ✓ Dereotlu Soslu Fırında Somon · kullanılan: somon, limon, dereotu

**kabak, yumurta, un, dereotu** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kabak Mucver · kullanılan: kabak, yumurta, un, dereotu
- ✓ Kabak Kaygana · kullanılan: kabak, yumurta, un, dereotu
- ✓ Kabaklı Ve Havuçlu Mücver · kullanılan: kabak, yumurta, un, dereotu
- ✓ Soğanlı Kabak Mücveri · kullanılan: kabak, yumurta, un, dereotu
- ✓ Leziz Mücver Tarifi · kullanılan: kabak, yumurta, un, dereotu

**nohut, soğan, salça** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Sade Sulu Nohut · kullanılan: nohut, soğan, salça
- ✓ Tencerede Nohut Yemeği · kullanılan: nohut, soğan, salça
- ✓ Şehriye Çorbası (Nohutlu) · kullanılan: nohut, soğan, salça
- ✓ Lokanta Usulü Etli Nohut Yemeği · kullanılan: nohut, soğan, salça
- ✗ Pırtımpırt Yemeği · kullanılan: nohut, soğan, salça

**kuru fasulye, soğan, salça** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Etsiz Kuru Fasülye · kullanılan: kuru fasulye, soğan, salça
- ✓ Lokum Gibı Kuru Fasulyem · kullanılan: kuru fasulye, soğan, salça
- ✓ Fasulye Kurusu Kavurması · kullanılan: kuru fasulye, soğan, salça
- ✓ Kavurmalı Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça
- ✓ Yoğun Kıvamlı Kuru Fasulye · kullanılan: kuru fasulye, soğan, salça

**bulgur, domates, biber, soğan** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Sebzeli Pilavım · kullanılan: bulgur, domates, biber, soğan
- ✓ Kıymetlimiz Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Sebzeli Bulgur Pilavı (Nefis Tam Ölçü) · kullanılan: bulgur, domates, biber, soğan
- ✓ Acılı Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Lokanta Usulü Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan

**pirinç, tereyağı, şehriye** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Şehriyeli Pilav (Tam Ölçülü) · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Şehriyeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Kolay Mı Kolay Şehriyeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Pirinç Pilavı (Ustasından Tane Tane) · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Kavurmalı Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye

**makarna, kıyma, domates** — isabet 80% (eski: 60%), malzeme kapsama 100%
- ✗ Ev Usulü Adana · kullanılan: makarna, kıyma, domates
- ✓ Makarnalı Köfte Kasesi · kullanılan: makarna, kıyma, domates
- ✓ Pratik Lazanya (Makarnalı) · kullanılan: makarna, kıyma, domates
- ✓ Tavuk Kıymalı Makarna · kullanılan: makarna, kıyma, domates
- ✓ Beşamel Soslu Makarna · kullanılan: makarna, kıyma, domates

**süt, pirinç, şeker** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Fırında Sütlaç (Nişastasız) · kullanılan: süt, pirinç, şeker
- ✓ Sütlaç ( En Az 20 Kişilik) · kullanılan: süt, pirinç, şeker
- ✓ Zahmetsiz Ve Bol Bereketli Fırın Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Nişastasız Pirinç Unsuz Tam Kıvamında Sütlaç Tarifi · kullanılan: süt, pirinç, şeker
- ✓ Çok Kolay Sütlaç · kullanılan: süt, pirinç, şeker

**patates, yumurta, soğan** — isabet 80% (eski: 100%), malzeme kapsama 100%
- ✓ Kahvaltık Kaşarlı Patates Tava · kullanılan: patates, yumurta, soğan
- ✓ 10 Dakikada Kahvaltılık Patates Tava · kullanılan: patates, yumurta, soğan
- ✗ Tombik Mücverler · kullanılan: patates, yumurta, soğan
- ✓ Çerçeveli Omlet · kullanılan: patates, yumurta
- ✓ İspanyol Omleti Tortilla Tarifi · kullanılan: patates, yumurta, soğan

**yoğurt, salatalık, sarımsak, nane** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Naneli Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ İftara Serinletici Cacık Tarifi · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Yazdan Kalma Salatalık İle Sarımsaklı Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Soğuk Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Cacık (Mis Kokulu) · kullanılan: yoğurt, salatalık, sarımsak, nane

**lahana, pirinç, kıyma** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Nefis Lahana Sarma · kullanılan: lahana, pirinç, kıyma
- ✓ Etli Lahana Sarma · kullanılan: lahana, pirinç, kıyma
- ✗ Bohça Dolması · kullanılan: lahana, pirinç, kıyma
- ✓ Pratik Lahana Sarması · kullanılan: lahana, pirinç, kıyma
- ✓ Etli Nefis Lahana Sarması · kullanılan: lahana, pirinç, kıyma

**elma, tarçın, un, şeker** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Elma Hoşafı · kullanılan: elma, tarçın, şeker
- ✗ Turta · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Kırıntı (Kolay Tatlı) · kullanılan: elma, tarçın, un, şeker
- ✓ Ağızda Dağılan Bisküvi Kıvamında Enfes Elmalı Turta ( Videolu) · kullanılan: elma, tarçın, un, şeker
- ✓ Tahinli Elmalı Galette · kullanılan: elma, tarçın, un, şeker

**domates, salatalık, biber, soğan** — isabet 60% (eski: 60%), malzeme kapsama 100%
- ✓ Acılı Ezme (Lahmacun Yanına Nefis) · kullanılan: domates, salatalık, biber, soğan
- ✗ Çingene Pilavı · kullanılan: domates, salatalık, biber, soğan
- ✓ Nar Ekşili Çoban Salatası · kullanılan: domates, salatalık, biber, soğan
- ✓ Çok Lezzetli Baharatlı Naneli Salata · kullanılan: domates, salatalık, biber, soğan
- ✗ Soğuk Domates Çorbası · kullanılan: domates, salatalık, biber, soğan

**yufka, beyaz peynir, maydanoz** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Baklavalık Yufkadan Porsiyonluk Peynirli Börek · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Çıtır Gözleme · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Tavada Çabuk Gözleme · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Galetalı Çıtır Börek · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Kırpık Börek (Su Böreği Lezzetinde) · kullanılan: yufka, beyaz peynir, maydanoz

**tavuk, patates, biber** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kağıtta Tavuk · kullanılan: tavuk, patates, biber
- ✓ Sebzeli Tavuk Sarma Ve Kajun Baharatlı Fırın Patates · kullanılan: tavuk, patates, biber
- ✓ Tencerede Tavuk · kullanılan: tavuk, patates, biber
- ✓ Tavuklu Nefis Fırın Kebabı · kullanılan: tavuk, patates, biber
- ✓ Sebzeli Tavuklu Patates · kullanılan: tavuk, patates, biber

**un, yumurta, süt, şeker** — isabet 80% (eski: 40%), malzeme kapsama 100%
- ✗ Tam İstediğin Poğaça · kullanılan: un, yumurta, süt, şeker
- ✓ Enfes Krep · kullanılan: un, yumurta, süt, şeker
- ✓ Muzlu Crepe (Krep) · kullanılan: un, yumurta, süt, şeker
- ✓ Pofuduk Krep · kullanılan: un, yumurta, süt, şeker
- ✓ Mini Pankek Tarifi · kullanılan: un, yumurta, süt, şeker

**kıyma, soğan, galeta un** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✗ Yağlı Kağıtta Kıymadan Yaprak Döner · kullanılan: kıyma, soğan, galeta un
- ✓ Puf Puf Köfte (Nefis) · kullanılan: kıyma, soğan, galeta un
- ✓ Tükürük Köftesi · kullanılan: kıyma, soğan, galeta un
- ✓ Dondurucuda Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ Nefis Kuru Köfte · kullanılan: kıyma, soğan, galeta un

**havuç, ceviz, tarçın** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Cezerye Tadında Havuç Bar · kullanılan: havuç, ceviz, tarçın
- ✓ Havuçlu Mozaik (Videolu) · kullanılan: havuç, ceviz, tarçın
- ✓ Enfes Havuç Topları (Cezerye) · kullanılan: havuç, ceviz, tarçın
- ✓ Anne Keki (Havuçlu Cevizli Tarçınlı) · kullanılan: havuç, ceviz, tarçın
- ✓ Havuçlu Bonbonlar · kullanılan: havuç, ceviz, tarçın
