"""Öneri sisteminin değerlendirilmesi (test seti + metrikler + karşılaştırma).

Her test sorgusu için "beklenen yemekler" elle tanımlanmıştır: bir tarif, başlığı
beklenen kalıba uyuyorsa (ör. "kıyma, patlıcan" -> karnıyarık, musakka…) ya da beklenen
kategorideyse "ilgili" sayılır. Aynı test seti iki şekilde çalıştırılır:
  1. Arama yöntemleri (TF-IDF, yerel MiniLM, Gemini embedding modelleri) karşılaştırılır.
     Yalnızca indeksi kurulu olan yöntemler ölçülür (bkz. src/preprocess.py).
  2. Sıralama özellikleri tek tek eklenerek her birinin etkisi ölçülür (ablation).

Çalıştırma:   python -m src.evaluate
Çıktı:        reports/degerlendirme.md (rapora eklenebilir tablolar + sorgu bazında sonuçlar)

Metrikler (ilk 5 sonuç üzerinden, tüm sorguların ortalaması):
  İsabet@5     : ilk 5 sonucun kaçı beklenen yemeklerden (precision@5)
  İlk sonuç    : 1. sonuç beklenen yemeklerden mi (hit@1)
  Malzeme kapsama@5 : kullanıcının malzemelerinden kaçı ilk 5 sonucun en az birinde kullanılıyor
                 (sonuçlar tek malzemeye yığılıyor mu?)
  Ort. kullanım: bir sonucun, kullanıcının malzemelerinin ne kadarını kullandığı
  Alınacak eksik: bir sonuç için markete gitmeyi gerektiren eksik malzeme sayısı
                 (soğan, sarımsak gibi evde genelde bulunanlar hariç)
"""
import re
import sys
import time
from dataclasses import dataclass, field

from . import config, llm
from .ingredients import is_pantry, tr_lower
from .recommender import MethodUnavailable, Recommender, Weights

TOP_K = 5


@dataclass
class Case:
    ingredients: list[str]
    expected: str                                    # başlıkta aranacak kalıp (küçük harf)
    groups: set[str] = field(default_factory=set)    # bu kategorilerdeki her tarif de ilgili sayılır

    def is_relevant(self, recipe: dict) -> bool:
        return bool(re.search(self.expected, tr_lower(recipe["title"]))) or recipe["group"] in self.groups


TEST_SET: list[Case] = [
    Case(["kıyma", "patlıcan", "domates", "soğan"],
         r"karnı ?yarık|musakka|patlıcan kebab|islim|alinazik|oturtma|kıymalı patlıcan|"
         r"patlıcan (yemeğ|dolma|beğendi)|hünkar|patlıcanlı köfte"),
    Case(["yumurta", "domates", "biber"], r"menemen|melemen|şakşuka|yumurta"),
    Case(["mercimek", "soğan", "havuç"], r"mercimek"),
    Case(["tavuk", "mantar", "krema"], r"tavu(k|ğ)|piliç|kanat|baget"),
    Case(["brokoli", "limon", "enginar", "havuç"], r"brokoli|enginar"),
    Case(["ıspanak", "yoğurt", "sarımsak"], r"ıspana(k|ğ)|borani"),
    Case(["pırasa", "havuç", "pirinç", "limon"], r"pırasa"),
    Case(["somon", "limon", "dereotu"], r"somon"),
    Case(["kabak", "yumurta", "un", "dereotu"], r"mücver|kabak"),
    Case(["nohut", "soğan", "salça"], r"nohut|humus"),
    Case(["kuru fasulye", "soğan", "salça"], r"fasulye|fasülye|pilaki"),
    Case(["bulgur", "domates", "biber", "soğan"], r"bulgur|kısır|pilav|köfte"),
    Case(["pirinç", "tereyağı", "şehriye"], r"pilav"),
    Case(["makarna", "kıyma", "domates"], r"makarna|spagetti|lazanya|bolonez|erişte"),
    Case(["süt", "pirinç", "şeker"], r"sütla(ç|c)|muhallebi|pirinç tatlı"),
    Case(["patates", "yumurta", "soğan"], r"patates|omlet|tortilla"),
    Case(["yoğurt", "salatalık", "sarımsak", "nane"], r"cacık|haydari|tarator|salatalık"),
    Case(["lahana", "pirinç", "kıyma"], r"lahana"),
    Case(["elma", "tarçın", "un", "şeker"], r"elma", {"Tatlılar"}),
    Case(["domates", "salatalık", "biber", "soğan"], r"salata|ezme|gazpaço|cacık"),
    Case(["yufka", "beyaz peynir", "maydanoz"], r"böre(k|ğ)|gözleme|sigara|katmer|pide"),
    Case(["tavuk", "patates", "biber"], r"tavu(k|ğ)|piliç|kanat|baget"),
    Case(["un", "yumurta", "süt", "şeker"], r"krep|pankek|pancake|pişi",
         {"Tatlılar", "Kahvaltılık"}),
    Case(["kıyma", "soğan", "galeta un"], r"köfte|kebab|kebap|burger"),
    Case(["havuç", "ceviz", "tarçın"], r"havuç|kek|tarçın", {"Tatlılar"}),
]

