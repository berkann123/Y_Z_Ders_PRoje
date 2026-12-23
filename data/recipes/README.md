# Tarifler

Her kategorinin tarifleri kendi dosyasındadır. Kategoriler `src/categories.py` içinde tanımlıdır.

| Dosya | Kategori | Hedef |
|---|---|---|
| `corba.json` | Çorbalar | 164 |
| `et.json` | Kırmızı Et Yemekleri | 312 |
| `tavuk.json` | Tavuk Yemekleri | 156 |
| `balik.json` | Balık ve Deniz Ürünleri | 105 |
| `sebze.json` | Sebze Yemekleri | 112 |
| `zeytinyagli.json` | Zeytinyağlılar | 26 |
| `bakliyat.json` | Bakliyat ve Pilavlar | 128 |
| `makarna.json` | Makarnalar | 108 |
| `hamur.json` | Hamur İşleri | 160 |
| `kahvalti.json` | Kahvaltılık | 94 |
| `meze.json` | Salata ve Soğuk Mezeler | 130 |
| `tatli.json` | Tatlılar (kek, kurabiye ve pastalar dahil) | 296 |
| | **Toplam** | **1791** |

961 tarif Türk mutfağındandır ya da Türk evlerinde yapılan yemeklerdir. 830 tarif ise Türk damak tadına uygun dünya mutfağındandır: İtalyan
makarnaları, Fransız dana yemekleri, Amerikan etleri, Asya, Afrika ve Latin Amerika yemekleri, Avrupa tatlıları.
Bu tarifler `dünya mutfağı` etiketi ve bir mutfak etiketi taşır (`italyan`, `fransız`, `japon`…).
Hepsi Türkçe yazılmıştır, domuz eti ve alkol içermez. Özgün tarifte bunlar varsa yerine dana
pastırma, dana sucuk ya da hindi füme; üzüm suyu, elma suyu, sirke ya da et suyu kullanılmıştır.
Bu durum tarifin notunda yazar. Her birinin, yemeğin kendisini gösteren ve elle kontrol edilmiş
bir Wikimedia Commons fotoğrafı vardır.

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
- **etiketler** (isteğe bağlı): vejetaryen, vegan, glutensiz, fırın, ızgara, misafir sofrası, yöresel…
  `yöresel`, adı ya da bilinen kökeni bir şehre/bölgeye bağlı tarife verilir (Antep usulü, Ankara Tava,
  Erzurum Çorbası); arayüzdeki "Yöresel" seçeneği bu etiketi kullanır. 81 ilin her birinden en az bir
  yöresel tarif vardır; il için eklenen tariflerin `not` alanında il ve kaynak (ör. coğrafi işaret kaydı) yazar.
  `dünya mutfağı`, Türk mutfağı dışından gelen tariflere verilir; yanına mutfağın adı da eklenir
  (`italyan`, `meksika`, `hint`…).
- **not** (isteğe bağlı): tarifin altında gösterilen kısa not ("Bu ölçülerle 22 adet köfte çıkar.").
- İçinde "isteğe bağlı" geçen malzeme satırları kartta görünür ama aramada sayılmaz; kullanıcıya
  eksik malzeme olarak gösterilmez (ör. `"2 adet yeşil biber (servis için, isteğe bağlı)"`).
  Tarifin içinde elde edilen malzemeler de böyledir: `"2 su bardağı et suyu (etlerin haşlama suyu)"`.
- Malzemelerde `"Hamuru için:"` gibi iki noktayla biten satırlar bölüm başlığıdır; malzeme sayılmaz,
  kartta kalın yazılır.

## Fotoğraflar

Bir tarifin fotoğrafı `assets/images/<id>.jpg` adıyla konur (`.jpeg`, `.png`, `.webp` de olur).
Kendi fotoğrafı olmayan tarif, `data/foto_eslesme.json` içinde eşleştirildiyse Wikimedia Commons
arşivindeki (`assets/images/commons/`) fotoğrafı kullanır. Önce aynı yemeğin fotoğrafı aranır; yoksa
en yakın yemeğin fotoğrafı `"temsili": true` ile eşleştirilir ve kartta "Temsili fotoğraf" yazar.
Hiçbiri yoksa kategori simgesi gösterilir.
Eşleşmeler `streamlit run review_photos.py` ile kontrol edilip düzeltilir.

## Tarif ekledikten sonra

```powershell
.\.venv\Scripts\python.exe -m src.preprocess
```

Komut tarifleri doğrular (eksik alan, tekrar eden kimlik, aynı başlık), her kategorideki tarif
sayısını hedefle birlikte gösterir ve arama indekslerini yeniden kurar.
