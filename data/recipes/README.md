# Tarifler

Her kategorinin tarifleri kendi dosyasındadır. Kategoriler `src/categories.py` içinde tanımlıdır.

| Dosya | Kategori | Hedef |
|---|---|---|
| `corba.json` | Çorbalar | 40 |
| `et.json` | Kırmızı Et Yemekleri | 60 |
| `tavuk.json` | Tavuk Yemekleri | 50 |
| `balik.json` | Balık ve Deniz Ürünleri | 30 |
| `sebze.json` | Sebze Yemekleri | 50 |
| `zeytinyagli.json` | Zeytinyağlılar | 40 |
| `bakliyat.json` | Bakliyat ve Pilavlar | 60 |
| `makarna.json` | Makarnalar | 30 |
| `hamur.json` | Hamur İşleri | 50 |
| `kahvalti.json` | Kahvaltılık | 30 |
| `meze.json` | Salata ve Soğuk Mezeler | 45 |
| `tatli.json` | Tatlılar (kek, kurabiye ve pastalar dahil) | 85 |

## Bir tarifin biçimi

```json
{
  "id": "et-001",
  "baslik": "Karnıyarık",
  "porsiyon": 4,
  "sure_dk": 75,
  "etiketler": ["fırın", "misafir sofrası"],
  "malzemeler": [
    "6 adet bostan patlıcan",
    "250 gr kıyma",
    "1 adet kuru soğan",
    "2 adet domates",
    "1 yemek kaşığı domates salçası",
    "Tuz, karabiber"
  ],
  "yapilis": [
    "Patlıcanları alacalı soyup tuzlu suda 15 dakika bekletin.",
    "Kurulayıp kızartın.",
    "..."
  ]
}
```

- **id** (zorunlu): dosyanın kodu + üç haneli sıra numarası (`et-001`, `et-002`…). Bir kez verilen
  kimlik değiştirilmez; tarifin fotoğrafı bu kimlikle bağlanır.
- **baslik**, **malzemeler**, **yapilis** (zorunlu). Malzemeler miktarıyla birlikte, her satıra bir
  malzeme yazılır; arama için çekirdek adlar ("kıyma", "patlıcan") otomatik ayıklanır.
- **porsiyon**, **sure_dk** (isteğe bağlı): sayı. Süre toplam süredir (hazırlık + pişirme).
- **etiketler** (isteğe bağlı): vejetaryen, vegan, glutensiz, fırın, ızgara, misafir sofrası…
- **not** (isteğe bağlı): tarifin altında gösterilen kısa not ("Bu ölçülerle 22 adet köfte çıkar.").
- İçinde "isteğe bağlı" geçen malzeme satırları kartta görünür ama aramada sayılmaz; kullanıcıya
  eksik malzeme olarak gösterilmez (ör. `"2 adet yeşil biber (servis için, isteğe bağlı)"`).
  Tarifin içinde elde edilen malzemeler de böyledir: `"2 su bardağı et suyu (etlerin haşlama suyu)"`.
- Malzemelerde `"Hamuru için:"` gibi iki noktayla biten satırlar bölüm başlığıdır; malzeme sayılmaz,
  kartta kalın yazılır.

## Fotoğraflar

Bir tarifin fotoğrafı `assets/images/<id>.jpg` adıyla konur (`.jpeg`, `.png`, `.webp` de olur).
Kendi fotoğrafı olmayan tarif, `data/foto_eslesme.json` içinde eşleştirildiyse Wikimedia Commons
arşivindeki (`assets/images/commons/`) fotoğrafı kullanır. Hiçbiri yoksa kategori simgesi gösterilir.
Eşleşmeler `streamlit run review_photos.py` ile kontrol edilip düzeltilir.

## Tarif ekledikten sonra

```powershell
.\.venv\Scripts\python.exe -m src.preprocess
```

Komut tarifleri doğrular (eksik alan, tekrar eden kimlik, aynı başlık), her kategorideki tarif
sayısını hedefle birlikte gösterir ve arama indekslerini yeniden kurar.
