"""Tariflere fotoğraf eşleştirme (Wikimedia Commons, ücretsiz lisanslı).

Önce tarif başlığı bilinen bir yemekle eşleştirilir ("Kayseri Mantısı" -> mantı fotoğrafı);
eşleşmezse tarifin kategorisinin fotoğrafı kullanılır. Her fotoğrafın sahibi ve lisansı
`assets/images/credits.json` dosyasında tutulur ve kartın altında gösterilir.

Fotoğrafları indirmek için (bir kere):  python -m src.images
"""
import html
import json
import re
import urllib.parse
import urllib.request
from functools import lru_cache
from pathlib import Path

from . import config
from .ingredients import tr_lower

IMAGE_DIR = config.ROOT / "assets" / "images"
CREDITS_PATH = IMAGE_DIR / "credits.json"

# (anahtar, Commons dosya adı, başlıkta aranacak kalıp). Sıra önemlidir: özel olan önce.
DISHES: list[tuple[str, str, str]] = [
    ("tavukgogsu_tatli", "Tavuk_Göğsü_Dessert.jpg", r"tavuk ?göğsü tatlı|tavukgöğsü"),
    ("hunkar_begendi", "Hünkarbeğendi.jpg", r"hünkar ?beğendi"),
    ("tavuk_sis", "Tavuk_Şiş.jpg", r"tavuk şiş"),
    ("tavuk_corba", "Chicken_soup_in_Ankara.jpg", r"tavuk (suyu )?çorba"),
    ("mercimek_corba", "Mercimek_soup_Istanbul.jpg", r"mercimek çorba"),
    ("ezogelin", "Ezogelin_soup,_bread,_and_water.jpg", r"ezogelin"),
    ("tarhana", "Tarhana_soup_in_Ankara.jpg", r"tarhana"),
    ("yayla_corba", "Yayla_chorba.jpg", r"yayla çorba|yoğurt çorba|yoğurtlu çorba"),
    ("hamsili_pilav", "Hamsili_pilav_-_Flickr_-_gulinvardar.jpg", r"hamsili pilav"),
    ("bulgur_pilav", "Bulgur_on_plate.jpg", r"bulgur pilav"),
    ("pilav", "Pilaf_of_Turkey_(as_accompany_dish).jpg", r"pilav"),
    ("icli_kofte", "Kibbeh3.jpg", r"içli köfte"),
    ("cig_kofte", "Turkish_çiğ_köfte.jpg", r"çiğ ?köfte"),
    ("kofte", "Sultanahmet_Köftesi.jpg", r"köfte"),
    ("patlican_kebap", "Patlıcan_kebap_and_company.jpg", r"patlıcan kebab"),
    ("iskender", "İskender_Kebap.jpg", r"iskender"),
    ("beyti", "Beyti_in_a_tray_at_Ankara.jpg", r"beyti"),
    ("adana", "Adana_Kebap.jpg", r"adana"),
    ("doner", "Döner_kebab_slicing.jpg", r"döner"),
    ("tantuni", "Tantuni_sokak_yemeği.jpg", r"tantuni"),
    ("kokorec", "Kokoreç.JPG", r"kokoreç"),
    ("kuzu", "Kuzu_incik_(fırın).jpg", r"kuzu (tandır|incik)"),
    ("karniyarik", "Karnıyarık_-_Lunch_at_Yanyali_Fehmi_Lokantasi_(6421044715).jpg",
     r"karnı ?yarık"),
    ("imam_bayildi", "İmam_bayıldı_AvL.JPG", r"imam ?bayıldı"),
    ("musakka", "MussakasMeMelitsanesKePatates01.JPG", r"musakka"),
    ("turlu", "Türlü_with_green_beans.jpg", r"türlü"),
    ("saksuka", "Eggplant_and_green_pepper_şakşuka_(shakshuka).jpg", r"şakşuka"),
    ("sarma", "Vişneli_Yaprak_Sarma.jpg", r"sarma"),
    ("dolma", "Speca_te_mbushura_me_mish.JPG", r"dolma"),
    ("mucver", "Turkish_latkes.jpg", r"mücver"),
    ("kuru_fasulye", "Kuru_Fasulye...JPG", r"kuru fasulye"),
    ("kisir", "Kisir.jpg", r"kısır"),
    ("humus", "Lebanese_style_hummus.jpg", r"humus"),
    ("cacik", "Cacik-1.jpg", r"cacık|cacik"),
    ("acili_ezme", "Acılı_Ezme.jpg", r"acılı ezme|ezme salata"),
    ("haydari", "Meze_ve_katıklı_ekmek.jpg", r"haydari"),
    ("coban_salata", "Shepherd's_salad,_Beyoglu_(2275153309).jpg", r"çoban salata"),
    ("menemen", "Menemen_in_pan.jpg", r"menemen"),
    ("kuymak", "Kuymak,_2020.jpg", r"kuymak|mıhlama"),
    ("kaygana", "Kaygana.jpg", r"kaygana"),
    ("omlet", "FoodOmelete.jpg", r"omlet"),
    ("sucuk", "Sucuk-2.jpg", r"sucuk"),
    ("manti", "Kayseride_bir_restoranda_Kayseri_mantısı_(cropped).jpg", r"mantı"),
    ("lahmacun", "Lahmacun.jpg", r"lahmacun"),
    ("etli_ekmek", "Etliekmek.jpg", r"etli ekmek"),
    ("su_boregi", "Su_Böreği.JPG", r"su böre"),
    ("borek", "Burek_trokut_1.png", r"börek"),
    ("gozleme", "Gözleme.JPG", r"gözleme"),
    ("pogaca", "Turkish_pogachas.jpg", r"poğaça"),
    ("acma", "Achma-Pogaca.jpg", r"\baçma\b"),
    ("simit", "Simit,_Istanbul,_Turkey_(49579014147).jpg", r"simit"),
    ("bazlama", "Bazlama_cooked.jpg", r"bazlama"),
    ("kumpir", "Kumpir_-_Turkish_Cuisine.jpg", r"kumpir"),
    ("pizza", "Pizza-3007395.jpg", r"pizza"),
    ("krep", "Crepes_dsc07085.jpg", r"krep"),
    ("makarna", "(Pasta)_by_David_Adam_Kess_(pic.2).jpg", r"makarna|spagetti|erişte"),
    ("baklava", "Baklava(1).png", r"baklava"),
    ("kunefe", "Künefe_20230904.jpg", r"künefe"),
    ("kazandibi", "Kazandibi_2023.jpg", r"kazandibi"),
    ("sutlac", "Sütlaç_(Hamsiköy).jpg", r"sütlaç"),
    ("muhallebi", "Mhallabiyyeh_(Arabic_milk_pudding).jpg", r"muhallebi|puding"),
    ("asure", "Aşure.jpg", r"aşure"),
    ("revani", "Basboosa.jpg", r"revani"),
    ("helva", "PistHalva.jpg", r"helva"),
    ("lokum", "Turkish_delight_from_Istanbul.jpg", r"lokum"),
    ("pismaniye", "Pismaniye_1_(Piotr_Kuczynski).jpg", r"pişmaniye"),
    ("tiramisu", "Tiramisu_-_Raffaele_Diomede.jpg", r"tiramisu"),
    ("cheesecake", "My_first_cheesecake.jpg", r"cheesecake"),
    ("brownie", "Chocolatebrownie.JPG", r"brownie"),
    ("kurabiye", "Gurabija_(гурабија,Qurabiya;_Cuisine_of_Serbia).jpg", r"kurabiye"),
    ("ayran", "Fresh_ayran.jpg", r"ayran"),
    ("turk_kahvesi", "Turkish_coffee_in_Istanbul.jpg", r"türk kahve"),
    ("cay", "Turkish_tea2.jpg", r"\bçay(ı)?\b"),
    ("limonata", "Mug_of_Lemonade.jpg", r"limonata"),
    ("salgam", "Yeni3.jpg", r"şalgam"),
    ("boza", "Törökboza.JPG", r"\bboza\b"),
    ("salep", "Salep_drink.jpg", r"sa(h)?lep"),
    ("balik_ekmek", "Fish_sandwich,_Istanbul,_Turkey.JPG", r"balık ekmek"),
]

