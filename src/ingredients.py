"""Türkçe malzeme metinlerini temizleme, eşleştirme ve sözlük yedeği.

Örnek:  "2 adet orta boy kuru soğan (ince doğranmış)"  ->  "kuru soğan"
        "1 tatlı kaşığı pulbiber"                      ->  "pul biber"
"""
import html
import itertools
import re
import unicodedata

FRACTIONS = "¼½¾⅓⅔⅛⅜⅝⅞⅕⅖⅗⅘⅙⅚"


def tr_lower(s: str) -> str:
    # NFC: ayrışık yazılmış harfleri ("g" + işaret) tek harfe ("ğ") birleştirir
    s = unicodedata.normalize("NFC", s)
    return s.replace("I", "ı").replace("İ", "i").lower()


# ---------------------------------------------------------------------------
# 1) Yazım birliği: aynı malzemenin farklı yazımları tek biçime indirilir
# ---------------------------------------------------------------------------
ALIASES = [
    # kısaltılmış ölçüler: "tatlı k.", "y. kaşığı", "çay k" -> silinir
    (r"\b(su|çay|yemek|tatlı|kahve|çorba|y|t|ç)\.?\s*(bardağı\w*|bardak\w*|kaşığı\w*|kaşık\w*|fincanı\w*|k|b)\b\.?", " "),
    (r"\b(limonsuyu|limonun suyu)\b", "limon suyu"),
    (r"\bportakalın suyu\b", "portakal suyu"),
    (r"\bceviz içi\b", "ceviz"),
    (r"\byumurta(nın)? (beyazı|akı)\b", "yumurta akı"),
    (r"\bkabartma ?tozu\b", "kabartma tozu"),
    (r"\bçörek ?otu\b", "çörek otu"),
    (r"\bkrem ?[sş]anti\b", "krem şanti"),
    (r"\b(tereyağ|teremyağ|teremyağı)\b", "tereyağı"),   # Teremyağ: tereyağı markası
    (r"\bkiyma\b", "kıyma"),
    # yağ oranı malzemenin adı değildir: "az yağlı kıyma" -> kıyma ("az" atılıp "yağlı kıyma" kalmasın)
    (r"\b((az|orta|çok|tam) )?yağ(lı|sız) (?=(kıyma|dana|kuzu|et|süt|yoğurt|krema|beyaz|peynir))", " "),
    (r"\byesil\b", "yeşil"),
    (r"\bsogan\b", "soğan"),
    (r"\bsivribiber\b", "sivri biber"),
    (r"\bkörü\b", "köri"),
    (r"\b(kırmızı )?pul ?biber\b", "pul biber"),
    (r"\bkara biber\b", "karabiber"),
    (r"\b(kırmızı toz biber|toz kırmızı biber|kırmızı biber tozu)\b", "toz biber"),
    (r"\bsıvı ?yağ(ı)?\b", "sıvı yağ"),
    (r"\bayçiçe(k|ği) ?yağı\b", "sıvı yağ"),
    (r"\bzeytin ?yağı?\b", "zeytinyağı"),
    (r"\btere ?yağı\b", "tereyağı"),
    (r"\bhindistan ?cevizi(nin)?\b", "hindistancevizi"),
    (r"\bsarımsak dişi\b", "sarımsak"),
    (r"\bmaydonoz\b", "maydanoz"),
    (r"\bsalca\b", "salça"),
    # yazım hataları ve ayrı/bitişik yazımlar
    (r"\bkas[ıi]ğ", "kaşığ"),                           # "tatlı kasığı" -> kaşığı
    (r"\b(yarim|yarın)\b", "yarım"),
    (r"\b(dış|dis|diş)\s+(rendelenmi[sş]\s+)?sarımsak", "sarımsak"),
    (r"\bay ?çiçe(k|ği)? ?yağ(ı)?\b", "sıvı yağ"),
    (r"\bkuş ?başı\b", "kuşbaşı"),
    # "dana kuşbaşı" bir ettir: "et", "dana eti" yazan kullanıcıyla da eşleşsin
    (r"\b(dana|kuzu|koyun|sığır|dana veya kuzu) kuşbaşı\b(?! et)", r"kuşbaşı \1 eti"),
    # dana etinin parça adları: "bonfile" -> "bonfile dana eti" ("et", "dana", "bonfile" ile eşleşir)
    # "tavuk bonfile" / "piliç bonfile" dana sayılmaz
    (r"(?<!tavuk )(?<!piliç )\b(dana |sığır )?(bonfile|biftek|antrikot|kontrfile)\b(?! (dana|sığır|et))",
     r"\2 dana eti"),
    (r"\bkanad(ı|ları)\b", "kanat"),                     # "tavuk kanadı" -> tavuk kanat
    (r"\bdere ?otu\b", "dereotu"),
    (r"\bbal ?kaba(k|ğ)", r"balkaba\1"),                 # "bal kabağı" -> balkabağı
    (r"\bkara ?lahana", "karalahana"),
    (r"\b(taze|yeşil) fasulye\w*", "yeşil fasulye"),     # kuru fasulyeyle karışmasın
    (r"\bsemiz ?otu\b", "semizotu"),
    (r"\bkeçi ?boynuzu\b", "keçiboynuzu"),
    (r"\bkültür mantar\w*", "mantar"),                    # "kültür mantarı" -> mantar
    (r"\bistiridye mantar\w*", "istiridye mantar"),     # "mantar" yazan kullanıcıyla da eşleşsin
    (r"\barap ?saçı\b", "marata"),                       # arapsaçı = marata (yabani rezene)
    (r"\bavakado", "avokado"),                            # sık yazım hatası: "avakadolu" -> avokadolu
    (r"\bbalı(ğı|kları)\b", "balık"),                     # "levrek balığı" -> levrek balık
    # ölçü olarak kullanılan kaplar: "1 türk kahvesi fincanı sıvı yağ", "1 çay tabağı kaşar"
    (r"\btürk kahvesi (fincanı\w*)?\s*(?=(un|şeker|toz şeker|pudra şekeri|sıvı yağ|su|süt|"
     r"yoğurt|krema|tereyağı|zeytinyağı|irmik|nişasta|mısır|ceviz|fındık|kakao|yağ)\b)", " "),
    (r"\b(türk )?kahve(si)? fincanı\w*", " "),
    (r"\b(çay|yemek) tabağı\w*( dolusu)?", " "),
    (r"\bkibrit kutusu\w*", " "),
    (r"\b(çorba |sos |salata |küçük |orta )?kase(si|sı)?\w*\b", " "),
    (r"\b(su|çay) bar\b\.?", " "),
    # yalnızca miktar bildiren "damla": "birkaç damla limon" (ama "damla çikolata" kalır)
    (r"\b((bir ?)?kaç |bir )?damla (?=(limon|sıvı yağ|zeytinyağı|vanilya|gıda|sirke))", " "),
    # malzeme değil kap / araç / marka
    (r"\b(vestel|sütaş|pınar|içim|torku|ülker|oetker|nestle|knorr|maggi)\b", " "),
]

