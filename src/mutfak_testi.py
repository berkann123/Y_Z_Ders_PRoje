"""Mutfak kuralı testi: "önce Türk mutfağı, tekrarda dünya mutfağı" kuralı ne değiştiriyor?

Etiketli sorgular (src/evaluate.py) kural kapalıyken ve açıkken aranır; ilk 5 sonuç karşılaştırılır.
Gemini'nin ilk sonucu seçmesi kapalıdır (her sorgu bir istek olurdu); sorgu vektörleri tek toplu istekle alınır.

Çalıştırma:  python -m src.mutfak_testi            (Gemini, TF-IDF ve yerel MiniLM)
             python -m src.mutfak_testi tfidf      (yalnızca yazılan yöntem)
Çıktı:       reports/mutfak_kurali.md
"""
import sys
from dataclasses import replace

from . import config, llm
from .evaluate import HOLDOUT_SET, TEST_SET, TOP_K, Case
from .preprocess import embedding_text
from .recommender import REPEAT_LIMIT, Recommender, default_weights, is_world, search_only_weights

LABELS = {"gemini": "Gemini embedding", "tfidf": "TF-IDF", "embedding": "Yerel MiniLM"}


def run(rec: Recommender, method: str, on: bool, cases: list[Case]) -> list[list[dict]]:
    w = replace((default_weights if on else search_only_weights)(method), rerank=False)
    return [rec.search(c.ingredients, method=method, weights=w, top_k=TOP_K) for c in cases]


def repeats(rec: Recommender, top: list[dict]) -> int:
    """İlk 5'te, kendinden önce en az REPEAT_LIMIT benzeri sıralanmış tarif sayısı."""
    table = rec._similar([r["row"] for r in top])
    return sum(table[i, :i].sum() >= REPEAT_LIMIT for i in range(len(top)))


def metrics(rec: Recommender, cases: list[Case], lists: list[list[dict]]) -> list[float]:
    n = len(cases)
    return [sum(not is_world(top[0]) for top in lists) / n,
            sum(any(r["instead_of_repeat"] for r in top) for top in lists) / n,
            sum(repeats(rec, top) > 0 for top in lists) / n,
            sum(c.is_relevant(r) for c, top in zip(cases, lists) for r in top) / (n * TOP_K),
            sum(c.is_relevant(top[0]) for c, top in zip(cases, lists)) / n]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rec = Recommender()
    cases = TEST_SET + HOLDOUT_SET
    methods = [m for m in LABELS if m in rec.methods and m in (sys.argv[1:] or LABELS)]
    if "gemini" in methods:
        llm.prefetch_queries([embedding_text("", c.ingredients) for c in cases], config.GEMINI_EMBED_MODEL, log=print)
    lines = ["# Mutfak kuralı: önce Türk mutfağı, tekrarda dünya mutfağı", "",
             f"{len(cases)} etiketli sorgu, ilk {TOP_K} sonuç. Komut: `python -m src.mutfak_testi`. "
             "Gemini'nin ilk sonucu seçmesi bu testte kapalıdır.", "",
             "| Yöntem | Kural | İlk sonuç Türk mutfağı | Tekrar yerine dünya tarifi gelen sorgu "
             "| İlk 5'te tekrar olan sorgu | İsabet@5 | İlk sonuç doğru |", "|---|---|---|---|---|---|---|"]
    examples = []
    for m in methods:
        for on in (False, True):
            lists = run(rec, m, on, cases)
            lines.append(f"| {LABELS[m]} | {'açık' if on else 'kapalı'} | "
                         + " | ".join(f"{x:.0%}" for x in metrics(rec, cases, lists)) + " |")
        if m == methods[0]:   # örnekler ilk yöntemden (varsayılan: Gemini)
            examples = [(c, top) for c, top in zip(cases, lists) if any(r["instead_of_repeat"] for r in top)]
    lines += ["", "- **Tekrar:** kendinden önce sıralanan en az iki tarife çok benzeyen tarif (ör. üçüncü kabak mücveri).",
              "- **İsabet@5** elle etiketlenen beklenen yemekleri sayar. Bunların çoğu Türk yemeğidir; araya giren "
              "dünya tarifi uygun olsa da isabet sayılmayabilir. Bu yüzden kural açıkken biraz düşmesi beklenir.",
              "", f"## Tekrar yerine dünya tarifi gelen sorgular ({LABELS[methods[0]]})", "",
              "🌍 = tekrar eden Türk tarifinin önüne geçen dünya mutfağı tarifi", ""]
    lines += [f"- **{', '.join(c.ingredients)}** → "
              + " · ".join(("🌍 " if r["instead_of_repeat"] else "") + r["title"] for r in top) for c, top in examples]
    out = config.ROOT / "reports" / "mutfak_kurali.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:12]), f"\nRapor: {out}")


if __name__ == "__main__":
    main()
