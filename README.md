# 🍳 SofrAI — Dolapta Ne Var?

Elindeki malzemeleri Türkçe yazarsın, elle derlenmiş 1791 tarif arasından sana en uygun 5 tarif önerilir:
Türk mutfağı ve Türk damak tadına uygun dünya mutfağı (İtalyan makarnaları, Fransız ve Amerikan dana
yemekleri, Asya mutfağı, Avrupa tatlıları…).
Tamamen ücretsiz çalışır. Gemini, ücretsiz kotası içinde iki iş için kullanılır: yazdığın metinden
malzemeleri ayıklamak ve tarifleri anlamına göre aramak (Gemini embedding). Gemini anahtarı yoksa
ya da Gemini'ye ulaşılamazsa uygulama yine çalışır: malzemeler sözlükle ayıklanır, arama
bilgisayarında TF-IDF ile yapılır.

## Akış

```
Kullanıcı girdisi (TR)
  → ① Malzeme ayıklama   (Gemini; yoksa tariflerden üretilen sözlük)        src/llm.py, src/ingredients.py
  → ② Vektörleştirme     (Gemini embedding; yoksa TF-IDF; isteğe bağlı yerel embedding)  src/llm.py, src/preprocess.py
  → ③ Aday seçimi        (en benzer 300 tarif + filtreler)                    src/recommender.py
  → ④ Karma sıralama     (benzerlik + kapsama − eksik malzeme)               src/recommender.py
  → ⑤ Çeşitlendirme      (sonuçlar tek malzemeye yığılmasın; önce Türk mutfağı)  src/recommender.py
  → ⑥ Arayüz             (Streamlit)                                          app.py
```