# Malzeme değil, mutfak gereci olan satırlar tamamen atılır
NON_FOOD = re.compile(r"pişirici|folyo|pişirme kağıd|yağlı kağıt|streç|kürdan|"
                      r"tencere|mutfak robot|blender|rondo")

# İyelik ekli biçimleri yalın hale getirir ("dana eti" -> "dana et")
STEMS = {
    "eti": "et", "sütü": "süt", "göğsü": "göğüs", "butu": "but", "kıyması": "kıyma",
    "salçası": "salça", "sosu": "sos", "unu": "un", "yağı": "yağ",
    "ezmesi": "ezme", "pekmezi": "pekmez", "sirkesi": "sirke", "peyniri": "peynir",
    "yoğurdu": "yoğurt", "cevizi": "ceviz", "fıstığı": "fıstık", "biberi": "biber",
    "fasulyesi": "fasulye", "nişastası": "nişasta", "reçeli": "reçel", "şurubu": "şurup",
    "çikolatası": "çikolata", "kreması": "krema", "kabuğu": "kabuk", "yaprağı": "yaprak",
    "unları": "un", "şekeri": "şeker", "domatesi": "domates", "soğanı": "soğan", "patatesi": "patates",
}

# ---------------------------------------------------------------------------
# 2) Atılacak kelimeler: ölçüler, miktarlar, hazırlık sıfatları
# ---------------------------------------------------------------------------
UNIT_PHRASES = [  # uzun olanlar önce: "su bardağından" -> "su bardağı" + "ndan" kalmasın
    "su bardağından", "su bardağının", "çay bardağından", "yemek kaşığından",
    "tatlı kaşığından", "çay kaşığından", "su bardağı", "çay bardağı", "kahve fincanı", "yemek kaşığı", "tatlı kaşığı",
    "çay kaşığı", "kahve kaşığı", "orta boy", "büyük boy", "küçük boy", "oda sıcaklığında",
    "yeteri kadar", "isteğe göre", "isteğe bağlı", "göz kararı", "damak tadına göre",
    "tadına göre", "tada göre", "küp küp", "ince ince", "iri iri",
    "oda ısısında", "sıcağa yakın", "litreye yakın", "damak tadınıza", "damak zevkinize",
    "üzerini geçecek", "bıçak ucuyla", "bıçağın ucuyla", "çekirdeği çıkarılmış",
    "arzuya göre", "arzu eden",
]
DROP_WORDS = {
    # ölçü ve kap
    "bardak", "bardağı", "bardağından", "kaşık", "kaşığı", "kaşı", "fincan", "fincanı",
    "adet", "tane", "gr", "gram", "g", "kg", "kilo", "kilogram", "ml", "lt", "l", "litre",
    "cl", "paket", "paketi", "demet", "tutam", "avuç", "dilim", "diş", "baş", "kase",
    "kutu", "kavanoz", "şişe", "parça", "kalıp", "kare", "y", "t", "ç", "sb", "yk", "tk", "çk",
    # miktar
    "silme", "tepeleme", "dolusu", "dolu", "yarım", "çeyrek", "buçuk", "bir", "iki", "üç",
    "dört", "beş", "altı", "kadar", "biraz", "az", "fazla", "yeteri", "yeterince",
    "miktar", "miktarda", "boy", "orta", "büyük", "küçük", "ufak", "iri", "çimdik",
    "parmak", "eksik", "her", "poşet", "aldığı", "alabildiği", "alacak", "aldıkça",
    "hazırda", "içi", "rendesi", "rende", "dal", "dalı", "civarında", "civarı", "yaklaşık",
    # hazırlık ve sıcaklık
    "doğranmış", "kıyılmış", "rendelenmiş", "haşlanmış", "ezilmiş", "dövülmüş",
    "eritilmiş", "çekilmiş", "öğütülmüş", "süzülmüş", "ıslatılmış", "yıkanmış",
    "soyulmuş", "dilimlenmiş", "küp", "jülyen", "halka", "ince", "kalın", "kavrulmuş", "kurutulmuş",
    "sıcak", "ılık", "soğuk", "kaynar", "kaynamış", "oda", "sıcaklığında", "çırpılmış",
    # dolgu
    "ve", "ile", "için", "isteğe", "göre", "bağlı", "olarak", "ya", "da", "de", "veya",
    "yada", "ayrıca", "ekstra", "hazır", "ev", "yapımı", "üzeri", "üzerine", "servis",
    "süslemek", "taze", "sade",
    # veri incelemesinde bulunan dolgu kelimeleri ("yakın sıvı yağ", "1'er pul biber")
    "yakın", "birkaç", "kaç", "çok", "bol", "bolca", "birazcık", "şu", "er", "ar", "şer", "şar",
    "içine", "ayırdığımız", "ayırdığınız", "ayrılmış", "arzuya", "istediğiniz", "dilediğiniz",
    "tadınıza", "zevkinize", "damak", "mililitre", "mi", "top", "tablet", "pk", "fiske",
    "bağ", "sap", "ölçü", "olgun", "ucuyla", "kırılmış", "ufalanmış", "didiklenmiş",
    "sıkılmış", "yumuşamış", "rendelenmis", "ısısında", "yemeklik", "karışımı", "karışımları",
    "karışık", "file", "kalan", "geri", "kenara", "kontrollü", "ekleyin", "ekleyerek", "dışına",
    "olsun", "vs", "vb",
}

