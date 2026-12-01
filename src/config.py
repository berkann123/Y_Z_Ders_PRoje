"""Proje genelindeki yollar ve ayarlar."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_DIR = Path(os.getenv("TARIF_DATA_DIR", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"              # Kaggle veri seti buraya çıkarılır
PROCESSED_DIR = DATA_DIR / "processed"  # Ön işleme çıktıları
CACHE_DIR = DATA_DIR / "cache"          # Türkçe çeviri önbelleği

RECIPES_PATH = PROCESSED_DIR / "recipes.pkl"
TFIDF_PATH = PROCESSED_DIR / "tfidf.joblib"
EMB_PATH = PROCESSED_DIR / "embeddings.npy"
TRANSLATION_CACHE = CACHE_DIR / "translations.json"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
# Ana model yoğunluk/hız sınırı hatası verirse sırayla denenecek yedekler
GEMINI_FALLBACKS = [m.strip() for m in os.getenv(
    "GEMINI_FALLBACKS", "gemini-3.1-flash-lite,gemini-3.5-flash").split(",") if m.strip()]
# Modelin "düşünme" seviyesi. Çeviri gibi basit işlerde "low" hem hızlı hem yeterli.
GEMINI_THINKING = os.getenv("GEMINI_THINKING", "low").strip()
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
N_RECIPES = int(os.getenv("N_RECIPES", "10000"))
TOP_K = 5
