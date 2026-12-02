# Değerlendirme sonuçları

Test seti: 25 sorgu · veritabanı: 20.000 tarif · her sorguda ilk 5 sonuç değerlendirildi. Komut: `python -m src.evaluate`

Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "kıyma, patlıcan" → karnıyarık, musakka…) **ilgili** sayılır.

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | Alınacak eksik (ort.) | Süre (ms) |
|---|---|---|---|---|---|---|
| Sadece anlamsal benzerlik | 41% | 40% | 80% | 59% | 1.71 | 67 |
| Karma skor (eski sistem) | 95% | 96% | 99% | 98% | 0.82 | 58 |
| + nadirlik ağırlığı (IDF) | 96% | 96% | 99% | 97% | 0.81 | 73 |
| + yumuşak eksik cezası | 96% | 100% | 99% | 97% | 0.49 | 64 |
| + çeşitlilik (yeni sistem) | 96% | 100% | 100% | 97% | 0.50 | 59 |
| Yeni sistem, TF-IDF ile | 95% | 92% | 100% | 97% | 0.78 | 28 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor (sonuçlar tek malzemeye yığılıyor mu?).
- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.
- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi evde genelde bulunanlar hariç). Düşük olması iyidir.

## Sorgu bazında sonuçlar (yeni sistem)

**kıyma, patlıcan, domates, soğan** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Patlıcan Musakka (Ocağın Üstünde) · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Kışlık Patlıcandan Karnıyarık · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ İslim Köfte · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Kızartmadan Karnıyarık · kullanılan: kıyma, patlıcan, domates, soğan
- ✓ Çok Lezzetli Karnı Yarık Tarifi · kullanılan: kıyma, patlıcan, domates, soğan

**yumurta, domates, biber** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Domatesli Biberli Göz Yumurta · kullanılan: yumurta, domates, biber
- ✓ Biberli Yumurta · kullanılan: yumurta, domates, biber
- ✓ Pastırmalı Yumurtalı Menemen · kullanılan: yumurta, domates, biber
- ✓ Nefis Menemen · kullanılan: yumurta, domates, biber
- ✓ Güveçte Menemen · kullanılan: yumurta, domates, biber

**mercimek, soğan, havuç** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kavrulmuş Sebzeli Nefis Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Çocukların Seveceği Tatda Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Şifası Bol Kerevizli Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Tereyağlı Sebzeli Mercimek Çorbası · kullanılan: mercimek, soğan, havuç
- ✓ Ev Usulü Mercimek Çorbası · kullanılan: mercimek, soğan, havuç

**tavuk, mantar, krema** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Enfes Mantarlı Tavuk · kullanılan: tavuk, mantar, krema
- ✓ Tavuk Göğüslü Kremalı Mantar · kullanılan: tavuk, mantar, krema
- ✓ Dereotlu Ve Kremalı Tavuk · kullanılan: tavuk, mantar, krema
- ✓ Fırında Tavuklu Mantar · kullanılan: tavuk, mantar, krema
- ✓ Tavuk Dünyası Mantarlı Kekikli Tavuk · kullanılan: tavuk, mantar, krema

**brokoli, limon, enginar, havuç** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Brokoli Buğulama · kullanılan: brokoli, limon, havuç
- ✓ Brokoli Salatası (sağlıklı Leziz Ve Tabiki Pratik ) · kullanılan: brokoli, limon, havuç
- ✓ İzmir Usulü Zeytinyağlı Enginar · kullanılan: limon, enginar, havuç
- ✓ Soslu Brokoli Haşlama (Çok Hafif) · kullanılan: brokoli, limon
- ✓ Haşlanmış Brokoli Garnitür · kullanılan: brokoli, limon, havuç

**ıspanak, yoğurt, sarımsak** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Yumurtalı Ispanak (Mutlaka Deneyin) (Videolu) · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Ispanak Tarator · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Ispanağı Sevdiren Yoğurtlu Cevizli Ispanak Meze · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Tereyağlı Yumurtalı Ispanak · kullanılan: ıspanak, yoğurt, sarımsak
- ✓ Havuçlu Ispanak Kavurması · kullanılan: ıspanak, yoğurt

**pırasa, havuç, pirinç, limon** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Nefismi Nefis Tatlı Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Leziz Pırasa Yemeği · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Ekşili Pirinçli Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Havuçlu Pirinçli Pırasa · kullanılan: pırasa, havuç, pirinç, limon
- ✓ Pırasa Yemeği Havuçlu Pirinçli (Yok Böyle Bir Lezzet) · kullanılan: pırasa, havuç, pirinç, limon

**somon, limon, dereotu** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Limonlu Baharatlı Somon · kullanılan: somon, limon, dereotu
- ✓ Somon · kullanılan: somon, limon
- ✓ Tütsülenmiş Somonlu Avokadolu Kuskus · kullanılan: somon, limon, dereotu
- ✓ Dereotlu Soslu Fırında Somon · kullanılan: somon, limon, dereotu
- ✓ Kinoalı Somon Marin · kullanılan: somon, limon, dereotu