# Sık kullanılan tek parça malzemeler: "tuz karabiber pul biber" gibi virgülsüz
# yazılmış listeler bunlara bölünür
ATOMIC = {
    "tuz", "karabiber", "pul biber", "toz biber", "kimyon", "nane", "kekik", "sumak",
    "zerdeçal", "susam", "çörek otu", "sıvı yağ", "zeytinyağı", "tereyağı", "maydanoz",
    "dereotu", "isot", "yenibahar", "tarçın", "zencefil", "köri", "su",
}

COLORS = {"yeşil", "kırmızı", "sarı", "siyah", "beyaz", "mor", "turuncu"}

# Bu kelimelerden biri fazladan geçiyorsa ürün, malzemenin kendisi değildir:
# "tavuk" elinde varsa "tavuk suyu" eşleşmiş sayılmaz.
DERIVED = {
    "suyu", "salça", "sos", "ezme", "pekmez", "sirke", "aroması", "esansı", "çorbası",
    "bulyon", "reçel", "şurup", "likörü", "yağ", "nişasta", "cips", "püresi", "unu",
}
FRUITS_WITH_JUICE = {"limon", "portakal", "nar", "greyfurt", "mandalina", "elma"}

# "un" ile birleşince başka bir ürün olan kelimeler: "galeta un" ne "un" yerine
# kullanılabilir ne de "un" onun yerine
FLOUR_KINDS = {"galeta", "mısır", "pirinç", "nohut", "badem", "hindistan", "cevizi",
               "karabuğday", "kestane", "keçiboynuzu", "yulaf", "fındık", "patates"}

