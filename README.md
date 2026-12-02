# 🍳 Tarif Agent

Elindeki malzemeleri Türkçe yazarsın, 20.000 Türk mutfağı tarifinden sana en uygun 5 tarif önerilir.
Tamamen ücretsiz çalışır: arama bilgisayarında yapılır, Gemini yalnızca ücretsiz kotası
içinde ve isteğe bağlı olarak malzeme ayıklamak için kullanılır.

## Akış

```
Kullanıcı girdisi (TR)
  → ① Malzeme ayıklama   (Gemini; yoksa veri setinden üretilen sözlük)      src/llm.py, src/ingredients.py
  → ② Vektörleştirme     (varsayılan TF-IDF; isteğe bağlı çok dilli embedding)  src/preprocess.py
  → ③ Aday seçimi        (en benzer 300 tarif + filtreler)                    src/recommender.py
  → ④ Karma sıralama     (benzerlik + kapsama − eksik malzeme)               src/recommender.py
  → ⑤ Çeşitlendirme      (sonuçlar tek malzemeye yığılmasın)                 src/recommender.py
  → ⑥ Arayüz             (Streamlit)                                          app.py
```

**Karma skor:** `skor = 0.4·benzerlik + 0.35·kapsama − 0.25·eksik_oranı`
(ağırlıklar arayüzdeki "Gelişmiş ayarlar" bölümünden değiştirilebilir)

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

**Arama yöntemi:** Varsayılan yöntem **TF-IDF**'tir. Her tarifin malzeme listesi kelimelerden
oluşan bir vektöre çevrilir; her kelime, tarifte geçmesi (TF) ve nadirliği (IDF) oranında ağırlık
alır. "tuz" gibi her yerde geçen kelimeler az, "enginar" gibi nadir kelimeler çok sayılır.
Kullanıcının malzemeleri de aynı şekilde vektöre çevrilir ve tariflerle kosinüs benzerliği
hesaplanır. Test setinde embedding'den daha isabetli ve hızlı çıktığı için varsayılan yapıldı
(bkz. Değerlendirme).

"Gelişmiş ayarlar"dan **embedding** de seçilebilir (paraphrase-multilingual-MiniLM-L12-v2, 384
boyut). Bu yöntem kelimelerin anlamına bakar ve yazım farklarında işe yarar. Anlamsal benzerlik
bazen malzemesi birebir tutan tarifleri kaçırdığı için (ör. "yumurta, domates, biber" → menemen),
bu yöntemde embedding'in ve TF-IDF'in en iyi 300'er adayı birleştirilip birlikte puanlanır.
Model ilk kullanımda yüklenir (~20 sn).

## Veri seti

