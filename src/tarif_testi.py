"""Tarif testi (1791 tarif): her tarif kendi ana malzemeleriyle aranır; sistem o tarifi buluyor mu?

Sorgu: tarifin ilk 3 temel malzemesi, tarifte yazıldığı sırayla (tuz, su, yağ gibi temel
malzemeler hariç). Ör. Karnıyarık -> "patlıcan, sivri biber, kıyma". Beklenen sonuç tarifin
kendisidir; elle etiket gerekmediği için tariflerin hepsi ayrı ayrı test edilir.

Ezberlemeyi önlemek için tarifler ikiye ayrılır:
  Ayar yarısı  : sıra numarası çift olan tarifler (ağırlıklar burada seçilir, bkz. src/tune.py)
  Ölçüm yarısı : tek olanlar (ayarda hiç kullanılmaz; görülmemiş sorgulardaki başarı)

Ayrıca her sorgu "Elimde X, Y ve Z var." gibi bir cümleye çevrilir ve Gemini'siz sözlük
ayıklamasının malzemeleri doğru bulup bulmadığı ölçülür.

Metrikler:
  Bulma@1 : tarifin kendisi 1. sırada mı
  Bulma@5 : tarifin kendisi ilk 5'te mi
  MRR     : 1 / tarifin sırası (ilk 10'da yoksa 0), ortalama
  Ayırt edilemeyen: sorgudaki malzemelerin hepsini içeren 5'ten fazla tarif varsa tarifin
            ilk 5'e girmesi garanti değildir; bu sorguların oranı ayrıca verilir.

Çalıştırma:  python -m src.tarif_testi            (TF-IDF ve yerel MiniLM; kota harcamaz)
             python -m src.tarif_testi --gemini   (Gemini embedding de: 1791 sorgu ~20 toplu istek)
Çıktı:       reports/tarif_testi.md, reports/tarif_testi_sorgulari.csv
"""
import argparse
import csv
import sys
import time
from dataclasses import replace

import numpy as np

from . import config, llm
from .ingredients import dictionary_extract, is_staple, matches
from .preprocess import embedding_text
from .recommender import Recommender, Weights, default_weights

N_QUERY = 3    # sorgudaki malzeme sayısı
DEPTH = 10     # tarifin sırasına bu kadar sonuç içinde bakılır
TEMPLATES = ["Elimde {} var.", "Evde {} var, ne pişirebilirim?", "{} ile ne yapılır?",
             "Buzdolabında {} kaldı."]


def _join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " ve " + items[-1]


def _inflect(name: str) -> str:
    """Son kelimeye çoğul + iyelik eki ekler: "domates" -> "domateslerim", "kuzu et" -> "kuzu etlerim"."""
    vowels = [ch for ch in name if ch in "aeıioöuü"]
    back = bool(vowels) and vowels[-1] in "aıou"
    return name + ("larım" if back else "lerim")


def build_queries(rec: Recommender) -> list[dict]:
    """Her tarif için test sorgusu, cümle hali ve ayırt edilebilirlik bilgisi."""
    having: dict[str, set[int]] = {}

    def recipes_with(u: str) -> set[int]:   # malzemeyi içeren tarifler (idf ile aynı eşleşme)
        if u not in having:
            having[u] = set().union(*(idx for name, idx in rec._recipes_by_name.items()
                                      if matches(u, name)))
        return having[u]

    out = []
    for i, row in enumerate(rec.df.itertuples(index=False)):
        essential = [c for c in row.core if not is_staple(c)] or list(row.core)
        query = list(dict.fromkeys(essential))[:N_QUERY]
        out.append({
            "id": row.id, "title": row.title, "group": row.group, "query": query,
            "sentence": TEMPLATES[i % len(TEMPLATES)].format(_join(query)),
            # Aynı cümle, son malzeme ekli: "Elimde kıyma, patlıcan ve domateslerim var."
            "sentence_inflected": TEMPLATES[i % len(TEMPLATES)].format(_join(query[:-1] + [_inflect(query[-1])])),
            "half": "ayar" if i % 2 == 0 else "ölçüm",
            "n_full": len(set.intersection(*(recipes_with(u) for u in query))),
        })
    return out