# 1) Arama yöntemleri: her yöntem iki ayarla çalıştırılır
#    sadece benzerlik: sonuçlar yalnızca modelin benzerlik puanıyla sıralanır (modelin kendi başarısı)
#    tam sistem      : karma skor + nadirlik + yumuşak eksik cezası + çeşitlilik (uygulamadaki hali)
SIM_ONLY = Weights(sim=1.0, cov=0.0, miss=0.0, div=0.0, idf=False, pantry=False)
FULL = Weights()
GEMINI_MODELS = ["gemini-embedding-001", "gemini-embedding-2"]

# 2) Sıralama özelliklerinin etkisi (her satır bir öncekine bir özellik ekler; yerel MiniLM ile)
ABLATION: list[tuple[str, str, Weights]] = [
    ("Sadece anlamsal benzerlik", "embedding", SIM_ONLY),
    ("Karma skor (eski sistem)", "embedding", Weights(div=0.0, idf=False, pantry=False)),
    ("+ nadirlik ağırlığı (IDF)", "embedding", Weights(div=0.0, idf=True, pantry=False)),
    ("+ yumuşak eksik cezası", "embedding", Weights(div=0.0, idf=True, pantry=True)),
    ("+ çeşitlilik", "embedding", FULL),
]


def search_methods(rec: Recommender) -> list[tuple[str, str]]:
    """Karşılaştırılacak yöntemler: (ad, yöntem). Yalnızca indeksi kurulu olanlar."""
    out = [("TF-IDF", "tfidf")]
    if rec.embeddings is not None:
        out.append(("Yerel MiniLM", "embedding"))
    if llm.available():
        out += [(f"Gemini {m.removeprefix('gemini-')}", f"gemini:{m}")
                for m in GEMINI_MODELS if rec.gemini_index(m) is not None]
    return out


def _metrics(case: Case, results: list[dict]) -> dict:
    top = results[:TOP_K]
    if not top:
        return {"p5": 0.0, "hit1": 0.0, "ing_cov": 0.0, "use": 0.0, "to_buy": 0.0}
    used = {u for r in top for u in r["matched_user"]}
    return {
        "p5": sum(case.is_relevant(r) for r in top) / TOP_K,
        "hit1": float(case.is_relevant(top[0])),
        "ing_cov": len(used) / len(case.ingredients),
        "use": sum(len(r["matched_user"]) / len(case.ingredients) for r in top) / len(top),
        "to_buy": sum(sum(not is_pantry(m) for m in r["missing"]) for r in top) / len(top),
    }


def _run(rec: Recommender, method: str, weights: Weights) -> tuple[list, list, list]:
    rows, times, cases = [], [], []
    # Isınma: modelin yüklenmesi (~20 sn) ve bağlantı kurulumu süreye sayılmasın
    rec.search(["domates"], method=method, weights=weights, top_k=1)
    llm.embed_query.cache_clear()   # süre ölçümü her ayarda Gemini isteğini de içersin
    for case in TEST_SET:
        t0 = time.perf_counter()
        results = rec.search(case.ingredients, method=method, weights=weights, top_k=TOP_K)
        times.append(time.perf_counter() - t0)
        m = _metrics(case, results)
        rows.append(m)
        cases.append((case, results, m))
    return rows, times, cases


def evaluate(rec: Recommender, configs: list[tuple[str, str, Weights]]) -> tuple[list[dict], dict[str, list]]:
    summary, details = [], {}
    for name, method, weights in configs:
        for attempt in range(2):
            try:
                rows, times, cases = _run(rec, method, weights)
                break
            except MethodUnavailable as e:
                if attempt == 0 and "429" in str(e):   # Gemini dakikalık kotası: bekle, bir kez daha dene
                    print(f"Gemini kotası doldu, 60 sn bekleniyor ({name})")
                    time.sleep(60)
                    continue
                print(f"Atlandı ({name}): {e}")
                rows = None
                break
        if not rows:
            continue
        details[name] = cases
        avg = {k: sum(r[k] for r in rows) / len(rows) for k in rows[0]}
        summary.append({"name": name, **avg, "ms": 1000 * sum(times) / len(times)})
    return summary, details


HEADER = ["| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | "
          "Alınacak eksik (ort.) | Süre (ms) |", "|---|---|---|---|---|---|---|"]


def _table(summary: list[dict]) -> list[str]:
    return HEADER + [f"| {s['name']} | {s['p5']:.0%} | {s['hit1']:.0%} | {s['ing_cov']:.0%} | "
                     f"{s['use']:.0%} | {s['to_buy']:.2f} | {s['ms']:.0f} |" for s in summary]