# Sadece birebir aynı yazıldığında eşleşen baharatlar ("biber" != "pul biber")
EXACT_ONLY = {"pul biber", "toz biber", "karabiber", "isot", "kırmızı biber salçası"}

# Neredeyse her evde bulunan, "eksik" sayılmayacak malzemeler
STAPLES = {
    "tuz", "karabiber", "pul biber", "toz biber", "kimyon", "nane", "kekik", "su",
    "sıvı yağ", "zeytinyağı", "yağ", "şeker", "toz şeker", "buz",
}

# Çoğu evde bulunan ama yine de "eksik" listesinde gösterilen malzemeler.
# Eksik malzeme cezasında tam malzeme yerine PANTRY_WEIGHT kadar sayılırlar.
PANTRY = {
    "soğan", "kuru soğan", "sarımsak", "limon suyu", "salça", "domates salça", "biber salça",
    "un", "tereyağı", "sirke", "maydanoz", "baharat", "defne yaprak", "nişasta",
    "kabartma tozu", "vanilya", "tarçın", "yumurta", "süt",
}
PANTRY_WEIGHT = 0.3

# Malzeme değil, açıklama cümlesi olan satırları yakalar
NOTE_PATTERN = re.compile(r"(abilirsiniz|ebilirsiniz|yabilirsiniz|kullan|tercih|yerine)")


def _normalize(s: str) -> str:
    s = tr_lower(html.unescape(s))
    for pattern, repl in ALIASES:
        s = re.sub(pattern, repl, s)
    return s


def _split_atomic(name: str) -> list[str] | None:
    """'tuz karabiber pul biber' -> ['tuz', 'karabiber', 'pul biber']; bölünemiyorsa None."""
    words, out, i = name.split(), [], 0
    while i < len(words):
        for n in (2, 1):
            piece = " ".join(words[i:i + n])
            if len(words[i:i + n]) == n and piece in ATOMIC:
                out.append(piece)
                i += n
                break
        else:
            return None
    return out if len(out) >= 2 else None


def _clean_part(s: str) -> str | None:
    if NON_FOOD.search(s):
        return None
    s = re.sub(rf"[\d{FRACTIONS}/.\-–%]+", " ", s)
    for phrase in UNIT_PHRASES:
        s = s.replace(phrase, " ")
    words = re.findall(r"[a-zçğıöşüâîû]+", s)
    # tek harfli kalıntılar ("i un", "p vanilya") ve dolgu kelimeleri atılır
    words = [STEMS.get(w, w) for w in words if w not in DROP_WORDS and len(w) > 1]
    if not words or len(words) > 4 or all(w in COLORS for w in words):
        return None   # sadece "yeşil" kaldıysa anlamsız
    result = " ".join(words)
    return result if len(result) >= 2 else None