# Başlık bilinen bir yemekle eşleşmezse kategori fotoğrafı
GROUP_IMAGES: dict[str, tuple[str, str]] = {
    "Çorba": ("mercimek_corba", "Mercimek_soup_Istanbul.jpg"),
    "Kek & Kurabiye": ("kek", "Chocolate_Sour_Cream_Bundt_Cake,_March_2008.jpg"),
    "Tatlı": ("baklava", "Baklava(1).png"),
    "Tavuk": ("tavuk_sis", "Tavuk_Şiş.jpg"),
    "Balık & Deniz Ürünleri": ("balik", "Fish_stuffed_with_Thai_herbs.jpg"),
    "Et Yemekleri": ("adana", "Adana_Kebap.jpg"),
    "Hamur İşi": ("pogaca", "Turkish_pogachas.jpg"),
    "Pilav & Makarna": ("pilav", "Pilaf_of_Turkey_(as_accompany_dish).jpg"),
    "Bakliyat": ("kuru_fasulye", "Kuru_Fasulye...JPG"),
    "Sebze & Zeytinyağlı": ("turlu", "Türlü_with_green_beans.jpg"),
    "Salata & Meze": ("coban_salata", "Shepherd's_salad,_Beyoglu_(2275153309).jpg"),
    "Kahvaltılık": ("kahvalti", "TurkishBreakfastAtCesme.jpg"),
    "İçecek": ("ayran", "Fresh_ayran.jpg"),
    "Diğer": ("turk_mutfagi", "Food_fromTurkey.jpg"),
}