def _report(methods: list[tuple[str, str]], cmp_summary: list[dict], cmp_details: dict[str, list],
            abl_summary: list[dict], abl_details: dict[str, list], rec: Recommender) -> str:
    lines = [
        "# Değerlendirme sonuçları",
        "",
        f"Test seti: {len(TEST_SET)} sorgu · veritabanı: {len(rec.df):,} tarif · "
        f"her sorguda ilk {TOP_K} sonuç değerlendirildi. Komut: `python -m src.evaluate`".replace(",", "."),
        "",
        "Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "
        "\"kıyma, patlıcan\" → karnıyarık, musakka…) **ilgili** sayılır.",
        "",
        "## 1. Arama yöntemlerinin karşılaştırması",
        "",
        "Her yöntem iki ayarla çalıştırıldı. **Sadece benzerlik:** sonuçlar yalnızca yöntemin benzerlik "
        "puanıyla sıralanır, yöntemin kendi başarısını gösterir. **Tam sistem:** karma skor, nadirlik "
        "ağırlığı, yumuşak eksik cezası ve çeşitlilik eklenir; uygulamadaki hali budur. Embedding "
        "yöntemlerinde adaylara TF-IDF'in en iyi 300 adayı da eklenir. Gemini'nin süresi internet "
        "üzerinden yapılan isteği de içerir.",
        "",
        *_table(cmp_summary),
        "",
        "### Sorgu bazında isabet@5 (tam sistem)",
        "",
    ]
    full = [(label, f"{label} · tam sistem") for label, _ in methods if f"{label} · tam sistem" in cmp_details]
    lines += ["| Sorgu | " + " | ".join(label for label, _ in full) + " |",
              "|---|" + "---|" * len(full)]
    for i, case in enumerate(TEST_SET):
        cells = [f"{cmp_details[name][i][2]['p5']:.0%}" for _, name in full]
        lines.append(f"| {', '.join(case.ingredients)} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## 2. Sıralama özelliklerinin etkisi",
        "",
        "Aynı test seti yerel MiniLM embedding'iyle, her satırda bir özellik eklenerek çalıştırıldı.",
        "",
        *_table(abl_summary),
        "",
        "- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.",
        "- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor "
        "(sonuçlar tek malzemeye yığılıyor mu?).",
        "- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.",
        "- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi "
        "evde genelde bulunanlar hariç). Düşük olması iyidir.",
        "",
        f"## 3. Sorgu bazında sonuçlar (varsayılan sistem: {rec.methods[rec.default_method]})",
        "",
    ]
    default_method = rec.default_method
    if default_method == "gemini":   # karşılaştırmada Gemini modelleri adıyla ölçülür
        default_method = f"gemini:{config.GEMINI_EMBED_MODEL}"
    default = next((f"{label} · tam sistem" for label, m in methods if m == default_method), None)
    old_by_query = {tuple(c.ingredients): m for c, _, m in abl_details.get("Karma skor (eski sistem)", [])}
    for case, results, m in cmp_details.get(default, []):
        old = old_by_query.get(tuple(case.ingredients))
        change = f" (eski sistem: {old['p5']:.0%})" if old else ""
        lines.append(f"**{', '.join(case.ingredients)}** — isabet {m['p5']:.0%}{change}, "
                     f"malzeme kapsama {m['ing_cov']:.0%}")
        for r in results[:TOP_K]:
            mark = "✓" if case.is_relevant(r) else "✗"
            lines.append(f"- {mark} {r['title']} · kullanılan: {', '.join(r['matched_user'])}")
        lines.append("")
    return "\n".join(lines)


def _print(title: str, summary: list[dict]) -> None:
    print(f"\n{title}\n{'Sistem':38s} {'İsabet@5':>9s} {'İlk':>6s} {'Kapsama@5':>10s} "
          f"{'Kullanım':>9s} {'Eksik':>6s} {'ms':>5s}")
    for s in summary:
        print(f"{s['name']:38s} {s['p5']:9.0%} {s['hit1']:6.0%} {s['ing_cov']:10.0%} "
              f"{s['use']:9.0%} {s['to_buy']:6.2f} {s['ms']:5.0f}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rec = Recommender()
    unknown = [u for c in TEST_SET for u in c.ingredients
               if not any(u == n or u in n.split() or set(u.split()) <= set(n.split())
                          for n in rec._recipes_by_name)]
    if unknown:
        print("Uyarı: veri setinde hiç geçmeyen test malzemeleri:", sorted(set(unknown)))
    methods = search_methods(rec)
    configs = [(f"{label} · {mode}", method, weights)
               for label, method in methods
               for mode, weights in (("sadece benzerlik", SIM_ONLY), ("tam sistem", FULL))]
    cmp_summary, cmp_details = evaluate(rec, configs)
    _print("Arama yöntemleri", cmp_summary)
    available = {m for _, m in methods}
    abl_summary, abl_details = evaluate(rec, [c for c in ABLATION if c[1] in available])
    _print("Sıralama özellikleri (yerel MiniLM)", abl_summary)
    out = config.ROOT / "reports" / "degerlendirme.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(_report(methods, cmp_summary, cmp_details, abl_summary, abl_details, rec),
                   encoding="utf-8")
    print(f"\nRapor: {out}")


if __name__ == "__main__":
    main()
