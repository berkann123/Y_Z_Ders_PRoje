"""Tarif testi (1791 tarif): her tarif kendi ana malzemeleriyle aranır; sistem o tarifi buluyor mu?

Sorgu: tarifin ilk 3 (ayrıca ilk 5) temel malzemesi, **karışık sırayla** (tuz, su, yağ gibi temel
malzemeler hariç). Ör. Karnıyarık -> "kıyma, patlıcan, sivri biber". Kullanıcı malzemeleri tarifteki
sırayla yazmaz; tarif sırasıyla yazmak TF-IDF'e fazladan puan kazandırıyordu. Karıştırma tarif
kimliğine bağlıdır: test her çalıştırmada aynı sorguları sorar.

Ezberlemeyi önlemek için tarifler ikiye ayrılır:
  Ayar yarısı  : sıra numarası çift olan tarifler (ağırlık seçiminde kullanılabilir)
  Ölçüm yarısı : tek olanlar (ayarda hiç kullanılmaz; görülmemiş sorgulardaki başarı)

Ayrıca her sorgu "Elimde X, Y ve Z var." gibi bir cümleye çevrilir ve Gemini'siz sözlük
ayıklamasının malzemeleri doğru bulup bulmadığı ölçülür.

Metrikler:
  Bulma@1, @5 : aranan tarifin kendisi 1. sırada mı, ilk 5'te mi
  MRR         : 1 / tarifin sırası (ilk 10'da yoksa 0), ortalama
  Uygun@1, @5 : yazılan malzemelerin hepsini kullanan bir tarif 1. sırada mı, ilk 5'te mi. Aynı
                malzemelerle yapılan çok tarif olduğu için, aranan tarif yerine uygun başka bir
                tarif önermek de doğru bir öneridir; Bulma bunu yanlış sayar, Uygun saymaz.

Çalıştırma:  python -m src.tarif_testi            (TF-IDF ve yerel MiniLM; kota harcamaz)
             python -m src.tarif_testi --gemini   (Gemini embedding de: ölçüm yarısından 270 tarif,
                                                   3 ve 5 malzemeyle 6 toplu istek, ~6 dk)
Çıktı:       reports/tarif_testi.md, reports/tarif_testi_sorgulari.csv
"""
import argparse
import csv
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from . import config, llm
from .ingredients import dictionary_extract, is_staple, matches
from .preprocess import embedding_text
from .recommender import Recommender, Weights, search_only_weights

SIZES = (3, 5)       # sorgudaki malzeme sayısı (tarifte daha az varsa hepsi yazılır)
GEMINI_SAMPLE = 270  # Gemini ile sorulan tarif: hepsi (2 x 1791 sorgu) ücretsiz kotaya günlerce sığmıyor
WORKERS = 4          # arama testi bu kadar parçaya bölünüp aynı anda çalışır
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


def build_queries(rec: Recommender, n: int = SIZES[0]) -> list[dict]:
    """Her tarif için n malzemeli, karışık sıralı test sorgusu, cümle hali ve ayırt edilebilirlik bilgisi."""
    having: dict[str, set[int]] = {}

    def recipes_with(u: str) -> set[int]:   # malzemeyi içeren tarifler (idf ile aynı eşleşme)
        if u not in having:
            having[u] = set().union(*(idx for name, idx in rec._recipes_by_name.items()
                                      if matches(u, name)))
        return having[u]

    out = []
    for i, row in enumerate(rec.df.itertuples(index=False)):
        essential = [c for c in row.core if not is_staple(c)] or list(row.core)
        query = list(dict.fromkeys(essential))[:n]
        random.Random(f"{row.id}-{n}").shuffle(query)
        out.append({
            "id": row.id, "title": row.title, "group": row.group, "query": query,
            "sentence": TEMPLATES[i % len(TEMPLATES)].format(_join(query)),
            # Aynı cümle, son malzeme ekli: "Elimde kıyma, patlıcan ve domateslerim var."
            "sentence_inflected": TEMPLATES[i % len(TEMPLATES)].format(_join(query[:-1] + [_inflect(query[-1])])),
            "half": "ayar" if i % 2 == 0 else "ölçüm",
            "n_full": len(set.intersection(*(recipes_with(u) for u in query))),
        })
    return out


