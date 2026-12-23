# Mutfak kuralı: önce Türk mutfağı, tekrarda dünya mutfağı

63 etiketli sorgu, ilk 5 sonuç. Komut: `python -m src.mutfak_testi`. Gemini'nin ilk sonucu seçmesi bu testte kapalıdır.

| Yöntem | Kural | İlk sonuç Türk mutfağı | Tekrar yerine dünya tarifi gelen sorgu | İlk 5'te tekrar olan sorgu | İsabet@5 | İlk sonuç doğru |
|---|---|---|---|---|---|---|
| Gemini embedding | kapalı | 92% | 0% | 40% | 71% | 86% |
| Gemini embedding | açık | 100% | 35% | 35% | 68% | 86% |
| TF-IDF | kapalı | 92% | 0% | 22% | 58% | 79% |
| TF-IDF | açık | 95% | 16% | 17% | 60% | 79% |
| Yerel MiniLM | kapalı | 89% | 0% | 17% | 59% | 79% |
| Yerel MiniLM | açık | 95% | 11% | 16% | 59% | 83% |

- **Tekrar:** kendinden önce sıralanan en az iki tarife çok benzeyen tarif (ör. üçüncü kabak mücveri).
- **İsabet@5** elle etiketlenen beklenen yemekleri sayar. Bunların çoğu Türk yemeğidir; araya giren dünya tarifi uygun olsa da isabet sayılmayabilir. Bu yüzden kural açıkken biraz düşmesi beklenir.

## Tekrar yerine dünya tarifi gelen sorgular (Gemini embedding)

🌍 = tekrar eden Türk tarifinin önüne geçen dünya mutfağı tarifi

- **kıyma, patlıcan, domates, soğan** → Fırında Kıymalı Patlıcan · Fırında Patlıcan Kebabı · 🌍 Parmesanlı Patlıcan (Parmigiana) · Köfteli Patlıcan Yemeği · 🌍 Patlıcanlı Horeş
- **mercimek, soğan, havuç** → Lokanta Usulü Mercimek Çorbası · Kırmızı Mercimek Çorbası · Vitamin Deposu Çorba (Kereviz, Patates, Havuç ve Mercimek) · 🌍 Sambar · Yeşil Mercimek Çorbası
- **tavuk, mantar, krema** → Kremalı Mantarlı Tavuklu Makarna · Fırında Kremalı Salçalı Tavuk · 🌍 Kremalı Tavuk (à la King) · Kekikli Tavuk ve Kremalı Erişte · Mantarlı Tavuk Sote
- **brokoli, limon, enginar, havuç** → Zeytinyağlı Brokoli Yemeği · Garnitürlü Zeytinyağlı Enginar · Brokoli Çorbası · 🌍 Roma Usulü Enginar · Sütlü Brokoli Çorbası
- **kabak, yumurta, un, dereotu** → Kabak Mücveri · Fırında Peynirli Kabak Mücveri · Fırında Patatesli Kabak Mücveri · Kabak Çorbası · 🌍 Kabak Çiçekli Quesadilla
- **nohut, soğan, salça** → Etsiz Nohut Yemeği · Arpacık Soğanlı Misket Köfteli Nohut · Etli Nohut · 🌍 Nohutlu Makarna (Pasta e Ceci) · Nohut Tava
- **kuru fasulye, soğan, salça** → Sucuklu Kuru Fasulye · Etli Kuru Fasulye · 🌍 Domates Soslu Fasulye (Baked Beans) · Etsiz Kuru Fasulye · 🌍 Fasolada (Yunan Fasulye Çorbası)
- **makarna, kıyma, domates** → Kıymalı Makarna · Köfteli Domatesli Makarna · 🌍 Chili Mac (Kıymalı Fasulyeli Makarna) · Etli Makarna · 🌍 Nohutlu Makarna (Pasta e Ceci)
- **patates, yumurta, soğan** → Yumurtalı Patates Tava · Kahvaltılık Patates Kavurması · Kaşar Peynirli Patatesli Omlet · 🌍 İspanyol Omleti (Tortilla Española) · Patatesli Sucuklu Yumurta
- **kıyma, soğan, galeta un** → Derin Dondurucuda Köfte · Köfteli Kağıt Kebabı · Arpacık Soğanlı Misket Köfteli Nohut · Rosto Köfte · 🌍 Köfteli Spagetti (Spaghetti and Meatballs)
- **kuşbaşı et, patlıcan, domates** → Sebzeli Kuşbaşı Etli Güveç · Patlıcan Kapama · Patlıcan Musakka · Bostan Kebabı · 🌍 Patlıcanlı Horeş
- **tavuk göğüs, yoğurt, sarımsak** → Yoğurtlu Tavuk Salatası · Fırında Kaşarlı Patatesli Tavuk · Yoğurtlu Marine Fırında Tavuk But · 🌍 Tavuk Tikka · Fırında Kremalı Salçalı Tavuk
- **levrek, limon, zeytinyağı** → Fırında Limonlu Levrek · Levrek Külbastı · Lüfer Külbastı · Balık Papaz Yahnisi (Balık Buğulama) · 🌍 Izgara Balık (Ikan Bakar)
- **enginar, bezelye, havuç** → Patatesli Havuçlu Bezelye Yemeği · Garnitürlü Zeytinyağlı Enginar · Enginar Çorbası · İç Baklalı Enginar · 🌍 Roma Usulü Enginar
- **nohut, tahin, limon** → Humus · Nohut Salatası · Nohut Tava · 🌍 Pancarlı Humus Yatağında Falafel · Etsiz Nohut Yemeği
- **mantar, krema, makarna** → Kremalı Mantarlı Tavuklu Makarna · Kendini Kremalı Sanan Mantarlı Biberli Makarna · 🌍 Bezelyeli Mantarlı Orecchiette · Karamelize Mantarlı Sebzeli Makarna · Kremalı Mantar Çorbası
- **kabak, kıyma, pirinç** → Etli Kabak Dolması · Pirinçli Kabak Yemeği · 🌍 Sırp Güveci (Đuveč) · Kabak Yemeği · Köfteli Sebze Sarması
- **pırasa, kıyma** → Etli Pırasa Kalyesi · Kıymalı Kaşarlı Krep · Pırasa Kavurması · Fırında Pırasa Dilimleri · 🌍 Pırasalı Tavuk Çorbası (Cock-a-leekie)
- **kereviz, portakal, havuç** → Ayvalı Portakallı Mandalinalı Kereviz Yemeği · Portakallı Kereviz Yemeği · Vitamin Deposu Çorba (Kereviz, Patates, Havuç ve Mercimek) · 🌍 Portakal Soslu Tavuk · Kereviz Sapı ve Yaprağı Yemeği
- **bezelye, patates, havuç** → Patatesli Havuçlu Bezelye Yemeği · Kıymalı Taze Bezelye Yemeği · 🌍 Rus Salatası (Olivier) · Tavuklu Bezelye Yemeği · Patatesli Havuçlu Toplar
- **kıyma, patlıcan, biber** → Fırında Kıymalı Patlıcan · Köfteli Patlıcan Yemeği · 🌍 Parmesanlı Patlıcan (Parmigiana) · Fırında Patlıcan Kebabı · 🌍 Patlıcanlı Horeş
- **yumurta, patates, un** → Kaşarlı Patates Mücveri · Yumurtalı Patates Tava · Kaşar Peynirli Patatesli Omlet · 🌍 Düşes Patates · Tavada Patates Böreği