[mmkocak/turkish-recipes-175K](https://huggingface.co/datasets/mmkocak/turkish-recipes-175K)
(Hugging Face, Apache-2.0). Ön işlemede:

- HTML kodları ve yazım farkları temizlenir ("pulbiber" → "pul biber", "sıvıyağ" → "sıvı yağ").
- Veri setinde bazı Türkçe harfler ayrışık (Unicode NFD) saklanmıştır: "ğ" harfi "g" + ayrı bir
  işaret olarak durur ve kelimeler bölünür ("bardag ı", "kas ar"). Tüm metinler NFC'ye çevrilir.
- Malzeme satırları çekirdek adlara indirgenir ("2 adet orta boy kuru soğan" → "kuru soğan").
  Ölçü olarak kullanılan kaplar ("1 türk kahvesi fincanı sıvı yağ", "1 çay tabağı kaşar"),
  dolgu kelimeleri ("yakın", "birkaç damla", "1'er"), mutfak gereçleri ("pişirme kağıdı") atılır;
  virgülsüz listeler ayrılır ("tuz karabiber pul biber" → tuz, karabiber, pul biber).
  Aynı 19.566 tarifte bozuk görünen malzeme adı sayısı 1.791'den 20'ye, farklı malzeme adı
  sayısı 10.888'den 9.440'a indi.
- Aynı başlıklı tekrarlar atılır (154 bin → 101 bin), içlerinden 20.000 tarif seçilir.
- ~275 dağınık kategori 14 ana gruba toplanır (Çorba, Tatlı, Et Yemekleri…).
- Bebek maması gibi genel kullanıcıya uygun olmayan kategoriler çıkarılır.

Tarifler Türk yemek sitelerinden derlenmiştir; kaynak sitelerin hakları saklıdır.

## Fotoğraflar

Veri setinde fotoğraf olmadığı için `assets/images/` içinde Wikimedia Commons'tan alınmış
123 ücretsiz lisanslı fotoğraf (CC BY, CC BY-SA, CC0, kamu malı) bulunur (`src/images.py`):

- **Yemeğe özel fotoğraf (~%66 tarif):** Başlık bilinen bir yemekle eşleşirse (menemen, mantı,
  karnıyarık, pasta, pide…) o yemeğin fotoğrafı gösterilir. Eşleştirme Türkçe başlık yapısına göre çalışır:
  - Asıl yemek adı sondadır, "-lı/-li" eki malzeme bildirir: "Sucuklu Makarna" → makarna.
  - Hâl ekleri ve benzetmeler yemek adı sayılmaz: "Menemenden Çorba", "Lokum Gibi Et Kavurma",
    "Brownie Tadında Kek" kendi asıl yemeğinin fotoğrafını alır.
  - Kelime içinde arama yapılmaz ("Garnitürlü" türlü, "Hayran" ayran sayılmaz).
  - Aynı kelime kategoriye göre ayrılır ("Sultan Sarması" tatlıdır, yaprak sarma fotoğrafı almaz).
  - Başlık "Çorbası", "Sosu", "Tatlısı" gibi genel bir kelimeyle bitiyorsa kategori fotoğrafı kullanılır.
- **Kategori fotoğrafı (geri kalanlar):** Eşleşme yoksa kategorinin fotoğrafı "temsili görsel"
  notuyla gösterilir.
- Her fotoğrafın altında sahibi ve lisansı bağlantılı olarak yazar; bilgiler
  `assets/images/credits.json` dosyasındadır. Fotoğrafları yeniden indirmek için: `python -m src.images`

## Kurulum

1. Sanal ortam ve paketler (PyTorch dahil, birkaç yüz MB):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements-embedding.txt
   ```
2. **Gemini anahtarı (isteğe bağlı, ücretsiz):** https://aistudio.google.com/apikey adresinden al,
   `.env.example` dosyasını `.env` adıyla kopyala ve `GEMINI_API_KEY=` satırına yapıştır.
   Anahtar olmadan da uygulama çalışır; malzemeler yerleşik sözlükle ayıklanır.
3. Veri setini indir, temizle ve indeksleri kur (bir kere, ~6-8 dakika, ~290 MB indirme):
   ```powershell
   .\.venv\Scripts\python.exe -m src.preprocess --embeddings
   ```
4. Uygulamayı başlat:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

### Yardımcı komutlar

- Demo sorgularıyla sonuçları kontrol et (Gemini kotası harcamaz): `python -m src.check`
  (kendi sorguların için: `python -m src.check "kıyma, patlıcan" "mercimek, soğan"`)
- Sistemi test setiyle değerlendir: `python -m src.evaluate` (sonuç: `reports/degerlendirme.md`)
- Hesabında kullanılabilen Gemini modellerini listele: `python -m src.llm`
- Tarif sayısını değiştirmek için `.env` içine `N_RECIPES=...` yaz ve 3. adımı tekrarla.

## Değerlendirme

`src/evaluate.py` içinde 25 sorguluk bir test seti vardır. Her sorgu için beklenen yemekler elle
tanımlanmıştır (ör. "kıyma, patlıcan, domates, soğan" → karnıyarık, musakka, patlıcan kebabı…).
Aynı test seti farklı sistem ayarlarıyla çalıştırılır; böylece her iyileştirmenin etkisi ayrı ölçülür
(ilk beş satır embedding ile):

| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Alınacak eksik (ort.) |
|---|---|---|---|---|
| Sadece anlamsal benzerlik | 40% | 40% | 79% | 1,57 |
| Karma skor (eski sistem) | 87% | 84% | 99% | 0,82 |
| + nadirlik ağırlığı (IDF) | 89% | 84% | 99% | 0,84 |
| + yumuşak eksik cezası | 91% | 84% | 99% | 0,50 |
| + çeşitlilik | 91% | 84% | 100% | 0,50 |
| **Yeni sistem: TF-IDF ile (varsayılan)** | 92% | 100% | 100% | 0,78 |

- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.
- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor.
- **Alınacak eksik:** Bir sonuç için markete gitmeyi gerektiren ortalama malzeme sayısı.

Çıkarımlar:
- Yalnızca anlamsal benzerlik yetersiz: "kıyma, patlıcan, domates, soğan" için ilk sonuç
  "Güveçte Karides". Malzeme kapsamasını ölçen karma skor, isabeti %40'tan %87'ye çıkarıyor.
- Nadirlik ağırlığı ve yumuşak eksik cezası isabeti %87'den %91'e çıkarıyor; yumuşak eksik
  cezası alınması gereken malzeme sayısını da yaklaşık yarıya indiriyor (0,84 → 0,50).
- Çeşitlilik, malzemeleri birbirinden farklı sorgularda (ör. "brokoli, limon, enginar, havuç")
  tüm malzemelerin ilk 5'te temsil edilmesini sağlıyor; ilk sonucu değiştirmiyor.
- Bu test setinde kelime tabanlı TF-IDF, embedding'den daha iyi sonuç veriyor (ilk sonuç
  %100'e %84) ve 2 kat hızlı; bu yüzden varsayılan yöntem yapıldı. Malzeme adları kısa ve kesin
  olduğu için kelime eşleşmesi güçlü. Embedding ise bazen anlamca yakın ama yanlış tarif getiriyor;
  avantajı yazım farklarında ve farklı kelimeyle yazılan girdilerde ortaya çıkar.
  TF-IDF ile ortalama eksik malzeme biraz daha fazla (0,78'e 0,50); bunun nedeni, ilk sonuca
  kullanıcının tüm malzemelerini kullanan ama daha uzun malzeme listesi olan tarifleri getirmesi.
- Test seti iki gerçek hatayı da ortaya çıkardı ve ikisi de düzeltildi: "galeta unu" yazan
  kullanıcıya mantı öneriliyordu ("galeta un" artık "un" yerine geçmiyor); çeşitlilik bonusu ilk
  sonuca da uygulanıyordu.

Sınırlar: Test seti küçüktür (25 sorgu) ve ilgililik başlıktaki yemek adına göre otomatik
belirlenir. Bu yüzden bazı doğru sonuçlar yanlış sayılır (ör. elma, tarçın, un, şeker için
"Turta"). Etiketler bir kez sonuçlara bakılarak yalnızca yazım farkları için düzeltilmiştir
("sütlacı", "böreği", "fasülye"); sonuçlara göre ayarlanmamıştır. Veri temizliği değiştiğinde
seçilen 20.000 tarif de biraz değişir; bu yüzden yalnızca aynı veri üzerinde alınmış sonuçlar
karşılaştırılmalıdır. Sonuçlar kesin bir başarı oranı değil, sistem ayarlarını birbiriyle
karşılaştırmak için kullanılmalıdır.

## Notlar

- Arama süresi ~0,05 saniye, uygulamanın ilk açılışı ~2 saniye. Embedding seçilirse model ilk
  kullanımda yüklenir (~20 sn).
- Gemini'ye ulaşılamazsa uygulama çökmez: malzemeler sözlükle ayıklanır.
- Süre filtresi seçildiğinde süresi bilinmeyen tarifler (%3) gösterilmez.
