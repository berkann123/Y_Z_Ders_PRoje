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

SWEET = {"Tatlı", "Kek & Kurabiye"}
SAVORY = {"Çorba", "Tavuk", "Balık & Deniz Ürünleri", "Et Yemekleri", "Hamur İşi",
          "Pilav & Makarna", "Bakliyat", "Sebze & Zeytinyağlı", "Salata & Meze",
          "Kahvaltılık", "Diğer"}
MEAT = {"Et Yemekleri", "Tavuk"}

# (anahtar, Commons dosya adı, başlıkta aranacak kalıp[, izin verilen kategoriler])
# - Kalıp kelime başında aranır ("garnitürlü" içindeki "türlü" eşleşmez).
# - Dosya adı None olanlar "genel baş kelime"dir (çorba, tatlı, sos…): yemeğe özel
#   fotoğrafları yoktur, kazanırlarsa kategori fotoğrafı gösterilir. Böylece
#   "Kışlık Menemenden Domates Çorbası" menemen fotoğrafı almaz.
# - Kategori kısıtı, aynı kelimenin farklı yemek türlerinde başka anlama geldiği
#   durumlar içindir ("Sultan Sarması" bir tatlıdır, yaprak sarma değil).
DISHES: list[tuple] = [
    # -- Çorbalar
    ("tavukgogsu_tatli", "Tavuk_Göğsü_Dessert.jpg", r"tavuk ?göğsü tatlı|tavukgöğsü"),
    ("tavuk_corba", "Chicken_soup_in_Ankara.jpg", r"tavuk (suyu )?çorba"),
    ("mercimek_corba", "Mercimek_soup_Istanbul.jpg", r"mercimek çorba"),
    ("ezogelin", "Ezogelin_soup,_bread,_and_water.jpg", r"ezogelin"),
    ("tarhana", "Tarhana_soup_in_Ankara.jpg", r"tarhana"),
    ("yayla_corba", "Yayla_chorba.jpg",
     r"yayla çorba|yoğurt çorba|yoğurtlu çorba|ayran aşı( çorba)?|ayran çorba"),
    ("domates_corba", "Tomato_soup,_Turkish_style.jpg", r"domates çorba"),
    ("_corba", None, r"çorba"),
    # -- Et, köfte, kebap
    ("hunkar_begendi", "Hünkarbeğendi.jpg", r"hünkar ?beğendi"),
    ("tavuk_sis", "Tavuk_Şiş.jpg", r"tavuk şiş"),
    ("icli_kofte", "Kibbeh3.jpg", r"içli köfte"),
    ("cig_kofte", "Turkish_çiğ_köfte.jpg", r"çiğ ?köfte"),
    ("mercimek_kofte", "Mercimek_köftesi.jpg", r"mercimek ?köfte|mercimekli köfte"),
    ("kofte", "Sultanahmet_Köftesi.jpg", r"köfte", MEAT),
    ("patlican_kebap", "Patlıcan_kebap_and_company.jpg", r"patlıcan kebab|patlıcan kebap"),
    ("iskender", "İskender_Kebap.jpg", r"iskender"),
    ("beyti", "Beyti_in_a_tray_at_Ankara.jpg", r"beyti"),
    ("adana", "Adana_Kebap.jpg", r"adana (kebab|kebap|dürüm|sıkma|çöp|köfte)|adana$"),
    ("doner", "Döner_kebab_slicing.jpg", r"döner"),
    ("tantuni", "Tantuni_sokak_yemeği.jpg", r"tantuni"),
    ("kokorec", "Kokoreç.JPG", r"kokoreç"),
    ("kuzu", "Kuzu_incik_(fırın).jpg", r"kuzu (tandır|incik)"),
    ("kavurma", "Kavurma_(veal).jpg", r"(?<!mantar )(?<!pazı )(?<!ıspanak )(?<!turşu )(?<!tirmit )kavurma|et sote|et kızartma", MEAT | {"Kahvaltılık", "Diğer"}),
    ("hamburger", "Hamburger_gn14.jpg", r"hamburger|burger", SAVORY),
    ("ciger", "Arnavut_ciğeri.jpg", r"ciğer"),
    ("pirzola", "Lamb_chops_with_mash.JPG", r"pirzola|kuzu kotlet", {"Et Yemekleri"}),
    # -- Tavuk
    ("kanat", "Chicken_Wings_with_Montreal_Seasoning.jpg", r"(tavuk )?kanat"),
    ("firin_tavuk", "Roasted_Chicken_with_Potato.jpg",
     r"fırında (bütün )?(tavuk|piliç)|(tavuk|piliç) (but|baget|budu)|bütün tavuk|tavuk but"),
    ("tavuk_yemek", "Chicken_stew_(Turkey).jpg",
     r"tavuk (sote|haşlama|yahni|yemeği|güveç|tava|kavurma)|tavuk$"),
    # -- Balık
    ("hamsi", "Hamsi_tava.jpg", r"hamsi"),
    ("somon", "Grilled_plated_salmon_fillet.jpg", r"somon"),
    ("balik", "Levrek_ızgara.jpg",
     r"balı(k|ğ)|levrek|çupra|çipura|alabalık|palamut|uskumru|sardalya|mezgit|lüfer|istavrit"),
    # -- Sebze, zeytinyağlı, bakliyat
    ("karniyarik", "Karnıyarık_-_Lunch_at_Yanyali_Fehmi_Lokantasi_(6421044715).jpg",
     r"karnı ?yarık"),
    ("imam_bayildi", "İmam_bayıldı_AvL.JPG", r"imam ?bayıldı"),
    ("musakka", "MussakasMeMelitsanesKePatates01.JPG", r"musakka"),
    ("turlu", "Türlü_with_green_beans.jpg", r"türlü"),
    ("saksuka", "Eggplant_and_green_pepper_şakşuka_(shakshuka).jpg", r"şakşuka"),
    ("sarma", "Vişneli_Yaprak_Sarma.jpg",
     r"(yaprak|lahana|pazı|asma|zeytinyağlı|pirinçli|etli|ekşili)\w* sarma|^sarma",
     {"Sebze & Zeytinyağlı", "Et Yemekleri", "Salata & Meze", "Diğer"}),
    ("dolma", "Speca_te_mbushura_me_mish.JPG", r"dolma", SAVORY),
    ("mucver", "Turkish_latkes.jpg", r"mücver"),
    ("kuru_fasulye", "Kuru_Fasulye...JPG", r"kuru fasulye|kuru fasülye|barbunya", SAVORY),
    ("taze_fasulye", "Zeytinyağlı_taze_fasulye_from_Turkey.jpg",
     r"taze fasulye|zeytinyağlı fasulye|yeşil fasulye|çalı fasulye"),
    ("ispanak", "Ispanak_yemeği.jpg", r"ıspanak (yemeği|kavurma)|ıspanak$"),
    ("nohut", "Nohut_yahnisi.jpg", r"nohut", SAVORY),
    ("falafel", "Falafel_1.JPG", r"falafel"),
    ("keskek", "Tokat_keshkek.jpg", r"keşkek"),
    ("patates_kizartma", "French_Fries.JPG", r"patates kızartma|parmak patates"),
    ("_kizartma", None, r"kızartma"),
    # -- Salata, meze
    ("kisir", "Kisir.jpg", r"kısır"),
    ("humus", "Lebanese_style_hummus.jpg", r"humus"),
    ("cacik", "Cacik-1.jpg", r"cacık|cacik"),
    ("acili_ezme", "Acılı_Ezme.jpg", r"acılı ezme|ezme salata|^ezme"),
    ("haydari", "Meze_ve_katıklı_ekmek.jpg", r"haydari"),
    ("coban_salata", "Shepherd's_salad,_Beyoglu_(2275153309).jpg", r"çoban salata"),
    ("salata", "Mixed_salad_in_Ankara.jpg", r"salata(?!lık)"),
    ("tursu", "Torshi_from_Turkey_(Turşu).jpg", r"turşu"),
    ("meze", "Cold_platter_from_Turkey.jpg", r"meze"),
    # -- Kahvaltılık
    ("menemen", "Menemen_in_pan.jpg", r"menemen"),
    ("kuymak", "Kuymak,_2020.jpg", r"kuymak|mıhlama"),
    ("kaygana", "Kaygana.jpg", r"kaygana"),
    ("omlet", "FoodOmelete.jpg", r"omlet"),
    ("sucuk", "Sucuk-2.jpg", r"(?<!cevizli )sucuk", SAVORY),
    ("recel", "Jam_jar,_Kazakhstan.jpg", r"reçel|marmelat"),
    ("pankek", "Pancakes_on_table_2.jpg", r"pankek|pancake"),
    # -- Hamur işi
    ("manti", "Kayseride_bir_restoranda_Kayseri_mantısı_(cropped).jpg", r"mantı"),
    ("lahmacun", "Lahmacun.jpg", r"lahmacun"),
    ("etli_ekmek", "Etliekmek.jpg", r"etli ekme(k|ğ)"),
    ("balik_ekmek", "Fish_sandwich,_Istanbul,_Turkey.JPG", r"balık ekme(k|ğ)"),
    ("ekmek", "Turkish_bread_somun.jpg", r"ekme(k|ğ)|somun", SAVORY),
    ("pide", "Pide_in_Turkey.jpg", r"pide", SAVORY),
    ("su_boregi", "Su_Böreği.JPG", r"su böre(k|ğ)"),
    ("borek", "Burek_trokut_1.png", r"böre(k|ğ)"),
    ("gozleme", "Gözleme.JPG", r"gözleme"),
    ("pogaca", "Turkish_pogachas.jpg", r"poğaça"),
    ("acma", "Achma-Pogaca.jpg", r"açma\b"),
    ("corek", "Çörek_in_a_plate.jpg", r"çöre(k|ğ)"),
    ("simit", "Simit,_Istanbul,_Turkey_(49579014147).jpg", r"simit(?! aşı)"),
    ("bazlama", "Bazlama_cooked.jpg", r"bazlama|lavaş"),
    ("pisi", "İkrama_hazır_pişi.jpg", r"pişi\b"),
    ("tost", "Ayvalık_tostu.jpg", r"tost|sandviç|sandwich", SAVORY),
    ("kis", "Spinach_Quiche_-_Julien_Plumart_2025-10-14.jpg", r"kiş\b|quiche"),
    ("kumpir", "Kumpir_-_Turkish_Cuisine.jpg", r"kumpir"),
    ("pizza", "Pizza-3007395.jpg", r"pizza", SAVORY),
    ("krep", "Crepes_dsc07085.jpg", r"krep"),
    # -- Pilav, makarna
    ("hamsili_pilav", "Hamsili_pilav_-_Flickr_-_gulinvardar.jpg", r"hamsili pilav"),
    ("bulgur_pilav", "Bulgur_on_plate.jpg", r"bulgur pilav"),
    ("pilav", "Pilaf_of_Turkey_(as_accompany_dish).jpg", r"pilav"),
    ("lazanya", "Lasagna_3.jpg", r"lazanya|lasagna"),
    ("makarna", "(Pasta)_by_David_Adam_Kess_(pic.2).jpg",
     r"makarna|spagetti|spaghetti|erişte|fettuc+in|penne|noodle"),
    # -- Tatlılar
    ("baklava", "Baklava(1).png", r"baklava"),
    ("kunefe", "Künefe_20230904.jpg", r"künefe"),
    ("kadayif", "Tel_kadayif.jpg", r"kadayıf"),
    ("kazandibi", "Kazandibi_2023.jpg", r"kazandibi"),
    ("sutlac", "Sütlaç_(Hamsiköy).jpg", r"sütlaç"),
    ("muhallebi", "Mhallabiyyeh_(Arabic_milk_pudding).jpg", r"muhallebi|puding|magnolia",
     SWEET | {"Kahvaltılık"}),
    ("asure", "Aşure.jpg", r"aşure"),
    ("revani", "Basboosa.jpg", r"revani"),
    ("helva", "PistHalva.jpg", r"helva"),
    ("lokum", "Turkish_delight_from_Istanbul.jpg", r"lokum", SWEET | {"Diğer"}),
    ("pismaniye", "Pismaniye_1_(Piotr_Kuczynski).jpg", r"pişmaniye"),
    ("tiramisu", "Tiramisu_-_Raffaele_Diomede.jpg", r"tiramisu"),
    ("cheesecake", "My_first_cheesecake.jpg", r"cheesecake"),
    ("brownie", "Chocolatebrownie.JPG", r"browni(e)?"),
    ("profiterol", "Choux_à_la_crème_(19387655069).jpg", r"profiterol|ekler\b"),
    ("dondurma", "Ice_cream_with_garnish.jpg", r"dondurma"),
    ("tart", "Fruit_tart_3.jpg", r"tart(?!ar)|turta"),
    ("muffin", "Plain_vanilla_muffin_in_Tuntorp.jpg", r"muffin|cupcake|kapkek"),
    ("pasta", "Chocolate_layer_cake_slice_with_ice_cream.jpg", r"pasta(?!ne|hane|rma)"),
    ("kek", "Chocolate_Sour_Cream_Bundt_Cake,_March_2008.jpg", r"kek(?!ik)"),
    ("kurabiye", "Gurabija_(гурабија,Qurabiya;_Cuisine_of_Serbia).jpg", r"kurabiye"),
    ("_tatli", None, r"tatlı"),
    # -- İçecekler
    ("ayran", "Fresh_ayran.jpg", r"ayran", {"İçecek", "Diğer"}),
    ("turk_kahvesi", "Turkish_coffee_in_Istanbul.jpg", r"türk kahve|dibek kahve|menengiç"),
    ("kahve", "Caffe_Latte_cup.jpg", r"kahve|latte|cappuccino|mocha|dalgona|frappe|espresso",
     {"İçecek", "Diğer"}),
    ("cay", "Turkish_tea2.jpg", r"(demli|siyah|türk|rize|tavşan kanı) çay|çay demle",
     {"İçecek", "Diğer"}),
    ("bitki_cayi", "Herbal_Tea_01.jpg", r"çay[ıi]?\b", {"İçecek", "Diğer"}),
    ("limonata", "Mug_of_Lemonade.jpg", r"limonata"),
    ("salgam", "Yeni3.jpg", r"şalgam"),
    ("boza", "Törökboza.JPG", r"boza\b"),
    ("salep", "Salep_drink.jpg", r"sa(h)?lep"),
    ("smoothie", "Kiwi_Smoothie.jpg", r"smoothie|milkshake|shake\b"),
    ("hosaf", "Turkish_hoşaf.jpg", r"hoşaf|komposto"),
    ("meyve_suyu", "Orange_juice_1_edit1.jpg", r"(?!şalgam)\w+ suyu|şerbet", {"İçecek"}),
    # -- Genel baş kelimeler (yemeğe özel fotoğraf yok -> kategori fotoğrafı)
    ("_sos", None, r"sos(u)?\b"),
    ("_salca", None, r"salça"),
    ("_konserve", None, r"konserve"),
    ("_seker", None, r"şeker(leme)?\b"),
]

