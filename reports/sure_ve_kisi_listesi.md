# Tarif Süreleri ve Kişi Sayıları

Tüm 633 tarifin sistemde kullanılan süresi (`sure_dk`) ve kişi sayısı (`porsiyon`).

**Süre kuralları**

- Süre yalnızca **aktif yapılış süresidir**: doğrama-hazırlama ve pişirme (kavurma, haşlama, fırında pişirme, kızartma vb.).
- Hiçbir bekleme sayılmaz: ıslatma, marine, mayalandırma, buzdolabında/dondurucuda dinlendirme, bulgur şişirme, tuzlu suda bekletme, demlendirme, soğutma.
- Üst sınır yoktur: pişirmesi uzun süren yemeklerde (kuzu tandır, lahana dolması gibi) gerçek yapılış süresi yazılıdır.
- 📝 işaretli tariflerin notunda gece boyu ıslatma ya da bekletme gerektiği yazılı.

**Kişi sayısı kuralları**

- Tarifte yazıyorsa o alındı; yoksa çorbalarda su miktarına, ana yemeklerde et-tavuk-balık gramajına (≈125 gr/kişi), pilav ve köftelerde pirinç-bulgur ölçüsüne göre hesaplandı.
- Sebze yemekleri ve zeytinyağlılar çoğunlukla ev usulü 4 kişilik kabul edildi.

Bir değer yanlış görünürse ilgili `data/recipes/<kategori>.json` dosyasında `sure_dk` ya da `porsiyon` değerini değiştirip `python -m src.preprocess` çalıştırmak yeterli.

## Çorbalar (91)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| corba-001 | Krem Gibi Sebzeli Tavuk Çorbası | 75 dk | 5 |
| corba-002 | Yayla Çorbası | 40 dk | 5 |
| corba-003 | Ezogelin Çorbası | 35 dk | 5 |
| corba-004 | Sütlü Domates Çorbası | 35 dk | 4 |
| corba-005 | Kırmızı Mercimek Çorbası | 45 dk | 8 |
| corba-006 | Mantar Çorbası | 35 dk | 4 |
| corba-007 | Şehriyeli Tavuk Suyu Çorbası | 70 dk | 4 |
| corba-008 | Erişteli Yoğurt Çorbası | 45 dk | 4 |
| corba-009 | Brokoli Çorbası | 45 dk | 5 |
| corba-010 | Erişteli Yeşil Mercimek Çorbası | 60 dk | 6 |
| corba-011 | Cennet Çorbası | 40 dk | 4 |
| corba-012 | Lokanta Usulü Mercimek Çorbası | 35 dk | 4 |
| corba-013 | Paça Tadında Tavuk Çorbası | 70 dk | 6 |
| corba-014 | Domatesli Şehriye Çorbası | 30 dk | 4 |
| corba-015 | Terbiyeli Patates Çorbası | 40 dk | 4 |
| corba-016 | Tarhana Çorbası | 30 dk | 4 |
| corba-017 | Erişteli Köfteli Çorba | 50 dk | 5 |
| corba-018 | Çeşmi Nigar Çorbası | 40 dk | 5 |
| corba-019 | Kremalı Mantar Çorbası | 35 dk | 5 |
| corba-020 | Tel Şehriyeli Tarhana Çorbası | 30 dk | 6 |
| corba-021 | Hanım Ağa Çorbası | 45 dk | 4 |
| corba-022 | Havuç Çorbası | 40 dk | 5 |
| corba-023 | Tutmaç Çorbası | 45 dk | 4 |
| corba-024 | Kremalı Sebze Çorbası | 40 dk | 5 |
| corba-025 | Arabaşı Çorbası | 75 dk | 5 |
| corba-026 | Terbiyeli Havuç Çorbası | 40 dk | 4 |
| corba-027 | Kıymalı Şehriye Çorbası | 30 dk | 4 |
| corba-028 | Yoğurtlu Dövme Çorbası 📝 | 60 dk | 4 |
| corba-029 | Lebeniye Çorbası | 45 dk | 4 |
| corba-030 | Terbiyeli İşkembe Çorbası | 85 dk | 6 |
| corba-031 | Fırında Közlenmiş Domates Çorbası | 60 dk | 4 |
| corba-032 | Anadolu Çorbası | 55 dk | 4 |
| corba-033 | Kabak Çorbası | 45 dk | 5 |
| corba-034 | Bulgur Köfteli Yoğurt Çorbası | 45 dk | 4 |
| corba-035 | Toyga Çorbası | 40 dk | 4 |
| corba-036 | Hasta Çorbası | 55 dk | 4 |
| corba-037 | Un Çorbası | 20 dk | 4 |
| corba-038 | Ispanaklı Çorba | 30 dk | 4 |
| corba-039 | Soğan Çorbası | 30 dk | 5 |
| corba-040 | Sütlü Brokoli Çorbası | 30 dk | 6 |
| corba-041 | Mahluta Çorbası | 45 dk | 5 |
| corba-042 | 4 Kaşık Çorbası | 45 dk | 4 |
| corba-043 | Kabaklı Havuçlu Patatesli Çorba | 40 dk | 4 |
| corba-044 | Muradiye Çorbası | 40 dk | 4 |
| corba-045 | Andaloz Çorbası | 40 dk | 5 |
| corba-046 | Düğün Çorbası | 55 dk | 6 |
| corba-047 | Aşçıbaşı Çorbası | 70 dk | 5 |
| corba-048 | Yoğurtlu Yüksük Çorbası | 30 dk | 6 |
| corba-049 | Valide Sultan Çorbası | 60 dk | 6 |
| corba-050 | Kış Çorbası | 25 dk | 6 |
| corba-051 | Bebekler İçin Pirinç Çorbası | 30 dk | 2 |
| corba-052 | Sıkıcık Çorbası | 50 dk | 4 |
| corba-053 | Balkabağı Çorbası | 45 dk | 6 |
| corba-054 | Beyran Çorbası | 80 dk | 6 |
| corba-055 | Tavuklu Mısır Unu Çorbası | 20 dk | 4 |
| corba-056 | Mengen Çorbası | 40 dk | 4 |
| corba-057 | Nohutlu Tavuklu Paşa Çorbası | 65 dk | 5 |
| corba-058 | Toros Çorbası | 45 dk | 6 |
| corba-059 | Nohutlu Düğün Çorbası | 100 dk | 4 |
| corba-060 | Mülayim Çorbası | 25 dk | 4 |
| corba-061 | Tavuklu Yalancı İşkembe Çorbası | 45 dk | 4 |
| corba-062 | Salçalı Buğday Çorbası 📝 | 50 dk | 4 |
| corba-063 | Terbiyeli Pırasa Çorbası | 85 dk | 5 |
| corba-064 | Saray Çorbası | 50 dk | 4 |
| corba-065 | Karalahana Çorbası | 70 dk | 6 |
| corba-066 | Vitamin Deposu Çorba (Kereviz, Patates, Havuç ve Mercimek) | 45 dk | 6 |
| corba-067 | Acem Çorbası | 45 dk | 6 |
| corba-068 | Közlenmiş Patlıcan Çorbası | 45 dk | 5 |
| corba-069 | Bamya Çorbası | 70 dk | 5 |
| corba-070 | Köy Çorbası | 45 dk | 5 |
| corba-071 | Hedik Çorbası 📝 | 80 dk | 5 |
| corba-072 | Etli Çorba | 110 dk | 4 |
| corba-073 | Naneli Soslu Valide Sultan Çorbası | 60 dk | 5 |
| corba-074 | Yoğurtlu Ispanak Çorbası | 45 dk | 4 |
| corba-075 | Yeşil Mercimek Çorbası | 50 dk | 8 |
| corba-076 | Mısır Unlu Cennet Çorbası | 35 dk | 5 |
| corba-077 | Nohutlu Yarma Çorbası | 30 dk | 5 |
| corba-078 | Karnabahar Çorbası | 40 dk | 5 |
| corba-079 | Kereviz Yaprağı Çorbası | 35 dk | 5 |
| corba-080 | İçli Köfte Çorbası | 75 dk | 6 |
| corba-081 | Yuvalama 📝 | 60 dk | 6 |
| corba-082 | Cimcik Çorbası | 40 dk | 4 |
| corba-083 | Mısır Çorbası | 35 dk | 5 |
| corba-084 | Kütahya Sıkıcık Çorbası | 35 dk | 4 |
| corba-085 | Köfteli Erzurum Çorbası | 50 dk | 5 |
| corba-086 | Pul Biberli Köz Patlıcan Çorbası | 40 dk | 4 |
| corba-087 | Balıkesir Etli Çorbası | 85 dk | 6 |
| corba-088 | Enginar Çorbası | 40 dk | 6 |
| corba-089 | Hidiv Çorbası | 40 dk | 4 |
| corba-090 | Soğuk Ayran Aşı Çorbası | 20 dk | 4 |
| corba-091 | Pirinçli Domates Çorbası | 35 dk | 6 |

