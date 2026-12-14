"""Proje genelindeki yollar ve ayarlar."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_DIR = Path(os.getenv("TARIF_DATA_DIR", ROOT / "data"))
RECIPES_DIR = DATA_DIR / "recipes"      # Kategori başına bir JSON dosyası (biçim: README.md orada)
PROCESSED_DIR = DATA_DIR / "processed"     # Ön işleme çıktıları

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
# Gemini embedding modeli (API üzerinden; anahtar gerekir). Karşılaştırma: reports/degerlendirme.md
GEMINI_EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-2").strip()
TOP_K = 5
# Gemini ile yeniden sıralamada Gemini'ye gönderilen aday sayısı (skoru en iyi olanlar)
RERANK_N = int(os.getenv("RERANK_N", "20"))


def gemini_emb_path(model: str) -> Path:
    """Gemini embedding indeksi: vektörler + gönderilen metinler (değişmeyen tarifler yeniden gönderilmez)."""
    return PROCESSED_DIR / f"emb_{model}.npz"