# Başlık bilinen bir yemekle eşleşmezse kategori fotoğrafı ("temsili görsel")
GROUP_IMAGES: dict[str, tuple[str, str]] = {
    "Çorba": ("mercimek_corba", "Mercimek_soup_Istanbul.jpg"),
    "Kek & Kurabiye": ("kek", "Chocolate_Sour_Cream_Bundt_Cake,_March_2008.jpg"),
    "Tatlı": ("tatli_cesit", "Turkish_desserts_at_a_food_market_in_Ankara.jpg"),
    "Tavuk": ("tavuk_yemek", "Chicken_stew_(Turkey).jpg"),
    "Balık & Deniz Ürünleri": ("balik", "Levrek_ızgara.jpg"),
    "Et Yemekleri": ("kavurma", "Kavurma_(veal).jpg"),
    "Hamur İşi": ("pogaca", "Turkish_pogachas.jpg"),
    "Pilav & Makarna": ("pilav", "Pilaf_of_Turkey_(as_accompany_dish).jpg"),
    "Bakliyat": ("kuru_fasulye", "Kuru_Fasulye...JPG"),
    "Sebze & Zeytinyağlı": ("turlu", "Türlü_with_green_beans.jpg"),
    "Salata & Meze": ("salata", "Mixed_salad_in_Ankara.jpg"),
    "Kahvaltılık": ("kahvalti", "TurkishBreakfastAtCesme.jpg"),
    "İçecek": ("meyve_suyu", "Orange_juice_1_edit1.jpg"),
    "Diğer": ("turk_mutfagi", "Food_fromTurkey.jpg"),
}