## Kırmızı Et Yemekleri (90)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| et-001 | İçli Köfte | 80 dk | 6 |
| et-002 | İzmir Köfte | 80 dk | 4 |
| et-003 | Beyti Kebabı | 60 dk | 4 |
| et-004 | Kadınbudu Köfte | 55 dk | 4 |
| et-005 | Beşamel Soslu Mantarlı Patatesli Oturtma | 95 dk | 4 |
| et-006 | Patates Köftesi (Kıbrıs Köftesi) | 60 dk | 4 |
| et-007 | Karnıyarık | 60 dk | 4 |
| et-008 | Köfteli İslim Kebabı | 70 dk | 4 |
| et-009 | Püreli Tepsi Kebabı | 100 dk | 5 |
| et-010 | Ali Nazik Kebabı | 85 dk | 4 |
| et-011 | Kıymalı Rulo Patates | 75 dk | 4 |
| et-012 | Çökertme Kebabı | 40 dk | 3 |
| et-013 | Şehzade Kebabı | 90 dk | 6 |
| et-014 | Fırında Patlıcan Kebabı | 60 dk | 4 |
| et-015 | Fırında Köfte Patates | 70 dk | 4 |
| et-016 | Patatesli Sulu Köfte | 35 dk | 4 |
| et-017 | Beşamel Soslu Garnitürlü Köfte | 80 dk | 4 |
| et-018 | Fırında Patates Püreli Patlıcan Kebabı | 100 dk | 4 |
| et-019 | Hünkar Beğendi | 100 dk | 3 |
| et-020 | Fırında Soslu Köfte | 75 dk | 4 |
| et-021 | Soslu Biftek | 45 dk | 4 |
| et-022 | Patlıcan Kapama | 80 dk | 4 |
| et-023 | Kağıt Kebabı | 120 dk | 5 |
| et-024 | Arap Tava | 80 dk | 5 |
| et-025 | Sebzeli Kuşbaşı Etli Güveç | 75 dk | 4 |
| et-026 | Köfteli Patlıcan Sarması | 90 dk | 4 |
| et-027 | Arnavut Ciğeri | 30 dk | 4 |
| et-028 | Tepsi Kebabı | 75 dk | 4 |
| et-029 | Et Sote | 90 dk | 4 |
| et-030 | Belen Tava | 95 dk | 4 |
| et-031 | Kuru Köfte | 30 dk | 4 |
| et-032 | Rosto Köfte | 80 dk | 4 |
| et-033 | Patlıcan Musakka | 70 dk | 6 |
| et-034 | Patlıcanlı Ekmek Kebabı | 50 dk | 4 |
| et-035 | Fırında Kıymalı Patates Dizmesi | 60 dk | 4 |
| et-036 | Patates Püreli Köfte | 75 dk | 4 |
| et-037 | Kiremitte Soslu Köfte | 80 dk | 5 |
| et-038 | Sacda Et Sote | 60 dk | 6 |
| et-039 | Ekşili Köfte | 60 dk | 4 |
| et-040 | Fırında Rulo Köfte | 70 dk | 6 |
| et-041 | Terbiyeli Et Haşlama | 65 dk | 4 |
| et-042 | İnegöl Köfte 📝 | 35 dk | 5 |
| et-043 | Fırında Misket Köfteli Türlü | 70 dk | 6 |
| et-044 | Naneli Soslu Beyti Kebabı | 60 dk | 3 |
| et-045 | Et Kavurma | 75 dk | 4 |
| et-046 | Orman Kebabı | 60 dk | 3 |
| et-047 | Köfteli Bezelye Yemeği | 60 dk | 4 |
| et-048 | Çoban Kavurma | 60 dk | 6 |
| et-049 | Derin Dondurucuda Köfte | 35 dk | 6 |
| et-050 | Kızartmasız Kıymalı Patlıcan Musakka | 80 dk | 4 |
| et-051 | Patlıcanlı Beyti Kebabı | 100 dk | 4 |
| et-052 | Güveçte Soslu Köfte | 60 dk | 4 |
| et-053 | Patates Püresi Yatağında Et Sote | 90 dk | 4 |
| et-054 | Evde Döner 📝 | 40 dk | 4 |
| et-055 | Kıymalı Tirit | 50 dk | 4 |
| et-056 | Köfteli Hünkar Beğendi | 60 dk | 4 |
| et-057 | Marine Dana Antrikot | 30 dk | 4 |
| et-058 | Tantuni ve Lavaş | 60 dk | 6 |
| et-059 | Geleli Kebabı | 65 dk | 4 |
| et-060 | Köfteli Patlıcan Dizme | 75 dk | 4 |
| et-061 | Kızartmasız Fırında Köfte Patates | 60 dk | 5 |
| et-062 | Kuzu Tandır | 105 dk | 6 |
| et-063 | Etli Fajita | 30 dk | 4 |
| et-064 | Tas Kebabı | 65 dk | 4 |
| et-065 | Beef Stroganoff | 50 dk | 4 |
| et-066 | Bostan Kebabı | 90 dk | 6 |
| et-067 | Antep Tava | 105 dk | 6 |
| et-068 | Güveçte Et Sote | 50 dk | 4 |
| et-069 | Kıymalı Ali Nazik | 50 dk | 4 |
| et-070 | Fırında Patatesli Top Köfte | 60 dk | 4 |
| et-071 | Spiral Patlıcan Kebabı | 50 dk | 5 |
| et-072 | Şişte Milföylü Köfte | 60 dk | 4 |
| et-073 | Soğanlı Sarımsaklı Et Kavurma | 55 dk | 6 |
| et-074 | Fırında Çanak Köfte | 60 dk | 4 |
| et-075 | Köfteli Sebze Sarması | 70 dk | 4 |
| et-076 | Köfteli Kağıt Kebabı | 65 dk | 4 |
| et-077 | Kaşarlı Tas Kebabı | 50 dk | 9 |
| et-078 | Yelpaze Patlıcan Kebabı | 80 dk | 4 |
| et-079 | Köfteli Patlıcan Yemeği | 70 dk | 4 |
| et-080 | Dana Ciğer Sote | 30 dk | 6 |
| et-081 | Tepside İçli Köfte | 80 dk | 8 |
| et-082 | Kuzu Etli Keşkek | 105 dk | 8 |
| et-083 | Kitel | 90 dk | 6 |
| et-084 | Analı Kızlı | 90 dk | 6 |
| et-085 | Antep Yuvalaması | 100 dk | 6 |
| et-086 | Oruk Kebabı | 70 dk | 6 |
| et-087 | Ali Paşa Pilavı | 60 dk | 6 |
| et-088 | Fırında Kıymalı Patlıcan | 30 dk | 4 |
| et-089 | Beşamel Soslu Patlıcan Musakka | 55 dk | 4 |
| et-090 | Etli Bamya Yemeği | 40 dk | 4 |

