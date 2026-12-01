"""Malzeme metinlerini temizleme, Türkçe sözlük yedeği ve eşleştirme kuralları."""
import re

# ---------------------------------------------------------------------------
# 1) İngilizce tarif malzemelerini sadeleştirme
#    "2 Tbsp. extra-virgin olive oil, divided" -> "olive oil"
# ---------------------------------------------------------------------------
UNITS = {
    "cup", "cups", "tbsp", "tablespoon", "tablespoons", "tsp", "teaspoon", "teaspoons",
    "oz", "ounce", "ounces", "lb", "lbs", "pound", "pounds", "g", "gram", "grams", "kg",
    "ml", "l", "liter", "liters", "quart", "quarts", "pint", "pints", "gallon", "inch",
    "inches", "clove", "cloves", "can", "cans", "jar", "package", "packages", "pkg",
    "bunch", "bunches", "sprig", "sprigs", "pinch", "dash", "stick", "sticks", "slice",
    "slices", "piece", "pieces", "head", "heads", "stalk", "stalks", "handful", "bag",
    "box", "bottle", "container", "envelope", "qt", "pt", "c", "t", "x",
}
DESCRIPTORS = {
    "large", "small", "medium", "fresh", "freshly", "dried", "chopped", "finely", "coarsely",
    "roughly", "thinly", "thickly", "sliced", "diced", "minced", "grated", "shredded",
    "crushed", "ground", "peeled", "seeded", "trimmed", "halved", "quartered", "cubed",
    "divided", "packed", "softened", "melted", "cold", "warm", "hot", "room", "temperature",
    "optional", "plus", "more", "extra", "virgin", "boneless", "skinless", "whole", "raw",
    "cooked", "uncooked", "unsalted", "salted", "toasted", "roasted", "lightly", "very",
    "thin", "thick", "about", "into", "for", "serving", "garnish", "taste", "to", "and",
    "or", "of", "the", "a", "an", "with", "without", "such", "as", "each", "cut", "torn",
    "rinsed", "drained", "patted", "dry", "at", "in", "on", "inch-thick", "store-bought",
    "good", "quality", "best", "preferably", "if", "needed", "kosher", "flaky", "coarse",
    "fine", "pure", "organic", "frozen", "thawed", "ripe", "firm", "tender", "leaves",
    "leaf", "zest", "juice", "juiced", "zested", "few", "some", "other", "your", "favorite",
    "beaten", "additional", "packaged", "real", "flat", "lukewarm", "chilled", "large",
    "freshly", "squeezed", "scrubbed", "pitted", "stemmed", "cored", "sifted", "level",
}
COLORS = {"red", "green", "yellow", "white", "black", "orange", "purple", "golden", "brown"}
FRACTIONS = "¼½¾⅓⅔⅛⅜⅝⅞⅕⅖⅗⅘⅙⅚"

# Malzemenin kendisi değil, ondan yapılan bir ürün olduğunu gösteren kelimeler.
# "chicken" kullanıcıda varsa "chicken broth" eşleşmiş sayılmamalı.
DERIVED = {
    "broth", "stock", "bouillon", "powder", "sauce", "paste", "extract", "soup",
    "seasoning", "vinegar", "ketchup", "cube", "liqueur", "syrup", "jam", "flake",
}

# Neredeyse her mutfakta bulunan, "eksik" sayılmayacak malzemeler
STAPLES = {
    "pepper", "water", "oil", "sugar", "ice", "cooking spray", "canola", "grapeseed",
    "nonstick vegetable oil spray", "granulated sugar", "peppercorn", "black peppercorn",
}


def singularize(word: str) -> str:
    if len(word) <= 3 or word.endswith(("ss", "us", "is")):
        return word
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith("oes"):
        return word[:-2]
    if word.endswith("s"):
        return word[:-1]
    return word


def clean_ingredient(text: str) -> str | None:
    """Ham malzeme satırını çekirdek malzeme adına indirger."""
    s = text.lower()
    s = re.sub(r"\([^)]*\)", " ", s)          # parantez içleri
    s = s.split(",")[0]                        # virgülden sonrası genelde açıklama
    s = re.split(r"\bor\b", s)[0]             # "butter or margarine" -> "butter"
    # "ground beef" kıymadır; "ground" kelimesi aşağıda silineceği için korunur
    s = re.sub(r"\bground (beef|pork|lamb|turkey|chicken|meat|veal)\b", r"mince \1", s)
    s = re.sub(rf"[\d{FRACTIONS}/.\-–]+", " ", s)
    words = [w for w in re.findall(r"[a-zà-ÿ]+", s) if w not in UNITS and w not in DESCRIPTORS]
    words = [singularize(w) for w in words]
    if all(w in COLORS for w in words):   # sadece "red" kaldıysa anlamsız
        return None
    result = " ".join(words).strip()
    return result or None


def word_set(s: str) -> set[str]:
    return set(s.split())