**Karma skor:** `skor = 0.4·benzerlik + 0.35·kapsama − 0.25·eksik_oranı`
(örnek ağırlıklar; her yöntemin testle seçilen kendi ağırlıkları `src/recommender.py` içindeki `METHOD_WEIGHTS`'tedir)

- **Kapsama nadirlikle ağırlıklıdır (IDF):** Her malzeme `1 + log(N / içinde geçtiği tarif sayısı)`
  kadar değerlidir. Her tarifte geçen limon (~2,9) az, nadir enginar (~6,4) çok puan getirir.
  Böylece "brokoli, limon, havuç" kullanan tarif, enginarı hiç kullanmadığı halde "%75 uyumlu" görünmez.
- **Evde genelde bulunan malzemeler hafif ceza verir:** Soğan, sarımsak, salça, un, yumurta gibi
  malzemeler eksik oranında 0,3 malzeme sayılır ve kartta "evde olabilir" diye ayrı gösterilir.
- **Çeşitlendirme:** Sonuçlar sırayla seçilir. Listede henüz hiçbir tarifin kullanmadığı bir
  malzemeni kullanan tarife bonus verilir (`0.25 · o malzemelerin ağırlık payı`). Örneğin
  "brokoli, limon, enginar, havuç" aramasında ilk 5 sonuç hep brokoli tarifi olmaz; enginarlı bir
  tarif de öne çıkar ve kartta neden öne alındığı yazar. Tüm malzemeleri kullanan tarifler
  varsa sıralama değişmez.
- **Önce Türk mutfağı, tekrarda dünya mutfağı:** Türk tariflerine küçük bir öncelik puanı eklenir, yakın
  puanlılarda Türk tarifi öne geçer. Sıradaki Türk tarifinin listede en az iki çok benzeri varsa (ör. üçüncü
  kabak mücveri) önüne ana malzemeni (yazdıklarının en nadiri) kullanan en iyi dünya mutfağı tarifi girer; kartta nedeni yazar. Malzemeler açıkça
  dünya mutfağını gösteriyorsa (ör. soya sosu, zencefil) dünya tarifleri önde kalır. Uyan dünya tarifi yoksa
  (ör. hamsi, mısır unu) liste Türk tarifleriyle sürer. Ölçümü: `reports/mutfak_kurali.md`.
- **Malzeme yazılmazsa:** Uyarı gösterilir ve seçilen yemek türünden, ana malzemesi birbirinden farklı 5 tarif
  önerilir (ör. Bakliyat ve Pilavlar → bulgur, pirinç, nohut, kuru fasulye, mercimek). "Başka 5 tarif" yeni
  malzemelerle sürer, önce Türk mutfağı gelir. Gemini kullanılmaz (`src/ture_gore.py`).

**Arama yöntemi:** Varsayılan yöntem **Gemini embedding**'dir (gemini-embedding-2). Embedding, bir
metni anlamını temsil eden bir vektöre çevirir: her tarif ("Karnıyarık. Malzemeler: patlıcan,
kıyma…") bir kez 3072 sayılık bir vektöre çevrilip saklanır; aramada kullanıcının malzemeleri de
vektöre çevrilir ve tariflerle kosinüs benzerliği hesaplanır. Kelimelerin anlamına baktığı için yazım
farklarında ve yakın anlamlarda işe yarar. Test setinde en isabetli yöntem olduğu için varsayılan
yapıldı (bkz. Değerlendirme).

Arayüz varsayılan yöntemi kullanır, Gemini'ye ulaşılamazsa TF-IDF'e geçer; yerel model yalnızca ölçümlerde kullanılır:

| Yöntem | Nasıl çalışır | Nerede çalışır |
|---|---|---|
| Embedding – Gemini (varsayılan) | gemini-embedding-2, 3072 boyut | Google'da; her aramada bir istek (~0,4 sn), anahtar gerekir |
| TF-IDF | Her kelime, tarifte geçmesi (TF) ve nadirliği (IDF) oranında ağırlık alır; "tuz" az, "enginar" çok sayılır. "Kuru fasulye" gibi adlar ikili terim olarak da aranır; ayrı malzemelerden ("maydanoz yumurta") ikili üretilmez, yazılış sırası fark etmez | Bilgisayarda; en hızlısı (~0,02 sn) |
| Embedding – yerel | paraphrase-multilingual-MiniLM-L12-v2, 384 boyut | Bilgisayarda; ilk kullanımda ~20 sn yüklenir |

Gemini anahtarı ya da Gemini indeksi yoksa varsayılan yöntem TF-IDF olur.

Anlamsal benzerlik bazen malzemesi birebir tutan tarifleri kaçırdığı için embedding yöntemlerinde
embedding'in ve TF-IDF'in en iyi 300'er adayı birleştirilip birlikte puanlanır. Gemini'ye
ulaşılamazsa (kota, bağlantı) arama TF-IDF ile yapılır ve arayüzde bu yazılır.

**Başarı (tam sistem, İsabet@5 = ilk 5 sonucun kaçı beklenen yemeklerden):**

| Yöntem | Ayar seti (25 sorgu, ağırlıklar burada seçildi) | Ölçüm seti (38 sorgu, hiç görülmedi) | Tarif testi Bulma@5, 3 malzeme | Tarif testi Bulma@5, 5 malzeme |
|---|---|---|---|---|
| TF-IDF | %75 | %47 | %87 | %97 |
| Yerel MiniLM | %77 | %47 | %81 | %95 |
| Gemini embedding-2 | %93 | %56 | %79 \* | %93 \* |

Sistemin gerçek başarısını **ölçüm seti** gösterir: ağırlıklar ayar setine bakılarak seçildiği için
oradaki sayı yüksek çıkar. Tarif testi her tarifi kendi malzemeleriyle arar; malzemeler, gerçek
kullanıcının yazacağı gibi **karışık sırayla** yazılır (24.12.2026). Aranan tarif yerine uygun başka bir tarif çıkması
da ayrıca sayılır: 3 malzemede ilk öneri, yazılanların hepsini TF-IDF'te %98, Gemini'de %82 oranında kullanıyor.
\* Gemini'nin tarif testi, ücretsiz kota bütün tariflere yetmediği için eşit aralıklarla seçilen 270 tarifle
yapıldı. Bu testte TF-IDF önde: sorgu tarifin kendi
malzemeleri olduğu için kelimesi birebir tutan tarif kazanır; Gemini ise aynı malzemeli, anlamca
benzer başka yemekleri de öne çıkarır. Beklenen yemeklerle ölçülen etiketli setlerde Gemini en
isabetli yöntemdir. Ayrıntılar: `reports/degerlendirme.md`, `reports/tarif_testi.md`.

## Tarifler

1791 tarif elle derlenir ve 12 kategoride tutulur: Çorbalar, Kırmızı Et Yemekleri, Tavuk Yemekleri,
Balık ve Deniz Ürünleri, Sebze Yemekleri, Zeytinyağlılar, Bakliyat ve Pilavlar, Makarnalar,
Hamur İşleri, Kahvaltılık, Salata ve Soğuk Mezeler, Tatlılar (kek, kurabiye ve pastalar dahil).

- Her kategori `data/recipes/<kod>.json` dosyasındadır; biçim ve hedef sayılar
  [data/recipes/README.md](data/recipes/README.md) içinde. Kategoriler `src/categories.py`'de tanımlıdır.
- Her tarifin sabit bir kimliği vardır (`et-001`). Fotoğraf bu kimlikle bağlanır, böylece tarif
  sırası değişse de fotoğraflar karışmaz.
- Ön işleme tarifleri doğrular, malzeme satırlarını çekirdek adlara indirger
  ("2 adet orta boy kuru soğan" → "kuru soğan") ve arama indekslerini kurar.
- Tarifler istenirse etiketlenir (vejetaryen, fırın, misafir sofrası, yöresel…); etiketler kartta görünür.
- **Yöresel:** Bir şehre ya da bölgeye özgü 274 tarif `yöresel` etiketi taşır (ör. Ali Nazik → Gaziantep,
  Ankara Tava → Ankara, İzmir Boyozu → İzmir, Akçaabat Köftesi → Trabzon). Türkiye'nin 81 ilinin her
  birinden en az bir tarif vardır; sonradan eklenen il tariflerinin notunda il ve kaynak (çoğunlukla
  Türk Patent coğrafi işaret kaydı) yazar. "Yemek türü" listesinin son seçeneği **Yöresel**,
  bu tarifleri her kategoriden getirir; süre filtresi yine uygulanır.
- **Dünya mutfağı:** 830 tarif Türk damak tadına uygun dünya yemeğidir (İtalyan, Fransız, Alman,
  Amerikan, Meksika, Japon, Kore, Çin, Hint, Tayland, Vietnam, Endonezya, Filipin, Orta Doğu,
  Afrika, İskandinav, Latin Amerika…). Bu tarifler `dünya mutfağı` etiketi ve mutfağın adını taşır. Hepsi Türkçedir, domuz eti ve alkol içermez;
  özgün tarifteki jambon, domuz pastırması, şarap ya da mirin yerine dana pastırma, hindi füme,
  üzüm suyu, elma suyu ya da et suyu kullanılır. Her birinin yemeğin kendisini gösteren, gözle
  kontrol edilmiş bir Commons fotoğrafı vardır.

## Fotoğraflar

Bir tarifin fotoğrafı iki yerden gelir; ilk bulunan kullanılır (`src/images.py`):

1. **Kendi fotoğrafın:** `assets/images/<id>.jpg` (ör. `et-001.jpg`; `.jpeg`, `.png`, `.webp` de olur).
2. **Wikimedia Commons arşivi:** `assets/images/commons/` içinde 1952 ücretsiz lisanslı fotoğraf
   vardır (CC BY, CC BY-SA, CC0, kamu malı). Hangi tarifin hangi arşiv fotoğrafını kullandığı
   `data/foto_eslesme.json` dosyasındadır. Önce aynı yemeği gösteren fotoğraf eşleştirilir
   (ör. üç kuru fasulye tarifi → `kuru_fasulye.jpg`). Lisans gereği fotoğrafın altında fotoğrafçı
   ve lisans yazılır (`assets/images/commons/credits.json`).

**Temsili fotoğraf:** Commons'ta aynı yemeğin fotoğrafı yoksa en yakın yemeğin (ya da ana
malzemenin) fotoğrafı kullanılır, ör. "Tavuk Sote" → tavuk yahnisi fotoğrafı. Böyle eşleşmeler
`data/foto_eslesme.json` içinde `"temsili": true` ile işaretlidir ve kartta fotoğrafın altında
"Temsili fotoğraf (benzer yemek)" yazar. Yalnızca temsili kullanılan arşiv fotoğrafları
`credits.json` içinde de `"temsili": true` taşır. Şu an 1403 tarif aynı yemeğin, 388 tarif temsili
fotoğrafı kullanıyor; kendi fotoğrafını yüklediğin tarifte temsili fotoğraf görünmez.

**Fotoğraf kontrolü:** Tüm tarifleri fotoğraflarıyla görmek ve yanlış eşleşmeleri düzeltmek için:

```powershell
.\.venv\Scripts\python.exe -m streamlit run review_photos.py
```

Kategoriye, fotoğraflı/temsili/fotoğrafsız durumuna ya da ada göre süzülür. Her kartta arşiv fotoğrafı
açılır listeden değiştirilir ya da kaldırılır; 📤 ile tarife kendi fotoğrafın yüklenir. Değişiklikler
anında kaydedilir. "Fotoğraf arşivi" görünümü her arşiv fotoğrafını ve onu kullanan tarifleri gösterir.

## Kurulum

1. Sanal ortam ve paketler (PyTorch dahil, birkaç yüz MB):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements-embedding.txt
   ```
2. **Gemini anahtarı (isteğe bağlı, ücretsiz):** https://aistudio.google.com/apikey adresinden al,
   `.env.example` dosyasını `.env` adıyla kopyala ve `GEMINI_API_KEY=` satırına yapıştır.
   Anahtar olmadan da uygulama çalışır; malzemeler yerleşik sözlükle ayıklanır.
3. Tarifleri işle ve indeksleri kur (tarif eklendikçe tekrarlanır):
   ```powershell
   .\.venv\Scripts\python.exe -m src.preprocess --embeddings --gemini
   ```
   `--embeddings` yerel embedding indeksini, `--gemini` Gemini embedding indeksini kurar; ikisi de
   isteğe bağlıdır. Gemini'nin ücretsiz kotası dakikada 100 tarif olduğu için ilk kurulum ~7 dakika
   sürer. Sonraki çalıştırmalarda yalnızca yeni ya da değişen tarifler gönderilir.
4. Uygulamayı başlat:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
   Arayüzün renkleri ve yazı tipleri (yumuşak kum rengi zemin, bakır butonlar) `.streamlit/config.toml` dosyasındadır.

### Yardımcı komutlar

- Demo sorgularıyla sonuçları kontrol et (Gemini kotası harcamaz): `python -m src.check`
  (kendi sorguların için: `python -m src.check "kıyma, patlıcan" "mercimek, soğan"`)
- Sistemi test setiyle değerlendir: `python -m src.evaluate` (sonuç: `reports/degerlendirme.md`)
- Her tarifi kendi malzemeleriyle aratıp sistemin o tarifi bulup bulmadığını ölç: `python -m src.tarif_testi`
  (1791 tarif, 3 ve 5 malzemeyle, karışık sırada; Gemini kotası harcamaz, ~2 dk; `--gemini` ile Gemini embedding de
  270 tarifte test edilir: ilk seferde 6 toplu istek, sonra kayıtlı vektörler kullanılır;
  sonuç: `reports/tarif_testi.md`)
- "Önce Türk mutfağı" kuralının etkisini ölç: `python -m src.mutfak_testi` (sonuç: `reports/mutfak_kurali.md`)
- Sıralama ağırlıklarını ayar setinde yeniden seç: `python -m src.tune` (sonuç: `reports/agirlik_ayari.md`)
- Hesabında kullanılabilen Gemini modellerini listele: `python -m src.llm`
- Testleri çalıştır (Gemini gerekmez, ~10 sn): `pip install -r requirements-dev.txt` sonra
  `python -m pytest`. Testler malzeme temizleme ve eşleştirme kurallarını, sözlükle ayıklamayı
  ("Elimde … var" cümlesinden "el" çıkmaması dahil), tarif verisinin kurallarını (benzersiz kimlik,
  her tarifin fotoğrafı, malzemelerde domuz eti ve alkol olmaması) ve öneri motorunu (filtreler,
  bilinen yemeklerin ilk 5'e girmesi) denetler.

## Değerlendirme

`src/evaluate.py` içinde 25 sorguluk bir test seti vardır. Her sorgu için beklenen yemekler elle
tanımlanmıştır (ör. "kıyma, patlıcan, domates, soğan" → karnıyarık, musakka, patlıcan kebabı…).
Test seti iki şekilde çalıştırılır: (1) arama yöntemleri (TF-IDF, yerel MiniLM, Gemini
embedding-001 ve embedding-2) hem yalnızca benzerlikle hem tam sistemle karşılaştırılır;
(2) sıralama özellikleri (karma skor, nadirlik ağırlığı, yumuşak eksik cezası, çeşitlilik) tek tek
eklenerek her birinin etkisi ayrı ölçülür. Ölçümler:

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **İlk sonuç doğru:** 1. sonuç beklenen yemeklerden mi.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor.
- **Alınacak eksik:** Bir sonuç için markete gitmeyi gerektiren ortalama malzeme sayısı.

Bu ölçümler ve tarif testi, mutfak kuralı (önce Türk mutfağı) kapalıyken yapılır: aramanın kendi başarısını
gösterir. Kuralın etkisi ayrıca `python -m src.mutfak_testi` ile ölçülür.

Sonuçlar, tarifler toplandıkça `python -m src.evaluate` ile alınır ve `reports/degerlendirme.md`
dosyasına yazılır. Test seti küçüktür ve ilgililik başlıktaki yemek adına göre otomatik belirlenir;
sonuçlar kesin bir başarı oranı değil, sistem ayarlarını birbiriyle karşılaştırmak içindir.

## Notlar

- Arama süresi TF-IDF ile ~0,02 sn, yerel embedding ile ~0,05 sn, Gemini embedding ile ~0,4 sn.
  Uygulamanın ilk açılışı ~2 saniye; yerel embedding seçilirse model ilk kullanımda yüklenir (~20 sn).
- Gemini'ye ulaşılamazsa uygulama çökmez: malzemeler sözlükle ayıklanır.
- Tarif süreleri yalnızca aktif yapılış süresidir (doğrama ve pişirme); ıslatma, marine,
  mayalandırma, dinlendirme ve soğutma gibi beklemeler sayılmaz. Süre filtresi 15 dakikadan
  "180 dk ve üstü"ne kadar seçenek sunar; "180 dk ve üstü" süre sınırı koymaz.
