"""Türkçe tarif veri setini indirir, temizler ve arama indekslerini kurar.

Kullanım:
    python -m src.preprocess              # veri + TF-IDF indeksi
    python -m src.preprocess --embeddings # + anlamsal (embedding) indeks
"""
import argparse
import html
import json
import re
import unicodedata
import urllib.request
from collections import Counter

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from . import config
from .ingredients import split_ingredient_line, tr_lower

# ---------------------------------------------------------------------------
# Kategori grupları: veri setindeki ~275 kategori 13 ana gruba toplanır.
# Sıra önemlidir: ilk eşleşen grup kazanır ("Şerbetli Tatlı" -> Tatlı, İçecek değil).
# Önce kategori adına, eşleşmezse tarif başlığına bakılır.
# ---------------------------------------------------------------------------
GROUPS: list[tuple[str, list[str]]] = [
    ("Çorba", ["çorba"]),
    ("Kek & Kurabiye", ["kek(?!ik)", "kurabiye", "muffin", "brownie"]),
    ("Tatlı", ["tatlı", "pasta", "cheesecake", "helva", "lokum", "muhallebi", "dondurma",
               "tart(?!ar)", "çikolata", "donut", "pelte", "irmik", "sütlaç", "baklava", "puding",
               "revani", "kazandibi", "tiramisu", "trileçe", "şerbetli"]),
    ("Tavuk", ["tavuk", "hindi"]),
    ("Balık & Deniz Ürünleri", ["balık", "deniz", "ton balık", "hamsi", "somon", "levrek",
                                "karides", "midye", "çipura", "palamut"]),
    ("Et Yemekleri", ["kırmızı et", r"et\b", "etli", "kebap", "köfte", "kıyma", "sakatat", "kavurma",
                      "kuzu", "dana", "ciğer", "hamburger", "biftek", "pirzola"]),
    ("Hamur İşi", ["börek", "poğaça", "hamur işi", "pide", "pizza", "ekmek", "çörek", "mantı",
                   "kiş(?!n)", "pişi", "yufka", "milföy", "tost", "sandviç", "dürüm", "krep",
                   "pankek", "gözleme", "lahmacun", "simit", "açma"]),
    ("Pilav & Makarna", ["pilav", "makarna", "erişte", "risotto", "spagetti", "lazanya"]),
    ("Bakliyat", ["bakliyat", "nohut", "kuru fasulye", "mercimek", "barbunya", "bakla"]),
    ("Sebze & Zeytinyağlı", ["sebze", "zeytinyağlı", "dolma", "sarma", "patlıcan", "bamya",
                             "enginar", "lahana", "kereviz", "karnabahar", "taze fasulye",
                             "mantar", "patates", "semizot", "ıspanak", "pırasa", "kabak",
                             "türlü", "musakka", "karnıyarık", "mücver"]),
    ("Salata & Meze", ["salata", "meze", "kanepe", "cacık", "tarator", "humus", "ezme",
                       "atıştırmalık", "aperatif", "turşu"]),
    ("Kahvaltılık", ["kahvaltı", "yumurta", "omlet", "menemen", "reçel"]),
    ("İçecek", ["içecek", "bitki çay", "komposto", "hoşaf", "limonata", "smoothie", "kahve",
                "ayran", "şerbet", "milkshake"]),
]
OTHER = "Diğer"
# Bebek maması, kalori listeleri gibi genel kullanıcıya uygun olmayan kategoriler
EXCLUDED_CATEGORY = re.compile(r"bebek|yazarlar|nasıl saklanır|kalori|takviye|zayıflama")


# Anahtar kelimeler kelime başında aranır: "kek" -> "Kekli" evet, "sKEK" hayır
_GROUP_PATTERNS = [(g, re.compile(r"(?<![a-zçğıöşü])(" + "|".join(ks) + ")")) for g, ks in GROUPS]


def assign_group(category: str, title: str) -> str:
    for text in (tr_lower(category or ""), tr_lower(title or "")):
        for group, pattern in _GROUP_PATTERNS:
            if pattern.search(text):
                return group
    return OTHER


def parse_minutes(value) -> float:
    """'PT1H30M' -> 90.0; okunamazsa NaN."""
    if not isinstance(value, str):
        return np.nan
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?", value.strip())
    if not m or not any(m.groups()):
        return np.nan
    return int(m.group(1) or 0) * 60 + int(m.group(2) or 0)


def parse_servings(value) -> float:
    m = re.search(r"\d+", str(value)) if value is not None else None
    n = int(m.group()) if m else 0
    return float(n) if 1 <= n <= 30 else np.nan


def clean_text(s) -> str:
    # Veri setinde bazı Türkçe harfler ayrışık (NFD) saklanmış: "ğ" = "g" + ayrı işaret.
    # Birleştirilmezse kelimeler bölünür ("bardag ı", "kas ar").
    s = unicodedata.normalize("NFC", html.unescape(str(s)))
    s = re.sub(r"\s+", " ", s).strip()
    # Bazı tariflerde tereyağı yerine marka adı geçiyor ("Teremyağlı Pilav")
    return re.sub(r"Teremyağ", "Tereyağ", re.sub(r"teremyağ", "tereyağ", s))