def matches(user_ing: str, recipe_ing: str) -> bool:
    """'chicken' ~ 'chicken breast' gibi kelime alt kümesi eşleşmesi (iki yönlü).

    Fazladan kelime bir türev ürünü gösteriyorsa eşleşme sayılmaz:
    'chicken' ~ 'chicken broth' değildir.
    """
    u, r = word_set(user_ing), word_set(recipe_ing)
    if not (u and r):
        return False
    if u <= r:
        return not ((r - u) & DERIVED)
    if r <= u:
        return not ((u - r) & DERIVED)
    return False


def is_staple(recipe_ing: str) -> bool:
    words = word_set(recipe_ing)
    return (
        recipe_ing in STAPLES
        or "salt" in words
        or recipe_ing.endswith(" oil")
        or recipe_ing in {"black pepper", "white pepper", "ground pepper"}
    )


# ---------------------------------------------------------------------------
# 2) Türkçe -> İngilizce sözlük (LLM'e ulaşılamadığında yedek)
# ---------------------------------------------------------------------------
TR_EN = {
    "tavuk göğsü": "chicken breast", "tavuk but": "chicken thigh", "dana eti": "beef",
    "kuzu eti": "lamb", "zeytin yağı": "olive oil", "zeytinyağı": "olive oil",
    "tereyağı": "butter", "sıvı yağ": "vegetable oil", "toz şeker": "sugar",
    "krem peynir": "cream cheese", "beyaz peynir": "feta", "kaşar": "cheddar",
    "pul biber": "red pepper flakes", "karabiber": "black pepper", "salça": "tomato paste",
    "soğan": "onion", "sarımsak": "garlic", "tavuk": "chicken", "biber": "bell pepper",
    "domates": "tomato", "patates": "potato", "havuç": "carrot", "kıyma": "ground beef",
    "et": "beef", "yumurta": "egg", "süt": "milk", "peynir": "cheese", "yoğurt": "yogurt",
    "un": "flour", "pirinç": "rice", "makarna": "pasta", "mantar": "mushroom",
    "ıspanak": "spinach", "patlıcan": "eggplant", "kabak": "zucchini", "limon": "lemon",
    "maydanoz": "parsley", "nane": "mint", "fasulye": "bean", "nohut": "chickpea",
    "mercimek": "lentil", "balık": "fish", "somon": "salmon", "karides": "shrimp",
    "salatalık": "cucumber", "marul": "lettuce", "elma": "apple", "muz": "banana",
    "çilek": "strawberry", "şeker": "sugar", "bal": "honey", "krema": "cream",
    "mısır": "corn", "bezelye": "pea", "brokoli": "broccoli", "karnabahar": "cauliflower",
    "lahana": "cabbage", "hindi": "turkey", "kuzu": "lamb", "sucuk": "sausage",
    "ceviz": "walnut", "badem": "almond", "çikolata": "chocolate", "fıstık": "peanut",
    "portakal": "orange", "avokado": "avocado", "zencefil": "ginger", "fesleğen": "basil",
    "kekik": "thyme", "dereotu": "dill", "pırasa": "leek", "kereviz": "celery",
    "turp": "radish", "bulgur": "bulgur", "kinoa": "quinoa", "tuz": "salt",
    "pastırma": "pastrami", "sosis": "sausage", "jambon": "ham", "hamsi": "anchovy",
    "ton balığı": "tuna", "kişniş": "cilantro", "tarçın": "cinnamon", "kimyon": "cumin",
    "zeytin": "olive", "armut": "pear", "şeftali": "peach", "kayısı": "apricot",
    "üzüm": "grape", "kiraz": "cherry", "ananas": "pineapple", "hindistan cevizi": "coconut",
    "vanilya": "vanilla", "kakao": "cocoa", "ekmek": "bread", "tortilla": "tortilla",
}


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def dictionary_extract(text: str) -> tuple[list[str], list[str]]:
    """Türkçe serbest metinden sözlükle malzeme çıkarır.

    Türkçe ekler için basit bir kök kuralı kullanır: kelime sözlükteki bir
    anahtarla başlıyorsa ("soğanı", "tavuklu") o anahtara eşlenir.
    """
    words = re.findall(r"[a-zçğıöşü]+", tr_lower(text))
    found_tr, found_en = [], []
    i = 0
    while i < len(words):
        hit = None
        # Önce iki kelimelik ifadeler ("tavuk göğsü", "pul biber")
        if i + 1 < len(words):
            hit = _lookup(words[i] + " " + words[i + 1], multi_word=True)
            if hit:
                i += 2
        if not hit:
            hit = _lookup(words[i], multi_word=False)
            i += 1
        if hit and hit[0] not in found_tr:
            found_tr.append(hit[0])
            found_en.append(hit[1])
    return found_tr, found_en


def _lookup(token: str, multi_word: bool) -> tuple[str, str] | None:
    keys = [k for k in TR_EN if (" " in k) == multi_word]
    if token in keys:
        return token, TR_EN[token]
    # Kök eşleşmesi: en uzun anahtarı tercih et; çok kısa anahtarlarda yapma
    candidates = [k for k in keys if len(k) >= 4 and token.startswith(k)]
    if candidates:
        k = max(candidates, key=len)
        return k, TR_EN[k]
    return None
