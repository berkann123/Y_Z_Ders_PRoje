"""Sunumdan önce demo sorgularının çevirilerini önbelleğe alır.

Kullanım:
    python -m src.warmup                         # varsayılan demo sorguları
    python -m src.warmup "somon, limon" "kıyma, soğan"
"""
import sys

from . import llm
from .recommender import Recommender

DEMO_QUERIES = [
    "soğan, tavuk, biber",
    "yumurta, un, süt, şeker",
    "makarna, sarımsak, mantar",
    "somon, limon",
    "patates, havuç, soğan",
    "kıyma, domates, soğan",
    "pirinç, nohut, soğan",
]


def main() -> None:
    if not llm.available():
        raise SystemExit("Önce .env dosyasına GEMINI_API_KEY yaz.")
    queries = sys.argv[1:] or DEMO_QUERIES
    rec = Recommender()
    for q in queries:
        ex = llm.extract_ingredients(q)
        top = rec.search(ex["en"])
        results = llm.translate_many(top)
        ok = sum("error" not in r for r in results)
        print(f"{q:35s} -> {ok}/{len(results)} tarif önbellekte")


if __name__ == "__main__":
    main()