**kabak, yumurta, un, dereotu** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kaşarlı Kolay Mücver · kullanılan: kabak, yumurta, un, dereotu
- ✓ 5 Dakikada Kabak Mücveri Tarifi (Nefis,sağlıklı) · kullanılan: kabak, yumurta, un, dereotu
- ✓ Peynirli Kabaklı Krep · kullanılan: kabak, yumurta, un, dereotu
- ✓ Kabaklı Pankek · kullanılan: kabak, yumurta, un, dereotu
- ✓ Yazın Vazgeçilmezi Kabak Mücver (Videolu) · kullanılan: kabak, yumurta, un, dereotu

**nohut, soğan, salça** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Sade Sulu Nohut · kullanılan: nohut, soğan, salça
- ✓ Enfes Nohut Yemeğim · kullanılan: nohut, soğan, salça
- ✓ Etli Soğanlı Nohut Yemeği · kullanılan: nohut, soğan, salça
- ✗ Zürbiye · kullanılan: nohut, soğan, salça
- ✓ Suda Bekletmeden Yaptığım Nohut Yemeğim · kullanılan: nohut, soğan, salça

**kuru fasulye, soğan, salça** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Lokum Gibı Kuru Fasulyem · kullanılan: kuru fasulye, soğan, salça
- ✓ Kuru Fasulye Yemeği (Etsiz) · kullanılan: kuru fasulye, soğan, salça
- ✓ Kuru Fasulye Kavurması · kullanılan: kuru fasulye, soğan, salça
- ✓ Taze Fasulye Kurusu Yemeği (Yöremdeki Adıyla Kabuklu Fasulye ) Çankırı Yöresine Ait… · kullanılan: kuru fasulye, soğan, salça
- ✓ Geleneksel Kuru Fasülye (Sucuklu) · kullanılan: kuru fasulye, soğan, salça

**bulgur, domates, biber, soğan** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Kolay Sebzeli Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan
- ✓ Bulgur Pilavı ( Domatesli) · kullanılan: bulgur, domates, biber, soğan
- ✗ Yağ Yakan Diyet Kabak Çorbası · kullanılan: bulgur, domates, biber, soğan
- ✓ Tel Tel Sebzeli Bulgur Pilavı (Kavrulmuş) · kullanılan: bulgur, domates, biber, soğan
- ✓ Sebzeli Ve Bulyonlu Bulgur Pilavı · kullanılan: bulgur, domates, biber, soğan

**pirinç, tereyağı, şehriye** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Pirinç Pilavı Tam Ölçü · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Pirinç Pilavı (Efsane Lezzet) · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Şehriyeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye
- ✓ Tereyağlı Şehriyeli Pirinç Pilavı (Tane tane) · kullanılan: pirinç, tereyağı, şehriye
- ✓ Kolay Mı Kolay Şehriyeli Pirinç Pilavı · kullanılan: pirinç, tereyağı, şehriye

**makarna, kıyma, domates** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ Bolonez Soslu Makarna (Makarnanın En Güzel Hali) · kullanılan: makarna, kıyma, domates
- ✗ Ev Usulü Adana · kullanılan: makarna, kıyma, domates
- ✓ Konserve Makarna · kullanılan: makarna, domates
- ✓ Tereyağlı Acı Soslu Makarna · kullanılan: makarna, domates
- ✓ Nefis Kıymalı Fırın Makarna · kullanılan: makarna, kıyma, domates

**süt, pirinç, şeker** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Pirinç Unlu Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Klasik Anne Sütlacı (Tam Kıvamında) · kullanılan: süt, pirinç, şeker
- ✓ Zahmetsiz Ve Bol Bereketli Fırın Sütlaç · kullanılan: süt, pirinç, şeker
- ✓ Nişastasız Pirinç Unsuz Tam Kıvamında Sütlaç Tarifi · kullanılan: süt, pirinç, şeker
- ✓ Çok Kolay Sütlaç · kullanılan: süt, pirinç, şeker

**patates, yumurta, soğan** — isabet 80% (eski: 100%), malzeme kapsama 100%
- ✓ Patatesli Nefis Mücver · kullanılan: patates, yumurta, soğan
- ✓ Patates Mücveri (Hash Browns) · kullanılan: patates, yumurta, soğan
- ✓ Patatesli Soğanlı Yumurta · kullanılan: patates, yumurta, soğan
- ✗ Peynirli Pritnisa · kullanılan: patates, yumurta, soğan
- ✓ 10 Dakikada Kahvaltılık Patates Tava · kullanılan: patates, yumurta, soğan