_LETTERS = "a-zçğıöşüâîû"
_DISH_PATTERNS = [(d[0], re.compile(rf"(?<![{_LETTERS}])(?:{d[2]})"), d[3] if len(d) > 3 else None)
                  for d in DISHES]
# Kelimenin geri kalanı bu eklerden biriyse eşleşen kelime yemeğin adı değildir:
#   "sucukLU makarna", "menemenDEN çorba", "kısırA rakip", "bazlamaDA çılbır", "dönerLERE"
_SKIP_SUFFIX = re.compile(r"l[ıiuü].*|(s?[ıiuü]n)?[dt][ae]n?|y?l[ae]|l[ae]r[ae]|(s?[ıiuü]n|y)?[ae]")
# Ardından gelen kelime benzetme bildiriyorsa yemek o değildir: "lokum gibi et", "brownie tadında kek"
_SKIP_NEXT = re.compile(r"\s+(tad[ıi]n(da|a)|tad[ıi]\b|gibi|lezzetinde|kıvamında|görünümlü|"
                        r"yerine|kılıklı|sanıl|sanıy|zannet|rakip|niyetine)")
# Yemek adından sonra gelip anlamı değiştirmeyen kelimeler: "hünkar beğendi kebabı"
_FILLER = re.compile(r"(\s+(kebab[ıi]|kebap|yemeği|tatlısı|tarifi|usulü|yapımı))+")


