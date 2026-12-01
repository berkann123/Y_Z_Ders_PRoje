"""Kaggle veri setini temizler, örneklem alır ve arama indekslerini kurar.

Kullanım:
    python -m src.preprocess              # TF-IDF indeksi
    python -m src.preprocess --embeddings # + anlamsal (embedding) indeks
"""
import argparse
import ast
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from . import config
from .ingredients import clean_ingredient


def find_csv() -> Path:
    for path in sorted(config.RAW_DIR.rglob("*.csv")):
        cols = pd.read_csv(path, nrows=0).columns
        if {"Title", "Instructions", "Image_Name"} <= set(cols):
            return path
    raise SystemExit(f"{config.RAW_DIR} altında tarif CSV'si bulunamadı. Kaggle setini oraya çıkar.")


def find_image_dir() -> Path:
    best, best_count = None, 0
    for d in [config.RAW_DIR, *[p for p in config.RAW_DIR.rglob("*") if p.is_dir()]]:
        count = sum(1 for _ in d.glob("*.jpg"))
        if count > best_count:
            best, best_count = d, count
    if best is None:
        raise SystemExit(f"{config.RAW_DIR} altında .jpg görsel klasörü bulunamadı.")
    return best


def parse_list(value) -> list[str]:
    if isinstance(value, str) and value.startswith("["):
        try:
            return [str(x) for x in ast.literal_eval(value)]
        except (ValueError, SyntaxError):
            pass
    return []


def load_and_clean() -> pd.DataFrame:
    csv_path, img_dir = find_csv(), find_image_dir()
    print(f"CSV     : {csv_path}\nGörseller: {img_dir}")
    df = pd.read_csv(csv_path)
    print(f"Ham tarif sayısı: {len(df)}")

    df = df.dropna(subset=["Title", "Instructions", "Image_Name"])
    df["image_path"] = df["Image_Name"].map(lambda n: img_dir / f"{n}.jpg")
    df = df[df["image_path"].map(Path.exists)]
    print(f"Görseli olan     : {len(df)}")

    raw_col = "Cleaned_Ingredients" if "Cleaned_Ingredients" in df.columns else "Ingredients"
    df["ingredients"] = df[raw_col].map(parse_list)
    df["core"] = df["ingredients"].map(
        lambda items: list(dict.fromkeys(c for c in map(clean_ingredient, items) if c))
    )
    df = df[df["core"].map(len) >= 2]
    print(f"Malzemesi temiz  : {len(df)}")

    if len(df) > config.N_RECIPES:
        df = df.sample(config.N_RECIPES, random_state=42)

    out = pd.DataFrame({
        "id": df.index.astype(int),
        "title": df["Title"].str.strip(),
        "ingredients": df["ingredients"],
        "instructions": df["Instructions"].str.strip(),
        "core": df["core"],
        "image_path": df["image_path"].map(lambda p: str(p.relative_to(config.DATA_DIR))),
    }).reset_index(drop=True)
    out["ing_text"] = out["core"].map(" ".join)
    return out


def build_tfidf(df: pd.DataFrame) -> None:
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    matrix = vec.fit_transform(df["ing_text"])
    joblib.dump({"vectorizer": vec, "matrix": matrix}, config.TFIDF_PATH)
    print(f"TF-IDF: {matrix.shape[0]} tarif x {matrix.shape[1]} terim")


def embedding_text(title: str, core: list[str]) -> str:
    return f"{title}. Ingredients: {', '.join(core)}"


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
    df.to_pickle(config.RECIPES_PATH)
    print(f"Kaydedildi: {config.RECIPES_PATH} ({len(df)} tarif)")
    build_tfidf(df)
    if args.embeddings:
        build_embeddings(df)


if __name__ == "__main__":
    main()