**yoğurt, salatalık, sarımsak, nane** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Baharatlı Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Sarımsaklı Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Enfes Cacık · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Serinletici Salatalıklı Haydari · kullanılan: yoğurt, salatalık, sarımsak, nane
- ✓ Cacık Tarifi (2 Dakikada ) · kullanılan: yoğurt, salatalık, sarımsak, nane

**lahana, pirinç, kıyma** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kolay Lahana Sarması · kullanılan: lahana, pirinç, kıyma
- ✓ Kara Lahana Sarması (Kıymalı) · kullanılan: lahana, pirinç, kıyma
- ✓ Kıymalı Lahana Sarma · kullanılan: lahana, pirinç, kıyma
- ✓ Tek Tek Sarmaya Gerek Kalmadan Pratik Lahana Sarması · kullanılan: lahana, pirinç, kıyma
- ✓ Soğansız Lahana Sarması · kullanılan: lahana, pirinç

**elma, tarçın, un, şeker** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Elmalı Şarlot · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Üçgen Kurabiye ( Vegan ) · kullanılan: elma, tarçın, un, şeker
- ✓ Tarçın Ve Ceviz Tabanlı Elmalı Tart · kullanılan: elma, tarçın, un, şeker
- ✓ Alt Üst Elmalı Kek (Az Malzemeli Çok Lezzetli) · kullanılan: elma, tarçın, un, şeker
- ✓ Elmalı Fındıklı Tart · kullanılan: elma, tarçın, un, şeker

**domates, salatalık, biber, soğan** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Antep Usulü Kimyonlu Kahvaltılık Domates Salatası · kullanılan: domates, salatalık, biber, soğan
- ✓ Acılı Ezme (Lahmacun Yanına Nefis) · kullanılan: domates, salatalık, biber, soğan
- ✓ Baharatlı Salata · kullanılan: domates, salatalık, biber, soğan
- ✓ Nar Ekşili Çoban Salatası · kullanılan: domates, salatalık, biber, soğan
- ✓ Pancarlı Çoban Salata · kullanılan: domates, salatalık, biber, soğan

**yufka, beyaz peynir, maydanoz** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Buzluk Böreğim · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Puf Böreği (Hazır Yufka Olduğuna İnanmayacaksınız) · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Banyolu Gözleme (Su Böreği Tadında) · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Midye Börek( Yapım Aşamalı) · kullanılan: yufka, beyaz peynir, maydanoz
- ✓ Pratik Sahur Böreği · kullanılan: yufka, beyaz peynir, maydanoz

**tavuk, patates, biber** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Kağıtta Tavuk · kullanılan: tavuk, patates, biber
- ✓ Fırında Nefis Tavuk Patates · kullanılan: tavuk, patates, biber
- ✓ Köy Tavuğu Haşlama · kullanılan: tavuk, patates, biber
- ✓ Patates Tavuk Tava · kullanılan: tavuk, patates, biber
- ✓ Fırında Soslu Kanat ve Patates · kullanılan: tavuk, patates, biber

**un, yumurta, süt, şeker** — isabet 80% (eski: 80%), malzeme kapsama 100%
- ✓ İncecik Krepler (Ben Bu İşi Biliyorum) · kullanılan: un, yumurta, süt, şeker
- ✓ İncecik Krepler (6 Adet Çıkıyor) · kullanılan: un, yumurta, süt, şeker
- ✓ Tam Buğday Unlu Sağlıklı Krep · kullanılan: un, yumurta, süt, şeker
- ✗ Sade Puf Poğaça (Lezzeti Şahane ) · kullanılan: un, yumurta, süt, şeker
- ✓ Krem Karemel · kullanılan: un, yumurta, süt, şeker

**kıyma, soğan, galeta un** — isabet 100% (eski: 100%), malzeme kapsama 100%
- ✓ Köfteli Soğan Kebabı · kullanılan: kıyma, soğan, galeta un
- ✓ Sahan Köfte · kullanılan: kıyma, soğan, galeta un
- ✓ Fırında Çöp Şiş Kıyma Kebabı · kullanılan: kıyma, galeta un
- ✓ Edirne Köftesi · kullanılan: kıyma, soğan, galeta un
- ✓ Fırında Kendi Yağında Anne Köftesi · kullanılan: kıyma, soğan, galeta un

**havuç, ceviz, tarçın** — isabet 100% (eski: 80%), malzeme kapsama 100%
- ✓ Havuçlu Toplar (Cezerye) · kullanılan: havuç, ceviz, tarçın
- ✓ Muhteşem Lezzetiyle Havuçlu Muhallebi · kullanılan: havuç, ceviz, tarçın
- ✓ Havuç Helvası · kullanılan: havuç, ceviz, tarçın
- ✓ Havuçlu Bonbonlar · kullanılan: havuç, ceviz, tarçın
- ✓ Çay Saatlerinin Efsane Lezzeti; Havuçlu Tarçınlı Kek · kullanılan: havuç, ceviz, tarçın
