"""Proje genelindeki yollar ve ayarlar."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_DIR = Path(os.getenv("TARIF_DATA_DIR", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw" / "turkish"     # Hugging Face veri seti buraya indirilir
PROCESSED_DIR = DATA_DIR / "processed"     # Ön işleme çıktıları

DATASET_REPO = "mmkocak/turkish-recipes-175K"
DATASET_URL = ("https://huggingface.co/datasets/mmkocak/turkish-recipes-175K/resolve/"
               "refs%2Fconvert%2Fparquet/default/train/0000.parquet")
RAW_PATH = RAW_DIR / "turkish-recipes-175K-train.parquet"

RECIPES_PATH = PROCESSED_DIR / "recipes.pkl"
TFIDF_PATH = PROCESSED_DIR / "tfidf.joblib"
EMB_PATH = PROCESSED_DIR / "embeddings.npy"
VOCAB_PATH = PROCESSED_DIR / "vocab.json"   # sözlük yedeği için malzeme adları

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
# Ana model yoğunluk/hız sınırı hatası verirse sırayla denenecek yedekler
GEMINI_FALLBACKS = [m.strip() for m in os.getenv(
    "GEMINI_FALLBACKS", "gemini-3.1-flash-lite,gemini-3.5-flash").split(",") if m.strip()]
# Modelin "düşünme" seviyesi. Malzeme ayıklama gibi basit işlerde "low" hem hızlı hem yeterli.
GEMINI_THINKING = os.getenv("GEMINI_THINKING", "low").strip()

# Türkçe dahil 50+ dili anlayan, yerel ve ücretsiz embedding modeli
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
N_RECIPES = int(os.getenv("N_RECIPES", "20000"))
TOP_K = 5
