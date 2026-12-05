"""Tarif dosyalarını okur, doğrular ve arama indekslerini kurar.

Tarifler `data/recipes/<kategori kodu>.json` dosyalarındadır (biçim: data/recipes/README.md).

Kullanım:
    python -m src.preprocess              # tarifler + TF-IDF indeksi
    python -m src.preprocess --embeddings # + yerel anlamsal indeks (MiniLM)
    python -m src.preprocess --gemini     # + Gemini embedding indeksi (anahtar gerekir)
    python -m src.preprocess --embeddings --gemini gemini-embedding-001 gemini-embedding-2

Gemini indeksi önceki çalıştırmada gönderilen tarifleri saklar; yalnızca yeni ya da
değişen tarifler gönderilir. Ücretsiz kotada dakikada 100 tarif gönderilebildiği için
ilk kurulum ~7 dakika sürer.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from . import config
from .categories import CATEGORIES
from .ingredients import COLORS, split_ingredient_line, tr_lower

PROCESSED_FILES = (config.RECIPES_PATH, config.TFIDF_PATH, config.EMB_PATH, config.VOCAB_PATH)


class RecipeError(ValueError):
    pass


def clean_text(s) -> str:
    s = unicodedata.normalize("NFC", str(s))
    return re.sub(r"\s+", " ", s).strip()


def _optional(line: str) -> bool:
    """Aramada sayılmayan satır: isteğe bağlı malzemeler ve tarifin kendi içinde elde edilenler
    ("2 su bardağı et suyu (etlerin haşlama suyu)")."""
    line = tr_lower(line)
    return "isteğe bağlı" in line or "haşlama suyu" in line


def _positive_int(value, field: str, where: str) -> float:
    if value in (None, ""):
        return np.nan
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise RecipeError(f"{where}: '{field}' pozitif bir sayı olmalı (şu an: {value!r})")
    return float(value)


def _text_list(value, field: str, where: str) -> list[str]:
    if not isinstance(value, list):
        raise RecipeError(f"{where}: '{field}' bir liste olmalı")
    return [clean_text(x) for x in value if str(x).strip()]


def load_recipes() -> tuple[pd.DataFrame, list[str]]:
    """Tüm kategori dosyalarını okur. Dönüş: (tarifler, uyarılar).
    Biçim hatası varsa RecipeError fırlatır; hiçbir şey yarım kurulmaz."""
    rows, warnings = [], []
    seen_ids: set[str] = set()
    seen_titles: dict[str, str] = {}
    for cat in CATEGORIES:
        path = config.RECIPES_DIR / f"{cat.code}.json"
        if not path.exists():
            continue
        try:
            items = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise RecipeError(f"{path.name}: geçerli bir JSON değil ({e})") from e
        if not isinstance(items, list):
            raise RecipeError(f"{path.name}: dosya bir liste ([...]) olmalı")
        for n, item in enumerate(items, 1):
            where = f"{path.name} #{n}"
            if not isinstance(item, dict):
                raise RecipeError(f"{where}: tarif bir nesne ({{...}}) olmalı")
            rid = str(item.get("id", "")).strip()
            where = f"{path.name} #{n} ({rid or 'kimliksiz'})"
            if not re.fullmatch(rf"{cat.code}-\d{{3}}", rid):
                raise RecipeError(f"{where}: kimlik '{cat.code}-001' biçiminde olmalı")
            if rid in seen_ids:
                raise RecipeError(f"{where}: bu kimlik daha önce kullanılmış")
            seen_ids.add(rid)
            title = clean_text(item.get("baslik", ""))
            if not title:
                raise RecipeError(f"{where}: 'baslik' boş")
            ingredients = _text_list(item.get("malzemeler"), "malzemeler", where)
            steps = _text_list(item.get("yapilis"), "yapilis", where)
            if not ingredients or not steps:
                raise RecipeError(f"{where}: 'malzemeler' ve 'yapilis' boş olamaz")
            # "isteğe bağlı" malzemeler kartta görünür ama aramada sayılmaz (eksik diye gösterilmez)
            core = list(dict.fromkeys(c for line in ingredients if not _optional(line)
                                      for c in split_ingredient_line(line)))
            if len(core) < 2:
                warnings.append(f"{where}: malzemelerden yalnızca {core} ayıklanabildi")
            key = re.sub(r"[^a-zçğıöşü0-9]", "", tr_lower(title))
            if key in seen_titles:
                warnings.append(f"{where}: '{title}' başlığı {seen_titles[key]} ile aynı")
            seen_titles[key] = rid
            rows.append({
                "id": rid,
                "title": title,
                "group": cat.name,
                "ingredients": ingredients,
                "steps": steps,
                "core": core,
                "total_min": _positive_int(item.get("sure_dk"), "sure_dk", where),
                "servings": _positive_int(item.get("porsiyon"), "porsiyon", where),
                "tags": _text_list(item.get("etiketler", []), "etiketler", where),
                "note": clean_text(item.get("not") or ""),
            })
    df = pd.DataFrame(rows, columns=["id", "title", "group", "ingredients", "steps", "core",
                                     "total_min", "servings", "tags", "note"])
    df["ing_text"] = df["core"].map(" ".join)
    return df, warnings


# Birleşik adlarda tek başına malzeme olmayan nitelik kelimeleri ("kuru soğan", "yeşil biber")
MODIFIERS = COLORS | {"kuru", "taze", "toz", "sıvı", "sivri", "dolmalık", "bostan", "çarliston",
                      "közlenmiş", "haşlanmış", "rendelenmiş", "dondurulmuş", "konserve",
                      "yağlı", "yağsız", "iri", "ince", "küçük", "büyük", "orta"}


def build_vocab(df: pd.DataFrame) -> None:
    """Sözlük yedeği: tariflerde geçen malzeme adları ve birleşik adların içindeki malzeme
    kelimeleri. Böylece tariflerde yalnızca "bostan patlıcan" geçse de kullanıcının yazdığı
    "patlıcan", yalnızca "tavuk göğüs" geçse de "tavuk" tanınır."""
    names = {c for core in df["core"] for c in core}
    words = {w for n in names if " " in n for w in n.split() if w not in MODIFIERS and len(w) > 1}
    vocab = sorted(names | words)
    config.VOCAB_PATH.write_text(json.dumps(vocab, ensure_ascii=False), encoding="utf-8")
    print(f"Sözlük: {len(vocab)} malzeme adı")


def build_tfidf(df: pd.DataFrame) -> None:
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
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


def gemini_inputs(df: pd.DataFrame, model: str) -> list[str]:
    """Her tarif için Gemini'ye gönderilen metin (indeksin güncel olup olmadığı da bununla anlaşılır)."""
    from .llm import embed_input
    return [embed_input(model, embedding_text("", c), "document", t)
            for t, c in zip(df["title"], df["core"])]