def split_ingredient_line(text: str) -> list[str]:
    """Bir malzeme satırını çekirdek malzeme adlarına ayırır.

    "Tuz, pul biber, nane"  -> ["tuz", "pul biber", "nane"]
    Açıklama cümleleri ve "Hamuru için:" gibi başlıklar boş liste döner.
    """
    s = _normalize(text)
    s = re.sub(r"\([^)]*\)?", " ", s)                 # parantez içleri (kapanmamış olsa da)
    s = re.sub(r"(\d)\s*[,.]\s*(\d)", r"\1.\2", s)    # "2,5" ve "1. 5" sayıları
    if NOTE_PATTERN.search(s) or len(s.split()) > 12:
        return []
    if s.strip().endswith(":") or (re.search(r"\biçin\b", s) and not re.search(r"\d", s)):
        return []
    parts = re.split(r"[,;]|\bve\b|\s(?=\d)", s)
    out = []
    for part in parts:
        # Alternatiflerden malzeme adı içeren ilki: "tereyağı ya da margarin" -> tereyağı,
        # "haşlanmış ya da konserve bezelye" -> konserve bezelye ("haşlanmış" tek başına malzeme değil)
        alternatives = re.split(r"\b(?:veya|ya da|yada)\b", part)
        cleaned = next((c for c in map(_clean_part, alternatives) if c), None)
        if not cleaned:
            continue
        for name in _split_atomic(cleaned) or [cleaned]:
            if name not in out:
                out.append(name)
    return out


def clean_ingredient(text: str) -> str | None:
    """Tek bir malzeme adını sadeleştirir (kullanıcı girdisi için)."""
    parts = split_ingredient_line(text)
    return parts[0] if parts else None


# ---------------------------------------------------------------------------
# 3) Eşleştirme
# ---------------------------------------------------------------------------
def word_set(s: str) -> set[str]:
    return set(s.split())


def _extra_is_derived(base: set[str], extra: set[str]) -> bool:
    if base == {"un"} and extra & FLOUR_KINDS:
        return True
    derived = extra & DERIVED
    if not derived:
        return False
    # "limon" elinde varsa "limon suyu" kullanılabilir
    return not (derived == {"suyu"} and base & FRUITS_WITH_JUICE)


def tfidf_terms(names: list[str]) -> list[str]:
    """Malzeme listesinin TF-IDF terimleri: tek kelimeler ve aynı malzemenin içindeki ikililer.

    ["kuru fasulye", "soğan"] -> kuru, fasulye, "kuru fasulye", soğan. Yan yana duran iki ayrı malzemeden
    ("fasulye soğan") ikili üretilmez: anlamsızdır ve malzemelerin yazılış sırası skoru değiştirirdi."""
    terms = []
    for name in names:
        words = [w for w in name.split() if len(w) > 1]
        terms += words + [" ".join(pair) for pair in zip(words, words[1:])]
    return terms


def matches(user_ing: str, recipe_ing: str) -> bool:
    """'tavuk' ~ 'tavuk göğüs', 'soğan' ~ 'kuru soğan' gibi kelime alt kümesi eşleşmesi.

    Fazladan kelime bir türev ürünü gösteriyorsa eşleşme sayılmaz
    ('domates' ~ 'domates salça' değildir).
    """
    if user_ing == recipe_ing:
        return True
    if user_ing in EXACT_ONLY or recipe_ing in EXACT_ONLY:
        return False
    u, r = word_set(user_ing), word_set(recipe_ing)
    if not (u and r):
        return False
    if u <= r:
        return not _extra_is_derived(u, r - u)
    if r <= u:
        return not _extra_is_derived(r, u - r)
    return False


def is_staple(recipe_ing: str) -> bool:
    base = " ".join(w for w in recipe_ing.split() if w not in {"kuru", "kırmızı"})
    return recipe_ing in STAPLES or base in STAPLES or "tuz" in word_set(recipe_ing)


def is_pantry(recipe_ing: str) -> bool:
    """Evde genelde bulunan malzeme mi? ('kuru soğan', 'dış sarımsak', 'domates salça')"""
    return recipe_ing in PANTRY or any(matches(p, recipe_ing) for p in PANTRY)