## Tavuk Yemekleri (51)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| tavuk-001 | Tavuklu Sultan Kebabı | 80 dk | 6 |
| tavuk-002 | Tavuk Sote | 40 dk | 4 |
| tavuk-003 | Tavuklu Buğu Kebabı | 75 dk | 6 |
| tavuk-004 | Fırında Tavuk Şiş | 50 dk | 6 |
| tavuk-005 | Fırında Tavuk But | 70 dk | 3 |
| tavuk-006 | Çıtır Tavuk Kızartması | 30 dk | 4 |
| tavuk-007 | Mantarlı Tavuk Sote | 35 dk | 5 |
| tavuk-008 | Fırında Tavuklu Kabak | 80 dk | 5 |
| tavuk-009 | Beşamel Soslu Tavuk | 65 dk | 4 |
| tavuk-010 | Tavuk Fajita | 35 dk | 4 |
| tavuk-011 | Tavuklu Krep Bohçası | 80 dk | 4 |
| tavuk-012 | Yoğurtlu Marine Fırında Tavuk But | 75 dk | 4 |
| tavuk-013 | Patates Püresinde Tavuk Sote | 60 dk | 4 |
| tavuk-014 | Patates Lazanya | 65 dk | 4 |
| tavuk-015 | Patlıcan Lazanya (Hamursuz) | 70 dk | 5 |
| tavuk-016 | Fırında Bütün Tavuk | 105 dk | 4 |
| tavuk-017 | Fırında Çıtır Tavuk Çubukları | 45 dk | 3 |
| tavuk-018 | Fırında Sebzeli Tavuk | 70 dk | 5 |
| tavuk-019 | İç Pilavlı Tavuk Dolması | 100 dk | 6 |
| tavuk-020 | Tavuk Sarma | 50 dk | 6 |
| tavuk-021 | Fırında Kremalı Salçalı Tavuk | 55 dk | 4 |
| tavuk-022 | Patatesli Tavuk Baget | 50 dk | 4 |
| tavuk-023 | Terbiyeli Tavuk Haşlama | 70 dk | 4 |
| tavuk-024 | Fırında Tavuk Kanadı | 55 dk | 6 |
| tavuk-025 | Tavuklu Türlü | 55 dk | 4 |
| tavuk-026 | Çıtır Tavuk Baget | 40 dk | 6 |
| tavuk-027 | Patatesli Bezelyeli Beşamel Soslu Tavuk | 70 dk | 4 |
| tavuk-028 | Tavuklu Wrap | 30 dk | 4 |
| tavuk-029 | Tavuklu Patates Kroket | 60 dk | 4 |
| tavuk-030 | Baklavalık Yufkadan Tavuk Sarması | 55 dk | 4 |
| tavuk-031 | Tavuk Tantuni | 40 dk | 4 |
| tavuk-032 | Tavuk Saç Tava | 20 dk | 6 |
| tavuk-033 | Tavuk Butlu Topalak | 60 dk | 4 |
| tavuk-034 | Ev Yapımı Tavuk Burger | 30 dk | 4 |
| tavuk-035 | Tavuklu Taco | 70 dk | 4 |
| tavuk-036 | Ev Yapımı Tavuk Nugget | 30 dk | 3 |
| tavuk-037 | Kaşarlı Tavuk Nugget | 35 dk | 3 |
| tavuk-038 | Tavuklu Nachos | 60 dk | 3 |
| tavuk-039 | Fırında Kaşarlı Patatesli Tavuk | 65 dk | 4 |
| tavuk-040 | Hardallı Panko Tavuk | 25 dk | 4 |
| tavuk-041 | Cips Kaplamalı Tavuk | 25 dk | 4 |
| tavuk-043 | Tavuklu Keşkek | 55 dk | 6 |
| tavuk-044 | Hatay Usulü Tavuklu Dövme | 75 dk | 6 |
| tavuk-045 | Fırında Tavuklu Açık Biber Dolması | 60 dk | 6 |
| tavuk-046 | Pirinç Banması | 35 dk | 4 |
| tavuk-047 | Çin Usulü Ekşi Tatlı Tavuk | 40 dk | 5 |
| tavuk-048 | Tavuklu Arpa Şehriye Pilavı | 40 dk | 4 |
| tavuk-049 | Tavuklu Ankara Tava | 50 dk | 4 |
| tavuk-050 | Tavuklu Mantarlı Arpa Şehriye Pilavı | 45 dk | 4 |
| tavuk-051 | Tavuklu Bezelye Yemeği | 40 dk | 4 |
| tavuk-052 | Tavuklu Kabak Sandal | 60 dk | 4 |