def download_if_missing() -> None:
    if config.RAW_PATH.exists():
        return
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Veri seti indiriliyor ({config.DATASET_REPO}, ~290 MB)...")
    tmp = config.RAW_PATH.with_suffix(".part")
    urllib.request.urlretrieve(config.DATASET_URL, tmp)
    tmp.replace(config.RAW_PATH)


def load_and_clean() -> pd.DataFrame:
    download_if_missing()
    df = pd.read_parquet(config.RAW_PATH, columns=[
        "title", "description", "ingredients", "instructions", "category",
        "servings", "prep_time", "cook_time", "total_time"])
    print(f"Ham tarif sayısı      : {len(df):,}")

    df = df[df["title"].notna() & df["ingredients"].notna() & df["instructions"].notna()].copy()
    df["category"] = df["category"].fillna("").map(clean_text)
    df = df[~df["category"].map(tr_lower).str.contains(EXCLUDED_CATEGORY)]

    df["title"] = df["title"].map(clean_text)
    df["ingredients"] = df["ingredients"].map(lambda xs: [clean_text(x) for x in xs if str(x).strip()])
    df["steps"] = df["instructions"].map(lambda xs: [clean_text(x) for x in xs if str(x).strip()])
    df["core"] = df["ingredients"].map(
        lambda lines: list(dict.fromkeys(c for line in lines for c in split_ingredient_line(line))))
    df = df[(df["core"].map(len) >= 2) & (df["steps"].map(len) >= 1)]
    print(f"Malzemesi/adımı temiz : {len(df):,}")

    # Aynı başlıklı tariflerden en eksiksiz olanı tut
    df["prep_min"] = df["prep_time"].map(parse_minutes)
    df["cook_min"] = df["cook_time"].map(parse_minutes)
    total = df["total_time"].map(parse_minutes)
    df["total_min"] = total.fillna(df["prep_min"].fillna(0) + df["cook_min"].fillna(0)).replace(0, np.nan)
    df["servings_n"] = df["servings"].map(parse_servings)
    df["completeness"] = (df["total_min"].notna().astype(int) + df["servings_n"].notna().astype(int)
                          + df["category"].ne("").astype(int) + df["core"].map(len).clip(upper=15) / 15)
    df["title_key"] = df["title"].map(lambda t: re.sub(r"[^a-zçğıöşü0-9]", "", tr_lower(t)))
    df = df.sort_values("completeness", ascending=False).drop_duplicates("title_key")
    print(f"Tekrarlar atıldıktan  : {len(df):,}")

    if len(df) > config.N_RECIPES:
        df = df.sample(config.N_RECIPES, random_state=42)

    df["group"] = [assign_group(c, t) for c, t in zip(df["category"], df["title"])]
    out = pd.DataFrame({
        "id": np.arange(len(df)),
        "title": df["title"].values,
        "category": df["category"].values,
        "group": df["group"].values,
        "ingredients": df["ingredients"].values,
        "steps": df["steps"].values,
        "core": df["core"].values,
        "total_min": df["total_min"].values,
        "servings": df["servings_n"].values,
    })
    out["ing_text"] = out["core"].map(" ".join)
    return out


def build_vocab(df: pd.DataFrame, min_count: int = 15) -> None:
    """Sözlük yedeği için veri setinde sık geçen malzeme adları."""
    counts = Counter(c for core in df["core"] for c in core)
    vocab = sorted(c for c, n in counts.items() if n >= min_count)
    config.VOCAB_PATH.write_text(json.dumps(vocab, ensure_ascii=False), encoding="utf-8")
    print(f"Sözlük: {len(vocab)} malzeme adı")


def build_tfidf(df: pd.DataFrame) -> None:
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    matrix = vec.fit_transform(df["ing_text"])
    joblib.dump({"vectorizer": vec, "matrix": matrix}, config.TFIDF_PATH)
    print(f"TF-IDF: {matrix.shape[0]} tarif x {matrix.shape[1]} terim")


def embedding_text(title: str, core: list[str]) -> str:
    prefix = f"{title}. " if title else ""
    return f"{prefix}Malzemeler: {', '.join(core)}"


def build_embeddings(df: pd.DataFrame) -> None:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(config.EMBED_MODEL)
    texts = [embedding_text(t, c) for t, c in zip(df["title"], df["core"])]
    emb = model.encode(texts, batch_size=64, show_progress_bar=True, normalize_embeddings=True)
    np.save(config.EMB_PATH, emb.astype(np.float32))
    print(f"Embedding: {emb.shape}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--embeddings", action="store_true", help="anlamsal indeksi de kur")
    args = parser.parse_args()

    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = load_and_clean()
    print("Grup dağılımı:\n" + df["group"].value_counts().to_string())
    df.to_pickle(config.RECIPES_PATH)
    print(f"Kaydedildi: {config.RECIPES_PATH} ({len(df):,} tarif)")
    build_vocab(df)
    build_tfidf(df)
    if args.embeddings:
        build_embeddings(df)
    elif config.EMB_PATH.exists():
        config.EMB_PATH.unlink()  # eski veriye ait indeks kalmasın
        print("Eski embedding indeksi silindi; --embeddings ile yeniden kurun.")


if __name__ == "__main__":
    main()