def gemini_sample(queries: list[dict]) -> list[dict]:
    """Ölçüm yarısından eşit aralıklarla seçilen tarifler (bütün türlerden)."""
    half = [q for q in queries if q["half"] == "ölçüm"]
    return [half[int(i * len(half) / GEMINI_SAMPLE)] for i in range(min(GEMINI_SAMPLE, len(half)))]


def _load_gemini(model: str) -> dict[str, np.ndarray]:
    """Daha önce alınan sorgu vektörleri (diskten): metin -> vektör."""
    path = config.PROCESSED_DIR / f"tarif_testi_{model}.npz"
    if not path.exists():
        return {}
    data = np.load(path)
    saved = dict(zip(data["texts"].tolist(), data["emb"]))
    llm._prefetched.update({(t, model): v for t, v in saved.items()})
    return saved


def prefetch_gemini(queries: list[dict], model: str) -> None:
    """Gemini sorgu vektörlerini toplu alır; diske ekler, sonraki çalıştırmada istek atılmaz."""
    saved = _load_gemini(model)
    missing = [b for b in dict.fromkeys(embedding_text("", q["query"]) for q in queries) if b not in saved]
    if missing:
        print(f"Gemini: {len(missing)} sorgu toplu gönderiliyor (90'ar, kota dolarsa beklenir)", flush=True)
    for start in range(0, len(missing), llm.EMBED_BATCH):
        part = missing[start:start + llm.EMBED_BATCH]
        llm.prefetch_queries(part, model, log=print)
        # Her parçadan sonra kaydedilir: günlük kota dolup iş yarıda kalırsa alınanlar kaybolmaz
        saved.update({b: llm._prefetched[(b, model)] for b in part})
        np.savez(config.PROCESSED_DIR / f"tarif_testi_{model}.npz",
                 texts=np.array(list(saved)), emb=np.stack(list(saved.values())))


_rec: Recommender | None = None   # her işçi süreç motoru bir kez yükler


def _search_part(method: str, queries: list[dict]) -> list[dict]:
    """Sorguların sonucu: tarifin kendi sırası ve malzemelerin hepsini kullanan ilk tarifin sırası
    (1'den başlar; ilk DEPTH sonuçta yoksa None)."""
    global _rec
    if _rec is None:
        _rec = Recommender()
    if method == "gemini" and not llm._prefetched:
        _load_gemini(config.GEMINI_EMBED_MODEL)
    weights = replace(search_only_weights(method), rerank=False)   # mutfak kuralı ve Gemini seçimi kapalı
    out = []
    for q in queries:
        found = _rec.search(q["query"], method=method, weights=weights, top_k=DEPTH)
        out.append({"rank": next((k for k, r in enumerate(found, 1) if r["id"] == q["id"]), None),
                    "fit": next((k for k, r in enumerate(found, 1)
                                 if len(r["matched_user"]) == len(q["query"])), None)})
    return out