## Balık ve Deniz Ürünleri (34)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| balik-001 | Fırında Soslu Levrek | 50 dk | 4 |
| balik-002 | Fırında Patatesli ve Soslu Somon | 60 dk | 4 |
| balik-003 | Fırında Patatesli Çipura | 60 dk | 4 |
| balik-004 | Fırında Palamut | 50 dk | 4 |
| balik-005 | Fırında Hamsi | 45 dk | 4 |
| balik-006 | Fırında Limonlu Levrek | 60 dk | 2 |
| balik-007 | Fırında Galeta Unlu Çıtır Uskumru ve Alabalık | 35 dk | 3 |
| balik-008 | Güveçte Hamsili Pilav | 60 dk | 6 |
| balik-009 | Fırında Sebzeli Alabalık | 45 dk | 4 |
| balik-010 | Fırında Sebzeli Karides Güveç | 85 dk | 4 |
| balik-011 | Ton Balıklı Köfte | 30 dk | 3 |
| balik-012 | Evde Sushi | 45 dk | 3 |
| balik-013 | Fırında İstavrit | 40 dk | 4 |
| balik-014 | Fish and Chips Usulü Çıtır Mezgit | 40 dk | 4 |
| balik-015 | Midye Dolma | 80 dk | 3 |
| balik-016 | Hollandaise Soslu Somon Fileto | 50 dk | 5 |
| balik-017 | Kalamar Tava | 25 dk | 4 |
| balik-018 | Sardalya Tava | 45 dk | 2 |
| balik-019 | Antakya Usulü Fırında Balık | 65 dk | 4 |
| balik-020 | Ton Balıklı Golden Bowl | 20 dk | 2 |
| balik-021 | Mantarlı Ispanak Yatağında Somon | 45 dk | 1 |
| balik-022 | Levrek Külbastı | 40 dk | 2 |
| balik-023 | Fırında Sebzeli Alaska Balığı | 105 dk | 4 |
| balik-024 | Fırında Sazan Balığı | 75 dk | 4 |
| balik-025 | Uskumru Pilaki | 70 dk | 4 |
| balik-026 | Tempura Karides | 30 dk | 2 |
| balik-027 | Çupralı Alaca Fasulye | 50 dk | 2 |
| balik-028 | Balık Ekmek | 30 dk | 3 |
| balik-029 | Somon Şiş | 40 dk | 3 |
| balik-030 | Çıtır Kalamar ve Tarator | 25 dk | 2 |
| balik-031 | Patatesli Ton Balığı Topları | 40 dk | 4 |
| balik-032 | İnci Kefalli Pilav Çevirme | 70 dk | 6 |
| balik-033 | Köri Soslu Palamut 📝 | 55 dk | 4 |
| balik-034 | Karnabahar Püreli Orkinos | 45 dk | 2 |

## Bakliyat ve Pilavlar (61)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| bakliyat-001 | Etli Kuru Fasulye 📝 | 60 dk | 4 |
| bakliyat-002 | Etli Nohut | 85 dk | 4 |
| bakliyat-003 | Mercimek Köftesi | 30 dk | 6 |
| bakliyat-004 | Fellah Köftesi | 55 dk | 6 |
| bakliyat-005 | Maklube | 75 dk | 6 |
| bakliyat-006 | Ankara Tava | 75 dk | 6 |
| bakliyat-007 | Özbek Pilavı | 50 dk | 6 |
| bakliyat-008 | Patlıcanlı Pilav Kapama | 90 dk | 4 |
| bakliyat-009 | Sebzeli Bulgur Pilavı | 55 dk | 6 |
| bakliyat-010 | Nohut Tava | 55 dk | 4 |
| bakliyat-011 | Sosyete Köftesi | 50 dk | 6 |
| bakliyat-012 | Yeşil Mercimekli Bulgur Pilavı | 45 dk | 6 |
| bakliyat-013 | Yeşil Mercimek Köftesi | 50 dk | 6 |
| bakliyat-014 | Yoğurtlu Bulgur Köftesi | 40 dk | 4 |
| bakliyat-015 | Falafel | 35 dk | 4 |
| bakliyat-016 | Misket Köfteli Nohut Yemeği | 50 dk | 4 |
| bakliyat-017 | Herkes Beğendi | 55 dk | 6 |
| bakliyat-018 | Sucuklu Kuru Fasulye 📝 | 60 dk | 6 |
| bakliyat-019 | Etsiz Nohut Yemeği 📝 | 80 dk | 6 |
| bakliyat-020 | Patlıcanlı Bulgur Pilavı | 30 dk | 6 |
| bakliyat-021 | Soslu Bulgur Köftesi | 40 dk | 6 |
| bakliyat-022 | Dereotlu Yoğurtlu Bulgur Köftesi | 30 dk | 4 |
| bakliyat-023 | Patlıcan Salatalı Bulgur Köftesi | 40 dk | 4 |
| bakliyat-024 | Sömelek Köfte | 40 dk | 4 |
| bakliyat-025 | Mercimek Mantısı | 45 dk | 4 |
| bakliyat-026 | Topalak Yemeği | 50 dk | 4 |
| bakliyat-027 | Antep Usulü Yağlı Köfte | 45 dk | 6 |
| bakliyat-028 | Nohutlu Mantı Yemeği | 60 dk | 4 |
| bakliyat-029 | Kuru Börülce Yemeği | 85 dk | 4 |
| bakliyat-030 | Kuru Barbunya Yemeği 📝 | 85 dk | 8 |
| bakliyat-031 | Nohut Köftesi | 35 dk | 4 |
| bakliyat-032 | Firik Pilavı | 25 dk | 4 |
| bakliyat-033 | Arpacık Soğanlı Misket Köfteli Nohut | 60 dk | 4 |
| bakliyat-034 | Domates Soslu Bulgurlu Köfte | 50 dk | 6 |
| bakliyat-035 | Lübnan Köftesi | 35 dk | 4 |
| bakliyat-036 | Mirik Köfte | 25 dk | 6 |
| bakliyat-037 | Pancarlı Humus Yatağında Falafel 📝 | 60 dk | 6 |
| bakliyat-038 | Kızarmış Yeşil Mercimek Köftesi | 45 dk | 4 |
| bakliyat-039 | Etsiz Kuru Fasulye 📝 | 60 dk | 6 |
| bakliyat-040 | Tel Şehriyeli Bulgur Pilavı | 30 dk | 4 |
| bakliyat-041 | Çakır Pilavı | 55 dk | 6 |
| bakliyat-042 | Bulgurlu Ekşili Köfte | 40 dk | 4 |
| bakliyat-043 | Keledoş | 85 dk | 6 |
| bakliyat-044 | Gaziantep Usulü Nohut Dürümü | 110 dk | 4 |
| bakliyat-045 | Tarhanalı Bulgur Köftesi | 40 dk | 4 |
| bakliyat-046 | İspir Kuru Fasulye | 110 dk | 4 |
| bakliyat-047 | Malatya Usulü Ekşili Köfte | 35 dk | 6 |
| bakliyat-048 | Vardabit Paçası 📝 | 80 dk | 6 |
| bakliyat-049 | İç Pilav | 30 dk | 6 |
| bakliyat-050 | Malatya Usulü Yumurtalı Kebap | 30 dk | 8 |
| bakliyat-051 | Şehriyeli Pirinç Pilavı | 30 dk | 6 |
| bakliyat-052 | Tereyağlı Sebzeli Pirinç Pilavı | 40 dk | 6 |
| bakliyat-053 | Garnitürlü Pirinç Pilavı | 30 dk | 5 |
| bakliyat-054 | Artan Pilavla Pirinç Köftesi | 30 dk | 4 |
| bakliyat-055 | Zerdeçallı Sebzeli Basmati Pilavı | 40 dk | 4 |
| bakliyat-056 | Havuçlu Kuş Üzümlü Basmati Pilavı | 40 dk | 6 |
| bakliyat-057 | Zerdeçallı Şehriyeli Nohutlu Basmati Pilavı | 45 dk | 4 |
| bakliyat-058 | Kaju Fıstıklı Zerdeçallı Basmati Pilavı | 35 dk | 4 |
| bakliyat-059 | Sebzeli Arpa Şehriye Pilavı | 40 dk | 6 |
| bakliyat-060 | Pırasalı Arpa Şehriye Risotto | 45 dk | 4 |
| bakliyat-061 | Midyesiz Midye Dolma (Ton Balıklı Pilav) | 35 dk | 5 |