@lru_cache(maxsize=1)
def _credits() -> dict:
    if not CREDITS_PATH.exists():
        return {}
    return json.loads(CREDITS_PATH.read_text(encoding="utf-8"))


def _best_match(t: str, available: set[str] | None, group: str | None) -> str | None:
    # En sağda biten eşleşme kazanır; aynı yerde bitenlerden uzun olan ("bulgur pilavı" > "pilavı")
    best = None  # (bitiş konumu, -başlangıç, -liste sırası, anahtar)
    for order, (key, pattern, groups) in enumerate(_DISH_PATTERNS):
        if available is not None and not key.startswith("_") and key not in available:
            continue
        if group and groups and group not in groups:
            continue
        for m in pattern.finditer(t):
            word_end = re.compile(rf"[{_LETTERS}]*").match(t, m.end()).end()
            if _SKIP_SUFFIX.fullmatch(t[m.end():word_end]) or _SKIP_NEXT.match(t, word_end):
                continue
            filler = _FILLER.match(t, word_end)
            end = filler.end() if filler else word_end
            cand = (end, -m.start(), -order, key)
            if best is None or cand > best:
                best = cand
    return best[3] if best else None


def match_dish(title: str, available: set[str] | None = None, group: str | None = None) -> str | None:
    """Başlıktaki yemeği bulur; bulamazsa ya da başlık genel bir kelimeyle bitiyorsa
    ("... Çorbası", "... Sosu") None döner. Türkçede asıl yemek adı sondadır ve
    "-lı/-li/-lu/-lü" eki "içinde X olan" demektir:
        "Tavuklu Sarma Börek" -> börek      "Sucuklu Makarna" -> makarna (sucuk değil)
    Parantez içi önce yok sayılır; ana başlıkta yemek yoksa parantez içine bakılır:
        "Acılı Ezme (Lahmacun Yanına)" -> acılı ezme    "Yoğurt Tatlısı (Revani)" -> revani
    """
    t = tr_lower(title)
    main = " ".join(re.sub(r"\([^)]*\)?|[!:;/–-]", " ", t).split())
    key = _best_match(main, available, group)
    if key is None or key.startswith("_"):
        inner = " ".join(re.findall(r"\(([^)]*)\)?", t))
        inner_key = _best_match(inner, available, group) if inner else None
        if inner_key and not inner_key.startswith("_"):
            key = inner_key
    return None if key is None or key.startswith("_") else key


def image_for(title: str, group: str) -> dict | None:
    """Dönüş: {"path", "author", "license", "source", "kind": "yemek"|"kategori"} ya da None."""
    credits = _credits()
    key = match_dish(title, set(credits), group)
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
    wanted = {d[0]: d[1] for d in DISHES if d[1]} | {k: f for k, f in GROUP_IMAGES.values()}
    # Listeden çıkarılan fotoğrafları sil
    for key in set(credits := dict(_credits())) - set(wanted):
        (IMAGE_DIR / credits.pop(key)["file"]).unlink(missing_ok=True)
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