# ---------------------------------------------------------------------------
# 4) Sözlük yedeği: Gemini'ye ulaşılamazsa kullanıcı metninden malzeme çıkarır.
#    Sözlük, veri setinde sık geçen malzeme adlarından otomatik oluşturulur.
# ---------------------------------------------------------------------------
MAX_PHRASE = 4   # sözlükte aranan en uzun malzeme adı (kelime)

# Kullanıcı cümlesindeki malzeme olmayan kelimeler: "Elimde ... var" -> "el" malzeme sanılmasın
# ("el", sözlüğe "ras el hanout" ve "el geniş erişte"den girer)
USER_FILLER = {
    "el", "elde", "elimde", "elimizde", "elinde", "ev", "evde", "evimde", "dolap", "dolapta",
    "dolabımda", "buzdolabı", "buzdolabında", "buzdolabımda", "mutfakta", "mutfağımda",
    "var", "yok", "sadece", "bir", "biraz", "ne", "yapabilirim", "yapayım", "pişirebilirim",
}
SUFFIXES = sorted([
    "ları", "leri", "lar", "ler", "lı", "li", "lu", "lü", "sı", "si", "su", "sü",
    "ım", "im", "um", "üm", "ımız", "imiz", "dan", "den", "tan", "ten", "da", "de",
    "ta", "te", "yı", "yi", "yu", "yü", "nı", "ni", "ı", "i", "u", "ü",
], key=len, reverse=True)


def _stem_candidates(token: str) -> list[str]:
    """Kelimenin kendisi ve eklerinden arındırılmış halleri; en fazla iki ek atılır
    ("domateslerim" -> "domatesler" -> "domates", "etini" -> "eti" -> "et")."""
    cands = [token, STEMS.get(token, token)]
    for _ in range(2):
        for c in list(cands):
            for suf in SUFFIXES:
                if c.endswith(suf) and len(c) - len(suf) >= 2 and c[: -len(suf)] not in cands:
                    cands.append(c[: -len(suf)])
    return cands


def dictionary_extract(text: str, vocab: set[str]) -> list[str]:
    """Serbest metinden, `vocab` içinde geçen malzemeleri bulur.

    Önce uzun ifadelere ("kuşbaşı kuzu et", "tavuk göğüs"), sonra tek kelimelere bakar;
    "soğanları", "tavuklu" gibi ekli kelimeler kökleriyle denenir.
    Çok kelimelik ifade virgülü aşmaz: "domates, salça" iki ayrı malzemedir, "domates salçası" değil.
    """
    found: list[str] = []
    for segment in re.split(r"[,;\n]", _normalize(text)):
        for hit in _extract_segment(re.findall(r"[a-zçğıöşüâîû]+", segment), vocab):
            if hit not in found:
                found.append(hit)
    return found


def _extract_segment(words: list[str], vocab: set[str]) -> list[str]:
    """Kelimeleri soldan tarar; her yerde önce en uzun ifadeyi ("kuşbaşı kuzu et"), sonra
    kısalarını dener. Böylece üç kelimelik malzeme "kuşbaşı kuzu" + "et" diye bölünmez."""
    found: list[str] = []
    i = 0
    while i < len(words):
        hit, size = None, 1
        for n in range(min(MAX_PHRASE, len(words) - i), 0, -1):
            hit = _phrase(words[i:i + n], vocab)
            if hit:
                size = n
                break
        i += size
        # tek başına "el" gibi dolgu kelimesi malzeme sayılmaz; "ras el hanout" ise sayılır
        if hit and hit not in found and hit not in USER_FILLER:
            found.append(hit)
    return found


def _phrase(words: list[str], vocab: set[str]) -> str | None:
    """Kelimelerin tamamı sözlükte bir malzeme mi? Ekli kelimeler köküyle denenir.
    Üç ve daha uzun ifadelerde yalnızca son kelime ek alır ("kuşbaşı kuzu etini")."""
    if len(words) <= 2:
        options = [_stem_candidates(w) for w in words]
    else:
        options = [[w, STEMS.get(w, w)] for w in words[:-1]] + [_stem_candidates(words[-1])]
    for combo in itertools.product(*options):
        name = " ".join(combo)
        if name in vocab:
            return name
    return None