## Sebze Yemekleri (56)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| sebze-001 | Kıymalı Taze Bezelye Yemeği | 40 dk | 4 |
| sebze-002 | Antep Usulü Etli Taze Fasulye | 75 dk | 4 |
| sebze-003 | Pirpirim Aşı | 50 dk | 4 |
| sebze-004 | Pirinçli Kabak Yemeği | 35 dk | 4 |
| sebze-005 | Pirinçli Semizotu Yemeği | 40 dk | 4 |
| sebze-006 | Patatesli Pirinç | 40 dk | 4 |
| sebze-007 | Kabak Mücveri | 30 dk | 4 |
| sebze-008 | Karnabahar Kızartması | 35 dk | 4 |
| sebze-009 | Fırında Patatesli Kabak Mücveri | 75 dk | 4 |
| sebze-010 | Fırında Beşamel Soslu Karnabahar | 55 dk | 4 |
| sebze-011 | Pirinçli Ispanak Yemeği | 35 dk | 4 |
| sebze-012 | Pırasa Yemeği | 45 dk | 4 |
| sebze-013 | Kabak Yemeği | 50 dk | 4 |
| sebze-014 | Çıtır Patates Kızartması | 25 dk | 3 |
| sebze-015 | Ratatuy | 60 dk | 6 |
| sebze-016 | Fırında Peynirli Kabak Mücveri | 55 dk | 4 |
| sebze-017 | Karnabahar Graten | 60 dk | 4 |
| sebze-018 | Patatesli Havuçlu Bezelye Yemeği | 55 dk | 4 |
| sebze-019 | Etsiz Bamya Yemeği | 40 dk | 4 |
| sebze-020 | Fırında Yoğurt Soslu Patates | 45 dk | 4 |
| sebze-021 | Fırında Soslu Karnabahar | 45 dk | 4 |
| sebze-022 | Fırında Pırasa Dilimleri | 70 dk | 4 |
| sebze-023 | Mantar Sote | 25 dk | 3 |
| sebze-024 | Patates Kroket | 60 dk | 4 |
| sebze-025 | Kabak Spagetti | 25 dk | 4 |
| sebze-026 | Fırında Kremalı Patates | 50 dk | 4 |
| sebze-027 | Beşamel Soslu Fırında Ispanak | 50 dk | 4 |
| sebze-028 | Yoğurtlu Karnabahar Kavurma | 30 dk | 4 |
| sebze-029 | Portakallı Kereviz Yemeği | 55 dk | 4 |
| sebze-030 | Yelpaze Patates | 40 dk | 4 |
| sebze-031 | Ispanaklı Fırın Patates | 55 dk | 4 |
| sebze-032 | Patatesli Ispanak Graten | 35 dk | 4 |
| sebze-033 | Yoğurtlu Semizotu Yemeği | 35 dk | 4 |
| sebze-034 | Patates Graten | 75 dk | 4 |
| sebze-035 | Hamursuz Patates Pizzası | 35 dk | 4 |
| sebze-036 | Patates Mantısı | 45 dk | 4 |
| sebze-037 | Fırında Kaşarlı Mantar | 40 dk | 3 |
| sebze-038 | Fırında Sebze Kebabı | 45 dk | 4 |
| sebze-039 | Taze Bakla Yemeği | 45 dk | 6 |
| sebze-040 | Terbiyeli Kereviz Yemeği | 50 dk | 4 |
| sebze-041 | Fırında Patlıcan Graten | 55 dk | 4 |
| sebze-042 | Tavada Patates Böreği | 35 dk | 4 |
| sebze-043 | Pırasa Kavurması | 45 dk | 4 |
| sebze-044 | Türlü | 60 dk | 6 |
| sebze-045 | Kereviz Sapı ve Yaprağı Yemeği | 45 dk | 4 |
| sebze-046 | Fırında Kabak Dizme | 60 dk | 4 |
| sebze-047 | Kiremitte Kaşarlı Mantar | 35 dk | 3 |
| sebze-048 | Ayvalı Portakallı Mandalinalı Kereviz Yemeği | 60 dk | 4 |
| sebze-049 | Tavada Karnabahar Sote | 25 dk | 4 |
| sebze-050 | Biber Kavurması | 40 dk | 4 |
| sebze-051 | Yoğurtlu Pırasa ve Havuç Kavurması | 30 dk | 4 |
| sebze-052 | Kabak Sinkonta | 75 dk | 4 |
| sebze-053 | Patates Püresi | 35 dk | 6 |
| sebze-054 | Kumpir | 40 dk | 4 |
| sebze-055 | Kırmızı Biber Yatağında Karışık Kızartma | 40 dk | 4 |
| sebze-056 | Kaşarlı Patates Mücveri | 30 dk | 4 |

