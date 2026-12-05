"""Demo sorgularını çalıştırıp ilk sonuçları yazdırır (doğruluk kontrolü ve sunum provası).

Gemini kotası harcamaz: malzemeler yerleşik sözlükle ayıklanır, arama TF-IDF ile yapılır.

Kullanım:
    python -m src.check                              # varsayılan demo sorguları
    python -m src.check "kıyma, patlıcan" "mercimek, soğan"
"""
import sys

from . import config
from .ingredients import dictionary_extract
from .llm import _vocab
from .recommender import Recommender

DEMO_QUERIES = [
    "kıyma, patlıcan, domates, soğan",
    "kırmızı mercimek, soğan, havuç",
    "yumurta, domates, yeşil biber",
    "tavuk göğsü, mantar, krema",
    "un, yumurta, süt, şeker",
    "pirinç, tereyağı, şehriye",
    "nohut, soğan, salça",
    "yoğurt, salatalık, sarımsak",
]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    queries = sys.argv[1:] or DEMO_QUERIES
    rec = Recommender()
    for q in queries:
        items = dictionary_extract(q, _vocab())
        print(f"\n▶ {q}   (sorgu: {', '.join(items) or '—'})")
        for i, r in enumerate(rec.search(items, method="tfidf", top_k=config.TOP_K), 1):
            print(f"   {i}. {r['title'][:50]:50s} [{r['group']}] skor={r['score']:.2f} "
                  f"kapsama={r['coverage']:.0%} eksik={', '.join(r['missing'][:4]) or '—'}")


if __name__ == "__main__":
    main()