def prefetch_gemini(queries: list[dict], model: str) -> None:
    """Gemini sorgu vektörlerini toplu alır; diske kaydeder, sonraki çalıştırmada istek atılmaz."""
    bodies = [embedding_text("", q["query"]) for q in queries]
    path = config.PROCESSED_DIR / f"tarif_testi_{model}.npz"
    if path.exists():
        data = np.load(path)
        llm._prefetched.update({(t, model): v for t, v in zip(data["texts"].tolist(), data["emb"])})
    missing = [b for b in bodies if (b, model) not in llm._prefetched]
    if missing:
        print(f"Gemini: {len(missing)} sorgu toplu gönderiliyor (90'ar, kota dolarsa beklenir)")
    for start in range(0, len(missing), llm.EMBED_BATCH):
        llm.prefetch_queries(missing[start:start + llm.EMBED_BATCH], model, log=print)
        # Her parçadan sonra kaydedilir: günlük kota dolup iş yarıda kalırsa alınanlar kaybolmaz
        done = [b for b in bodies if (b, model) in llm._prefetched]
        np.savez(path, texts=np.array(done), emb=np.stack([llm._prefetched[(b, model)] for b in done]))


def ranks(rec: Recommender, queries: list[dict], method: str, weights: Weights) -> list[int | None]:
    """Her sorguda tarifin kendi sırası (1'den başlar; ilk DEPTH sonuçta yoksa None)."""
    out = []
    for q in queries:
        ids = [r["id"] for r in rec.search(q["query"], method=method, weights=weights, top_k=DEPTH)]
        out.append(ids.index(q["id"]) + 1 if q["id"] in ids else None)
    return out