## Zeytinyağlılar (19)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| zeytinyagli-001 | Zeytinyağlı Barbunya Pilaki | 70 dk | 4 |
| zeytinyagli-002 | Zeytinyağlı Barbunya Yemeği | 70 dk | 6 |
| zeytinyagli-003 | İç Bakla Yemeği | 40 dk | 4 |
| zeytinyagli-004 | Zeytinyağlı Enginar Dolması | 70 dk | 3 |
| zeytinyagli-005 | Garnitürlü Zeytinyağlı Enginar | 45 dk | 4 |
| zeytinyagli-006 | Zeytinyağlı Taze Fasulye | 60 dk | 4 |
| zeytinyagli-007 | Zeytinyağlı Patlıcan | 30 dk | 4 |
| zeytinyagli-008 | Zeytinyağlı Biber Dolması | 60 dk | 4 |
| zeytinyagli-009 | Zeytinyağlı Yaprak Sarması | 100 dk | 6 |
| zeytinyagli-010 | Zeytinyağlı Brokoli Yemeği | 40 dk | 4 |
| zeytinyagli-011 | Portakallı Zeytinyağlı Brüksel Lahanası | 40 dk | 4 |
| zeytinyagli-012 | Girit Usulü Bezelye | 40 dk | 4 |
| zeytinyagli-013 | Zeytinyağlı Lahana Dolması | 115 dk | 8 |
| zeytinyagli-014 | İmambayıldı | 80 dk | 6 |
| zeytinyagli-015 | Zeytinyağlı Kabak Çiçeği Dolması | 70 dk | 4 |
| zeytinyagli-016 | Ege Usulü Enginar | 75 dk | 4 |
| zeytinyagli-017 | Zeytinyağlı Girit Kabağı | 40 dk | 4 |
| zeytinyagli-018 | Antep Usulü Zeytinyağlı Kuru Dolma | 90 dk | 8 |
| zeytinyagli-019 | İç Baklalı Enginar | 60 dk | 6 |

## Makarnalar (36)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| makarna-001 | Ekşi Kremalı Karidesli Linguine | 25 dk | 2 |
| makarna-002 | Beşamel Soslu Fırında Tavuklu Makarna | 75 dk | 4 |
| makarna-003 | Ahtapotlu Spagetti | 25 dk | 2 |
| makarna-004 | Karidesli Mürekkep Balıklı Spagetti | 35 dk | 2 |
| makarna-005 | Lazanya | 75 dk | 6 |
| makarna-006 | Fırında Beşamel Soslu Makarna | 60 dk | 6 |
| makarna-007 | Kekikli Tavuk ve Kremalı Erişte | 40 dk | 2 |
| makarna-008 | Kendi Sosunda Pişen Kremalı Domatesli Makarna | 25 dk | 3 |
| makarna-009 | Kendini Kremalı Sanan Mantarlı Biberli Makarna | 35 dk | 5 |
| makarna-010 | Fırında Peynirli Makarna | 40 dk | 6 |
| makarna-011 | Kremalı Mantarlı Tavuklu Makarna | 30 dk | 3 |
| makarna-012 | Kıymalı Makarna | 30 dk | 4 |
| makarna-013 | Mac and Cheese | 25 dk | 3 |
| makarna-014 | Su Böreği Lezzetinde Fırında Makarna | 50 dk | 8 |
| makarna-015 | Bolonez Soslu Spagetti | 40 dk | 3 |
| makarna-016 | Pesto Soslu Makarna | 15 dk | 2 |
| makarna-017 | Tavuklu Lazanya | 75 dk | 6 |
| makarna-018 | Mantı Makarna | 50 dk | 6 |
| makarna-019 | Alfredo Soslu Fettuccine | 30 dk | 4 |
| makarna-020 | Ton Balıklı Makarna | 20 dk | 3 |
| makarna-021 | Köri Soslu Erişte | 35 dk | 4 |
| makarna-022 | Kırmızı Biberli Makarna | 30 dk | 5 |
| makarna-023 | Penne Arrabbiata | 25 dk | 3 |
| makarna-024 | Naneli Salçalı Makarna | 20 dk | 3 |
| makarna-025 | Tavuklu Labneli Makarna | 30 dk | 5 |
| makarna-026 | Karamelize Mantarlı Sebzeli Makarna | 35 dk | 3 |
| makarna-027 | Domates Soslu Gnocchi | 75 dk | 4 |
| makarna-028 | Gnocchi Patates Mantısı | 75 dk | 5 |
| makarna-029 | Köfteli Domatesli Makarna | 60 dk | 4 |
| makarna-030 | Makarna Böreği | 45 dk | 4 |
| makarna-031 | Tavuklu Sebzeli Noodle | 35 dk | 4 |
| makarna-032 | Tereyağlı Erişte | 20 dk | 4 |
| makarna-033 | Makarna Cipsi | 30 dk | 4 |
| makarna-034 | Domatesli Makarna | 25 dk | 3 |
| makarna-035 | Peynir Soslu Makarna | 20 dk | 2 |
| makarna-036 | Domates Soslu Sosisli Spagetti | 25 dk | 3 |

## Hamur İşleri (55)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| hamur-001 | Pirinç Yufkasıyla Peynirli Tava Böreği | 70 dk | 6 |
| hamur-002 | Hamsili Pilavlı Börek | 95 dk | 8 |
| hamur-003 | Evde Pizza | 50 dk | 8 |
| hamur-004 | Mayalı Poğaça | 40 dk | 8 |
| hamur-005 | Dereotlu Poğaça | 45 dk | 6 |
| hamur-006 | Pastane Poğaçası | 50 dk | 9 |
| hamur-007 | Açma | 70 dk | 10 |
| hamur-008 | Ispanaklı Gül Böreği | 60 dk | 6 |
| hamur-009 | Lor Peynirli Poğaça | 40 dk | 5 |
| hamur-010 | Çıtır Simit | 60 dk | 12 |
| hamur-011 | Sodalı Patatesli Börek | 55 dk | 8 |
| hamur-012 | Çiğ Börek | 60 dk | 6 |
| hamur-013 | Şerit Poğaça | 60 dk | 5 |
| hamur-014 | Haşhaşlı Mercimekli Afyon Bükmesi | 80 dk | 16 |
| hamur-015 | Tavada Su Böreği | 95 dk | 6 |
| hamur-016 | Biberli Ekmek | 50 dk | 8 |
| hamur-017 | Gonca Gül Böreği | 60 dk | 6 |
| hamur-018 | Sakallı Poğaça | 80 dk | 8 |
| hamur-019 | Cepli Sandviç Poğaça | 60 dk | 8 |
| hamur-020 | Kırpık Tava Böreği | 25 dk | 3 |
| hamur-021 | Milföy Mantısı | 50 dk | 4 |
| hamur-022 | Minik Kıymalı Pide | 65 dk | 6 |
| hamur-023 | Kaşarlı Peynirli Simit Poğaça | 60 dk | 8 |
| hamur-024 | Karnıyarık Börek | 75 dk | 6 |
| hamur-025 | Şiş Mantısı | 60 dk | 4 |
| hamur-026 | Arnavut Böreği | 90 dk | 8 |
| hamur-027 | Kayseri Yağlaması | 60 dk | 6 |
| hamur-028 | Sigara Böreği | 40 dk | 6 |
| hamur-029 | Venedik Poğaçası | 45 dk | 12 |
| hamur-030 | Kıymalı Kaşarlı Krep | 60 dk | 4 |
| hamur-031 | Patatesli Gözleme | 75 dk | 8 |
| hamur-032 | Bazlama | 50 dk | 6 |
| hamur-033 | Sade Katmer | 45 dk | 4 |
| hamur-034 | Karadeniz Pidesi | 55 dk | 4 |
| hamur-035 | Kruvasan | 70 dk | 8 |
| hamur-036 | İzmir Boyozu | 75 dk | 6 |
| hamur-037 | Sokak Simidi | 65 dk | 6 |
| hamur-038 | Katıklı Ekmek | 45 dk | 10 |
| hamur-039 | Peynirli Pide Poğaça | 55 dk | 8 |
| hamur-040 | Avcı Böreği | 60 dk | 5 |
| hamur-041 | Mısır Ekmeği | 55 dk | 8 |
| hamur-042 | Amasya Çöreği | 60 dk | 10 |
| hamur-043 | Pita Ekmeği | 35 dk | 5 |
| hamur-044 | Kayseri Açma Kete | 75 dk | 10 |
| hamur-045 | İnce Lavaş | 35 dk | 7 |
| hamur-046 | Tavuklu Milföy Böreği | 60 dk | 6 |
| hamur-047 | Bagel Sandviç | 70 dk | 9 |
| hamur-048 | Brötchen (Küçük Ekmek) | 50 dk | 10 |
| hamur-049 | Rulo Kat Poğaça | 45 dk | 5 |
| hamur-050 | Bafra Nokulu | 85 dk | 12 |
| hamur-051 | Pizza Börek | 50 dk | 6 |
| hamur-052 | Zeytin Ezmeli Açma | 60 dk | 10 |
| hamur-053 | Sarıyer Su Böreği | 85 dk | 10 |
| hamur-054 | Samsa Böreği | 90 dk | 8 |
| hamur-055 | Tahinli Pide | 50 dk | 10 |