def build_gemini_embeddings(df: pd.DataFrame, model: str) -> None:
    from .llm import embed

    path = config.gemini_emb_path(model)
    texts = gemini_inputs(df, model)
    cache: dict[str, np.ndarray] = {}
    if path.exists():   # önceki çalıştırmada gönderilen tarifler yeniden gönderilmez
        old = np.load(path)
        if str(old["model"]) == model:
            cache = dict(zip(old["texts"].tolist(), old["emb"]))
    todo = [t for t in dict.fromkeys(texts) if t not in cache]
    print(f"Gemini embedding ({model}): {len(todo)} tarif gönderilecek, "
          f"{len(texts) - len(todo)} önceki indeksten")
    if todo:
        cache.update(zip(todo, embed(todo, "document", model, patient=True, log=print)))
    emb = np.stack([cache[t] for t in texts]).astype(np.float32)
    np.savez(path, emb=emb, texts=np.array(texts), model=np.array(model))
    print(f"Gemini embedding ({model}): {emb.shape}")


def print_progress(df: pd.DataFrame) -> None:
    counts = Counter(df["group"])
    print(f"\n{'Kategori':28s} {'Tarif':>6s} {'Hedef':>6s}")
    for cat in CATEGORIES:
        print(f"{cat.emoji} {cat.name:26s} {counts.get(cat.name, 0):6d} {cat.target:6d}")
    print(f"{'Toplam':28s} {len(df):6d} {sum(c.target for c in CATEGORIES):6d}\n")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--embeddings", action="store_true", help="yerel anlamsal indeksi (MiniLM) de kur")
    parser.add_argument("--gemini", nargs="*", metavar="MODEL",
                        help=f"Gemini embedding indeksini de kur (model verilmezse {config.GEMINI_EMBED_MODEL})")
    args = parser.parse_args()
    gemini_models = None if args.gemini is None else (args.gemini or [config.GEMINI_EMBED_MODEL])
    if gemini_models:
        from .llm import available
        if not available():
            sys.exit("Gemini indeksi için .env dosyasında GEMINI_API_KEY olmalı. Hiçbir şey değiştirilmedi.")

    try:
        df, warnings = load_recipes()
    except RecipeError as e:
        sys.exit(f"Hata: {e}\nHiçbir şey değiştirilmedi.")
    for w in warnings:
        print(f"Uyarı: {w}")
    print_progress(df)

    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for path in PROCESSED_FILES:   # eski veriye ait indeks kalmasın
        path.unlink(missing_ok=True)
    if df.empty:
        print(f"Henüz tarif yok ({config.RECIPES_DIR}). Tarif eklendikçe bu komutu tekrar çalıştırın.")
        return
    df.to_pickle(config.RECIPES_PATH)
    print(f"Kaydedildi: {config.RECIPES_PATH} ({len(df)} tarif)")
    build_vocab(df)
    build_tfidf(df)
    if args.embeddings:
        build_embeddings(df)
    else:
        print("Not: yerel embedding indeksi kurulmadı; arayüzde yalnızca TF-IDF ve Gemini görünür "
              "(kurmak için --embeddings).")
    for model in gemini_models or []:
        build_gemini_embeddings(df, model)
    # Gemini indeksleri silinmez (yeniden kurmak kota harcar); tarifler değiştiyse eskir
    for path in sorted(config.PROCESSED_DIR.glob("emb_*.npz")):
        model = path.stem.removeprefix("emb_")
        if model not in (gemini_models or []) and np.load(path)["texts"].tolist() != gemini_inputs(df, model):
            print(f"Not: {model} indeksi eski tariflere ait, arayüzde gösterilmeyecek. Güncellemek için "
                  f"--gemini {model} (yalnızca yeni ya da değişen tarifler gönderilir).")


if __name__ == "__main__":
    main()