_DISH_PATTERNS = [(key, re.compile(pattern)) for key, _, pattern in DISHES]


@lru_cache(maxsize=1)
def _credits() -> dict:
    if not CREDITS_PATH.exists():
        return {}
    return json.loads(CREDITS_PATH.read_text(encoding="utf-8"))


def match_dish(title: str, available: set[str] | None = None) -> str | None:
    """Başlıktaki yemeği bulur. Türkçede asıl yemek adı sondadır ve "-lı/-li/-lu/-lü"
    eki "içinde X olan" demektir:
        "Tavuklu Sarma Börek" -> börek      "Sucuklu Makarna" -> makarna (sucuk değil)
    """
    t = tr_lower(title)
    # En sağda biten eşleşme kazanır; aynı yerde bitenlerden uzun olan ("bulgur pilav" > "pilav")
    best = None  # (bitiş konumu, -başlangıç, -liste sırası, anahtar)
    for order, (key, pattern) in enumerate(_DISH_PATTERNS):
        if available is not None and key not in available:
            continue
        for m in pattern.finditer(t):
            if re.match(r"l[ıiuü]", t[m.end():]):   # "sucuklu", "pilavlı": sıfat, yemek değil
                continue
            cand = (m.end(), -m.start(), -order, key)
            if best is None or cand > best:
                best = cand
    return best[3] if best else None


def image_for(title: str, group: str) -> dict | None:
    """Dönüş: {"path", "author", "license", "source", "kind": "yemek"|"kategori"} ya da None."""
    credits = _credits()
    key = match_dish(title, set(credits))
    kind = "yemek"
    if key is None:
        key, kind = GROUP_IMAGES.get(group, GROUP_IMAGES["Diğer"])[0], "kategori"
    info = credits.get(key)
    if not info:
        return None
    path = IMAGE_DIR / info["file"]
    return {**info, "path": str(path), "kind": kind} if path.exists() else None