## Kahvaltılık (37)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| kahvalti-001 | Kızartılmış Domatesli ve Avokadolu Ekmek | 15 dk | 2 |
| kahvalti-002 | Kuru Domates Salatası | 10 dk | 4 |
| kahvalti-003 | Peynirli Salatalık Yelkenleri | 20 dk | 2 |
| kahvalti-004 | Kahvaltılık Krep | 30 dk | 4 |
| kahvalti-005 | Pankek | 25 dk | 4 |
| kahvalti-006 | Çubuk Pişi | 30 dk | 4 |
| kahvalti-007 | Kaygana | 20 dk | 4 |
| kahvalti-008 | Kahvaltılık Mini Gözleme | 25 dk | 4 |
| kahvalti-009 | Waffle | 20 dk | 2 |
| kahvalti-010 | Kahvaltı Pidesi | 55 dk | 8 |
| kahvalti-011 | Mayalı Patatesli Pişi | 50 dk | 6 |
| kahvalti-012 | Kahvaltılık Minik Pizza | 25 dk | 4 |
| kahvalti-013 | Pişi Tadında Patatesli Lokma | 30 dk | 4 |
| kahvalti-014 | Yumurtalı Yufka Kızartması | 25 dk | 4 |
| kahvalti-015 | Kuymak (Mıhlama) | 15 dk | 2 |
| kahvalti-016 | Kekikli Domatesli Kahvaltılık | 20 dk | 2 |
| kahvalti-017 | Kahvaltılık Patates Kavurması | 20 dk | 3 |
| kahvalti-018 | Açık Tost | 15 dk | 2 |
| kahvalti-019 | İki Peynirli Omlet | 10 dk | 1 |
| kahvalti-020 | Kekikli Kaşarlı Domates | 20 dk | 2 |
| kahvalti-021 | Kaşarlı Patates Tava | 50 dk | 3 |
| kahvalti-022 | Yumurtalı Patates Tava | 15 dk | 2 |
| kahvalti-023 | Sütlü Biber Kavurması | 20 dk | 3 |
| kahvalti-024 | Börek Lezzetinde Patatesli Tuzlu Kek | 70 dk | 8 |
| kahvalti-025 | Kahvaltılık Peynir Salatası | 10 dk | 2 |
| kahvalti-026 | Salçalı Patatesli Sosis | 20 dk | 2 |
| kahvalti-027 | Kahvaltılık Yumurtalı Ekmek | 15 dk | 3 |
| kahvalti-028 | Çılbır | 15 dk | 2 |
| kahvalti-029 | Patates Röşti | 40 dk | 3 |
| kahvalti-030 | Kahvaltılık Peynir Topları | 30 dk | 4 |
| kahvalti-031 | Kahvaltılık Çemen (Acuka) | 10 dk | 6 |
| kahvalti-032 | Biberli Mantarlı Omlet | 20 dk | 1 |
| kahvalti-033 | Ayvalık Tostu | 20 dk | 2 |
| kahvalti-034 | Kuru Domatesli Zeytin Salatası | 20 dk | 4 |
| kahvalti-035 | Salçalı Kekikli Kahvaltılık Patates | 30 dk | 4 |
| kahvalti-036 | Patatesli Sucuklu Yumurta | 25 dk | 3 |
| kahvalti-037 | Kaşar Peynirli Patatesli Omlet | 15 dk | 1 |