def run_searches(pool: ProcessPoolExecutor, method: str, queries: list[dict]) -> list[dict]:
    """Sorguları parçalara bölüp aynı anda arar; sonuçlar sorguların sırasıyla döner."""
    size = -(-len(queries) // WORKERS) or 1
    parts = [queries[i:i + size] for i in range(0, len(queries), size)]
    return [r for part in pool.map(_search_part, [method] * len(parts), parts) for r in part]


def summarize(results: list[dict]) -> dict:
    n = len(results) or 1
    return {"at1": sum(r["rank"] == 1 for r in results) / n,
            "at5": sum(r["rank"] is not None and r["rank"] <= 5 for r in results) / n,
            "mrr": sum(1 / r["rank"] for r in results if r["rank"]) / n,
            "fit1": sum(r["fit"] == 1 for r in results) / n,
            "fit5": sum(r["fit"] is not None and r["fit"] <= 5 for r in results) / n}


def _cells(results: list[dict]) -> str:
    s = summarize(results)
    return (f"{len(results)} | {s['at1']:.0%} | {s['at5']:.0%} | {s['mrr']:.2f} | "
            f"{s['fit1']:.0%} | {s['fit5']:.0%} |")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemini", action="store_true", help="Gemini embedding ile de test et")
    args = ap.parse_args()
    rec = Recommender()
    queries = {n: build_queries(rec, n) for n in SIZES}
    methods = [("TF-IDF", "tfidf")]
    if rec.embeddings is not None:
        methods.append(("Yerel MiniLM", "embedding"))
    sample: dict[int, list[dict]] = {}
    if args.gemini and llm.available() and rec.gemini_index(config.GEMINI_EMBED_MODEL) is not None:
        sample = {n: gemini_sample(queries[n]) for n in SIZES}
        prefetch_gemini([q for n in SIZES for q in sample[n]], config.GEMINI_EMBED_MODEL)
    gemini_label = f"Gemini {config.GEMINI_EMBED_MODEL.removeprefix('gemini-')}"

    # 1) Sözlük ayıklaması: cümleden sorgudaki malzemeler doğru çıkıyor mu? (yalın ve ekli cümle)
    vocab = llm._vocab()

    def extraction(qs: list[dict], key: str) -> tuple[list[list[str]], float, float]:
        ex = [dictionary_extract(q[key], vocab) for q in qs]
        exact = sum(set(e) == set(q["query"]) for e, q in zip(ex, qs)) / len(qs)
        found = sum(len(set(e) & set(q["query"])) for e, q in zip(ex, qs)) / sum(len(q["query"]) for q in qs)
        return ex, exact, found
    extracted = {(n, key): extraction(queries[n], key) for n in SIZES for key in ("sentence", "sentence_inflected")}

    # 2) Arama: her yöntem kendi ayarlanmış ağırlıklarıyla
    results: dict[tuple[str, int], dict[str, dict]] = {}   # (yöntem, malzeme sayısı) -> tarif kimliği -> sonuç
    with ProcessPoolExecutor(WORKERS) as pool:
        for label, method in [*methods, *([(gemini_label, "gemini")] if sample else [])]:
            for n in SIZES:
                t0 = time.perf_counter()
                qs = sample[n] if method == "gemini" else queries[n]
                results[label, n] = {q["id"]: r for q, r in zip(qs, run_searches(pool, method, qs))}
                print(f"{label}, {n} malzeme: {time.perf_counter() - t0:.0f} sn ",
                      {k: f"{v:.1%}" for k, v in summarize(list(results[label, n].values())).items()}, flush=True)

    head = "| Yöntem | Yazılan malzeme | Tarifler | Sorgu | Bulma@1 | Bulma@5 | MRR | Uygun@1 | Uygun@5 |"
    line = "|---|---|---|---|---|---|---|---|---|"
    total = len(queries[SIZES[0]])
    lines = [f"# {total} tarif testi", "",
             f"Her tarif, ilk {' ve ilk '.join(map(str, SIZES))} temel malzemesiyle (tuz, su, yağ gibi temel "
             "malzemeler hariç), malzemeler **karışık sırayla** yazılarak aranır. Tarifler ikiye ayrılır: "
             "**ayar yarısı** (çift sıradakiler, ağırlık seçiminde kullanılabilir) ve **ölçüm yarısı** (tek "
             f"sıradakiler, hiç kullanılmaz). Komut: `python -m src.tarif_testi{' --gemini' if sample else ''}`", "",
             "- **Bulma@1, @5:** aranan tarifin kendisi 1. sırada mı, ilk 5'te mi.",
             "- **Uygun@1, @5:** yazılan malzemelerin hepsini kullanan bir tarif 1. sırada mı, ilk 5'te mi "
             "(aranan tarif olması gerekmez).", "",
             "## Arama (bütün tarifler)", "", head, line]
    for label, _ in methods:
        for n in SIZES:
            for half in ("ölçüm", "ayar"):
                part = [results[label, n][q["id"]] for q in queries[n] if q["half"] == half]
                lines.append(f"| {label} | {n} | {half} yarısı | {_cells(part)}")
    for n in SIZES:
        ambiguous = sum(q["n_full"] > 5 for q in queries[n]) / total
        lines += ["" if n == SIZES[0] else None,
                  f"- {n} malzemeli sorguların **{ambiguous:.0%}** kadarında, yazılanların hepsini içeren 5'ten fazla "
                  "tarif var. Bu sorgularda aranan tarifin ilk 5'e girmesi garanti değildir."]
    if sample:
        lines += ["", f"## Gemini ile aynı {len(sample[SIZES[0]])} tarifte karşılaştırma", "",
                  "Gemini'nin ücretsiz kotası bütün tariflere yetmediği için ölçüm yarısından eşit aralıklarla "
                  "seçilen tarifler kullanıldı. Gemini'nin ilk sonucu seçmesi kapalıdır (her sorgu bir istek olurdu).",
                  "", head, line]
        for label in (gemini_label, *(lb for lb, _ in methods)):
            for n in SIZES:
                lines.append(f"| {label} | {n} | seçilenler | {_cells([results[label, n][q['id']] for q in sample[n]])}")
    lines += ["", "## Sözlük ile malzeme ayıklama (Gemini'siz)", "",
              "Sorgular \"Elimde X, Y ve Z var.\" gibi cümlelere çevrildi; ekli halinde son malzeme "
              "çoğul ve iyelik eki alır (\"domateslerim\").", "",
              "| Cümle | Malzeme | Malzemelerin hepsi doğru bulunan cümle | Bulunan malzeme oranı |", "|---|---|---|---|"]
    for (n, key), (_, exact, found) in extracted.items():
        lines.append(f"| {'Yalın' if key == 'sentence' else 'Ekli'} | {n} | {exact:.1%} | {found:.1%} |")
    misses = [(q[key], e) for (n, key), (ex, _, _) in extracted.items()
              for q, e in zip(queries[n], ex) if set(e) != set(q["query"])]
    if misses:
        lines += ["", f"Ayıklanamayan örnekler (toplam {len(misses)}, ilk 15):", ""]
        lines += [f"- \"{sentence}\" → {', '.join(e) or '—'}" for sentence, e in misses[:15]]
    # 3) Beş malzemeyle bile bulunamayanlar: başka tariflerle karışmadığı halde ilk 10'da çıkmayanlar
    label, n = methods[0][0], SIZES[-1]
    lost = [q for q in queries[n] if results[label, n][q["id"]]["rank"] is None and q["n_full"] <= 5]
    lines += ["", f"## {n} malzemeyle ilk {DEPTH}'da bulunamayan, ayırt edilebilir tarifler ({label})", "",
              f"Toplam {len(lost)} tarif." + (" İlk 30:" if lost else ""), ""]
    lines += [f"- {q['title']} ({q['group']}) · sorgu: {', '.join(q['query'])}" for q in lost[:30]]
    out = config.ROOT / "reports" / "tarif_testi.md"
    out.write_text("\n".join(x for x in lines if x is not None).rstrip() + "\n", encoding="utf-8")

    csv_path = config.ROOT / "reports" / "tarif_testi_sorgulari.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["id", "başlık", "kategori", "yarı", "malzeme sayısı", "test malzemeleri", "test cümlesi",
                     "malzemelerin hepsini içeren tarif", "sözlüğün ayıkladığı",
                     *[f"sıra ({label})" for label in dict.fromkeys(lb for lb, _ in results)]])
        labels = list(dict.fromkeys(lb for lb, _ in results))
        for n in SIZES:
            for q, e in zip(queries[n], extracted[n, "sentence"][0]):
                got = [results[lb, n].get(q["id"]) for lb in labels]   # Gemini'de sorulmayan tarif: boş
                wr.writerow([q["id"], q["title"], q["group"], q["half"], n, ", ".join(q["query"]), q["sentence"],
                             q["n_full"], ", ".join(e), *["" if g is None else g["rank"] or f">{DEPTH}" for g in got]])
    print(f"Rapor: {out}\nSorgular: {csv_path}")


if __name__ == "__main__":
    main()