# ---------------------------------------------------------------------------
# İndirme (bir kere çalıştırılır)
# ---------------------------------------------------------------------------
UA = {"User-Agent": "TarifAgent-StudentProject/1.0 (educational, non-commercial)"}


def _fetch(url: str, retries: int = 5) -> bytes:
    """İstek atar; "çok fazla istek" (429) gelirse bekleyip tekrar dener."""
    import time
    from urllib.error import HTTPError

    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except HTTPError as e:
            if e.code != 429 or attempt == retries - 1:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 15 * (attempt + 1)
            print(f"    (sunucu yoğun, {wait} sn bekleniyor)")
            time.sleep(wait)
    raise RuntimeError("unreachable")


def _api(params: dict) -> dict:
    return json.loads(_fetch("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)))


def _compress(path: Path, width: int = 640) -> Path:
    """Fotoğrafı en fazla `width` piksel genişlikte, kaliteli bir JPEG'e çevirir (~50-120 KB)."""
    from PIL import Image

    out = path.with_suffix(".jpg")
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((width, width * 2))
        im.save(out.with_suffix(".tmp"), "JPEG", quality=82, optimize=True, progressive=True)
    out.with_suffix(".tmp").replace(out)
    if path != out:
        path.unlink()
    return out


def _save_credits(credits: dict) -> None:
    CREDITS_PATH.write_text(json.dumps(credits, ensure_ascii=False, indent=1), encoding="utf-8")


def _strip_html(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def download_all(width: int = 640) -> None:
    import time

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    wanted = {k: f for k, f, _ in DISHES} | {k: f for k, f in GROUP_IMAGES.values()}
    credits = dict(_credits())
    for key, filename in wanted.items():
        info = credits.get(key)
        if info and info.get("commons_file") not in (None, filename):
            (IMAGE_DIR / info["file"]).unlink(missing_ok=True)   # listede fotoğraf değişmiş
            credits.pop(key)
            info = None
        if info and (IMAGE_DIR / info["file"]).exists():
            path = IMAGE_DIR / info["file"]
            if path.suffix != ".jpg" or path.stat().st_size > 160_000:
                info["file"] = _compress(path, width).name
            info.setdefault("commons_file", filename)
            continue
        data = _api({"action": "query", "titles": f"File:{filename}", "prop": "imageinfo",
                     "iiprop": "url|extmetadata", "iiurlwidth": width, "format": "json"})
        page = next(iter(data["query"]["pages"].values()))
        if "imageinfo" not in page:
            print(f"  ✗ {key}: Commons'ta bulunamadı ({filename})")
            continue
        info = page["imageinfo"][0]
        meta = info.get("extmetadata", {})
        license_name = meta.get("LicenseShortName", {}).get("value", "")
        if not re.search(r"CC|Public domain|PD", license_name, re.I):
            print(f"  ✗ {key}: lisans uygun değil ({license_name})")
            continue
        ext = ".png" if filename.lower().endswith(".png") else ".jpg"
        out = IMAGE_DIR / f"{key}{ext}"
        if not out.exists():  # yarıda kalan önceki indirmeden kalmışsa tekrar indirme
            out.write_bytes(_fetch(info.get("thumburl") or info["url"]))
        out = _compress(out, width)
        credits[key] = {
            "file": out.name,
            "commons_file": filename,
            "author": _strip_html(meta.get("Artist", {}).get("value", "")) or "Bilinmiyor",
            "license": license_name,
            "license_url": meta.get("LicenseUrl", {}).get("value", ""),
            "source": info.get("descriptionurl", ""),
        }
        _save_credits(credits)  # yarıda kesilirse kaldığı yerden devam edebilsin
        print(f"  ✓ {key:16s} {out.stat().st_size // 1024:4d} KB  {license_name}")
        time.sleep(2)  # Wikimedia sunucularına nazik davran
    _save_credits(credits)
    _credits.cache_clear()
    print(f"Toplam {len(credits)} fotoğraf -> {IMAGE_DIR}")


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    download_all()