## Salata ve Soğuk Mezeler (60)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| meze-001 | Yoğurtlu Tavuk Salatası | 50 dk | 4 |
| meze-002 | Tavuklu Makarna Salatası | 40 dk | 6 |
| meze-003 | Cipsli Tavuklu Arpa Şehriye Salatası | 60 dk | 4 |
| meze-004 | Çerkez Tavuğu | 60 dk | 4 |
| meze-005 | Hatay Usulü Kısır | 30 dk | 6 |
| meze-006 | Sıraysır Katma | 45 dk | 4 |
| meze-007 | Nohut Salatası | 15 dk | 4 |
| meze-008 | Yeşil Mercimek Salatası | 40 dk | 6 |
| meze-009 | Bulgur Salatası | 30 dk | 4 |
| meze-010 | Bat | 40 dk | 6 |
| meze-011 | Sandalda Patates | 40 dk | 6 |
| meze-012 | Etsiz Çiğ Köfte | 50 dk | 8 |
| meze-013 | Çin Salatası | 30 dk | 6 |
| meze-014 | Pirinç Salatası | 30 dk | 6 |
| meze-015 | Şalgamlı Pirinç Salatası | 30 dk | 8 |
| meze-016 | Şakşuka | 30 dk | 4 |
| meze-017 | Patlıcan Çığırtma | 50 dk | 4 |
| meze-018 | Haydari | 10 dk | 2 |
| meze-019 | Köz Biberli Yoğurtlu Patates Salatası | 50 dk | 6 |
| meze-020 | Yoğurtlu Patates Topları | 30 dk | 2 |
| meze-021 | Turşu Tadında Mor Lahana Salatası | 10 dk | 4 |
| meze-022 | Gavurdağı Salatası | 15 dk | 4 |
| meze-023 | Babagannuş | 45 dk | 6 |
| meze-024 | Kuru Patlıcan Salatası | 30 dk | 4 |
| meze-025 | Labneli Köz Patlıcan Salatası 📝 | 10 dk | 8 |
| meze-026 | Garnitürlü Kuskus Salatası | 25 dk | 4 |
| meze-027 | Cevizli Tarator | 15 dk | 6 |
| meze-028 | Patates Salatası | 40 dk | 4 |
| meze-029 | Havuç Salatası | 15 dk | 4 |
| meze-030 | Kek Kalıbında Renkli Salata | 30 dk | 8 |
| meze-031 | Sosisli Makarna Salatası | 40 dk | 8 |
| meze-032 | Karnabahar Salatası | 35 dk | 4 |
| meze-033 | Hardallı Patates Salatası | 20 dk | 4 |
| meze-034 | Beyaz Lahana Salatası | 15 dk | 6 |
| meze-035 | Meksika Fasulyesi Salatası | 10 dk | 4 |
| meze-036 | Çıtır Yufkalı Tavuklu Nohut Salatası 📝 | 45 dk | 4 |
| meze-037 | Milföy Çanağında Salata | 50 dk | 8 |
| meze-038 | Yoğurtlu Kabak Mezesi | 30 dk | 4 |
| meze-039 | Yoğurtlu 3 Renkli Salata | 65 dk | 4 |
| meze-040 | Semizotu Salatası | 10 dk | 4 |
| meze-041 | Kışlık Acılı Ezme | 120 dk | 8 |
| meze-042 | Çıtır Salata Kasesi | 45 dk | 8 |
| meze-043 | Kızarmış Patates Salatası | 30 dk | 4 |
| meze-044 | Peynirli Kırmızı Biber Mezesi | 25 dk | 4 |
| meze-045 | Yoğurtlu Mor Lahana Salatası | 25 dk | 6 |
| meze-046 | Pembe Sultan | 45 dk | 4 |
| meze-047 | Yoğurtlu Arpa Şehriye Salatası | 50 dk | 5 |
| meze-048 | Patatesli Havuçlu Toplar | 40 dk | 4 |
| meze-049 | Mercimekli Şehriye Salatası | 20 dk | 4 |
| meze-050 | Patlıcan Ezme | 50 dk | 6 |
| meze-051 | Mantarlı Salata | 25 dk | 4 |
| meze-052 | Köpoğlu Mezesi | 45 dk | 4 |
| meze-053 | Yoğurtlu Patlıcanlı Erişte Salatası | 35 dk | 4 |
| meze-054 | Coleslaw Salatası | 15 dk | 4 |
| meze-055 | Köz Biberli Bulgur Salatası | 30 dk | 6 |
| meze-056 | Avokado Salatası | 10 dk | 4 |
| meze-057 | Tart Kalıbında Yoğurtlu Patates Salatası | 60 dk | 6 |
| meze-058 | Enginar Salatası | 30 dk | 4 |
| meze-059 | Havuçlu Makarna Salatası | 30 dk | 6 |
| meze-060 | Peynirli Kırmızı Biber Dolması | 40 dk | 4 |

## Tatlılar (43)

| Kod | Tarif | Süre | Kişi |
|---|---|---:|---:|
| tatli-001 | Aşure 📝 | 105 dk | 12 |
| tatli-002 | Sütlaç | 50 dk | 6 |
| tatli-003 | Pirinç Patlaklı Çikolatalı Atıştırmalık 📝 | 5 dk | 12 |
| tatli-004 | Pekmezli Kadayıflı Sütlaç | 45 dk | 6 |
| tatli-005 | Kırmızı Mercimekli Çubuk Kraker 📝 | 45 dk | 6 |
| tatli-006 | Pirinç Unlu Glutensiz Islak Kek 📝 | 50 dk | 10 |
| tatli-007 | Kıbrıs Tatlısı | 60 dk | 12 |
| tatli-008 | Gelin Pastası | 60 dk | 12 |
| tatli-009 | Magnolia | 30 dk | 6 |
| tatli-010 | Fırında Sütlaç | 60 dk | 6 |
| tatli-011 | Revani | 60 dk | 12 |
| tatli-012 | Şekerpare | 60 dk | 12 |
| tatli-013 | Muhallebili Kadayıf | 40 dk | 10 |
| tatli-014 | Profiterol | 70 dk | 8 |
| tatli-015 | Etimek Tatlısı | 45 dk | 12 |
| tatli-016 | İzmir Bombası | 40 dk | 6 |
| tatli-017 | Cevizli Un Helvası | 30 dk | 6 |
| tatli-018 | Bisküvili Sütlü İrmik Tatlısı | 30 dk | 8 |
| tatli-019 | Yalancı Tavuk Göğsü | 50 dk | 8 |
| tatli-020 | Muhallebili Milföy Tatlısı | 60 dk | 8 |
| tatli-021 | Tencerede Sufle | 25 dk | 6 |
| tatli-022 | Havuçlu Cevizli Tarçınlı Kek | 60 dk | 10 |
| tatli-023 | Muhallebili Kemalpaşa Tatlısı | 60 dk | 12 |
| tatli-024 | Güllaç | 50 dk | 12 |
| tatli-025 | Yoğurt Tatlısı | 60 dk | 12 |
| tatli-026 | Cevizli Ev Baklavası | 120 dk | 20 |
| tatli-027 | San Sebastian Cheesecake | 65 dk | 8 |
| tatli-028 | Cevizli Fincan Kadayıf | 60 dk | 8 |
| tatli-029 | Vişneli Cheesecake | 85 dk | 10 |
| tatli-030 | Hindistan Cevizli Yaş Pasta 📝 | 90 dk | 10 |
| tatli-031 | Malaga Pasta | 75 dk | 14 |
| tatli-032 | Süt Dilimi | 60 dk | 10 |
| tatli-033 | Kedidili Tiramisu 📝 | 60 dk | 9 |
| tatli-034 | Dilber Dudağı | 75 dk | 15 |
| tatli-035 | İçi Dolu Parmak Tatlısı | 70 dk | 10 |
| tatli-036 | Kumlu Pasta | 50 dk | 12 |
| tatli-037 | İrmik Kesmesi Tatlısı | 55 dk | 10 |
| tatli-038 | Ev Yapımı Çikolata Sosu | 10 dk | 4 |
| tatli-039 | Kedidili Bisküvili Rulo Pasta | 25 dk | 8 |
| tatli-040 | 3 Kaşık Tatlısı | 60 dk | 9 |
| tatli-041 | Haşhaşlı Revani | 55 dk | 12 |
| tatli-042 | Elmalı Portakallı Turta | 75 dk | 12 |
| tatli-043 | Çikolatalı Fındıklı Kek | 65 dk | 10 |