def summarize(rank_list: list[int | None]) -> dict:
    n = len(rank_list) or 1
    return {"at1": sum(r == 1 for r in rank_list) / n,
            "at5": sum(r is not None and r <= 5 for r in rank_list) / n,
            "mrr": sum(1 / r for r in rank_list if r) / n}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemini", action="store_true", help="Gemini embedding ile de test et")
    args = ap.parse_args()
    rec = Recommender()
    queries = build_queries(rec)
    methods = [("TF-IDF", "tfidf")]
    if rec.embeddings is not None:
        methods.append(("Yerel MiniLM", "embedding"))
    if args.gemini and llm.available() and rec.gemini_index(config.GEMINI_EMBED_MODEL) is not None:
        prefetch_gemini(queries, config.GEMINI_EMBED_MODEL)
        methods.append((f"Gemini {config.GEMINI_EMBED_MODEL.removeprefix('gemini-')}", "gemini"))

    # 1) Sözlük ayıklaması: cümleden sorgudaki malzemeler doğru çıkıyor mu? (yalın ve ekli cümle)
    vocab = llm._vocab()

    def extraction(key: str) -> tuple[list[list[str]], float, float]:
        ex = [dictionary_extract(q[key], vocab) for q in queries]
        exact = sum(set(e) == set(q["query"]) for e, q in zip(ex, queries)) / len(queries)
        found = sum(len(set(e) & set(q["query"])) for e, q in zip(ex, queries)) \
            / sum(len(q["query"]) for q in queries)
        return ex, exact, found
    extracted, exact, found = extraction("sentence")
    extracted_inf, exact_inf, found_inf = extraction("sentence_inflected")

    # 2) Arama: her yöntem kendi ayarlanmış ağırlıklarıyla (Gemini seçimi hariç: her sorgu bir istek olurdu)
    results = {}
    for label, method in methods:
        t0 = time.perf_counter()
        w = replace(default_weights(method), rerank=False)
        results[label] = ranks(rec, queries, method, w)
        print(f"{label}: {time.perf_counter() - t0:.0f} sn")

    lines = [f"# {len(queries)} tarif testi", "",
             f"Her tarif, tarifte yazılan ilk {N_QUERY} temel malzemesiyle (tuz, su, yağ gibi temel "
             "malzemeler hariç) aranır; tarifin kendisinin kaçıncı sırada çıktığına bakılır. Tarifler "
             "ikiye ayrılır: **ayar yarısı** (çift sıradakiler, ağırlık seçiminde kullanılabilir) ve "
             "**ölçüm yarısı** (tek sıradakiler, hiç kullanılmaz). Komut: `python -m src.tarif_testi"
             f"{' --gemini' if args.gemini else ''}`", "",
             "## Arama", "",
             "| Yöntem | Yarı | Bulma@1 | Bulma@5 | MRR |", "|---|---|---|---|---|"]
    for label, rl in results.items():
        for half in ("ölçüm", "ayar"):
            s = summarize([r for r, q in zip(rl, queries) if q["half"] == half])
            lines.append(f"| {label} | {half} | {s['at1']:.0%} | {s['at5']:.0%} | {s['mrr']:.2f} |")
        print(label, {k: f"{v:.1%}" for k, v in summarize(rl).items()})
    ambiguous = sum(q["n_full"] > 5 for q in queries) / len(queries)
    lines += ["", f"- Sorgudaki malzemelerin hepsini içeren 5'ten fazla tarif olan (ayırt edilemeyen) "
              f"sorgu oranı: **{ambiguous:.0%}**. Bu sorgularda tarifin ilk 5'e girmesi garanti değildir.",
              "- Gemini'nin ilk sonucu seçmesi bu testte kullanılmadı (her sorgu bir istek olurdu).", "",
              "## Sözlük ile malzeme ayıklama (Gemini'siz)", "",
              "Sorgular \"Elimde X, Y ve Z var.\" gibi cümlelere çevrildi; ekli halinde son malzeme "
              "çoğul ve iyelik eki alır (\"domateslerim\").", "",
              "| Cümle | Malzemelerin hepsi doğru bulunan cümle | Bulunan malzeme oranı |", "|---|---|---|",
              f"| Yalın | {exact:.0%} | {found:.0%} |", f"| Ekli | {exact_inf:.0%} | {found_inf:.0%} |", ""]
    misses = [(q["sentence"], e) for q, e in zip(queries, extracted) if set(e) != set(q["query"])] \
        + [(q["sentence_inflected"], e) for q, e in zip(queries, extracted_inf) if set(e) != set(q["query"])]
    if misses:
        lines += ["Ayıklanamayan örnekler (ilk 15):", ""]
        lines += [f"- \"{sentence}\" → {', '.join(e) or '—'}" for sentence, e in misses[:15]]
    first = next(iter(results))
    default_label = next((lb for lb, m in methods if m == rec.default_method), first)
    lost = [q for q, r in zip(queries, results[default_label]) if r is None and q["n_full"] <= 5]
    lines += ["", f"## İlk {DEPTH}'da bulunamayan, ayırt edilebilir tarifler ({default_label})", "",
              f"Toplam {len(lost)} tarif. İlk 30:", ""]
    lines += [f"- {q['title']} ({q['group']}) · sorgu: {', '.join(q['query'])}" for q in lost[:30]]
    out = config.ROOT / "reports" / "tarif_testi.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    csv_path = config.ROOT / "reports" / "tarif_testi_sorgulari.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["id", "başlık", "kategori", "yarı", "test malzemeleri", "test cümlesi",
                     "malzemelerin hepsini içeren tarif", "sözlüğün ayıkladığı",
                     *[f"sıra ({label})" for label in results]])
        for i, (q, e) in enumerate(zip(queries, extracted)):
            wr.writerow([q["id"], q["title"], q["group"], q["half"], ", ".join(q["query"]), q["sentence"],
                         q["n_full"], ", ".join(e), *[results[lb][i] or f">{DEPTH}" for lb in results]])
    print(f"Rapor: {out}\nSorgular: {csv_path}")


if __name__ == "__main__":
    main()
