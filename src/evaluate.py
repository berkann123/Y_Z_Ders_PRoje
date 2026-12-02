"""Öneri sisteminin değerlendirilmesi (test seti + metrikler + karşılaştırma).

Her test sorgusu için "beklenen yemekler" elle tanımlanmıştır: bir tarif, başlığı
beklenen kalıba uyuyorsa (ör. "kıyma, patlıcan" -> karnıyarık, musakka…) ya da beklenen
kategorideyse "ilgili" sayılır. Aynı test seti farklı sistem ayarlarıyla çalıştırılır,
böylece her iyileştirmenin etkisi ayrı ayrı ölçülür (ablation).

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

from . import config
from .ingredients import is_pantry, tr_lower
from .recommender import Recommender, Weights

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
    Case(["elma", "tarçın", "un", "şeker"], r"elma", {"Tatlı", "Kek & Kurabiye"}),
    Case(["domates", "salatalık", "biber", "soğan"], r"salata|ezme|gazpaço|cacık"),
    Case(["yufka", "beyaz peynir", "maydanoz"], r"böre(k|ğ)|gözleme|sigara|katmer|pide"),
    Case(["tavuk", "patates", "biber"], r"tavu(k|ğ)|piliç|kanat|baget"),
    Case(["un", "yumurta", "süt", "şeker"], r"krep|pankek|pancake|pişi",
         {"Tatlı", "Kek & Kurabiye", "Kahvaltılık"}),
    Case(["kıyma", "soğan", "galeta un"], r"köfte|kebab|kebap|burger"),
    Case(["havuç", "ceviz", "tarçın"], r"havuç|kek|tarçın", {"Tatlı", "Kek & Kurabiye"}),
]

# Karşılaştırılan sistem ayarları (her satır bir öncekine bir özellik ekler)
CONFIGS: list[tuple[str, str, Weights]] = [
    ("Sadece anlamsal benzerlik", "embedding",
     Weights(sim=1.0, cov=0.0, miss=0.0, div=0.0, idf=False, pantry=False)),
    ("Karma skor (eski sistem)", "embedding",
     Weights(div=0.0, idf=False, pantry=False)),
    ("+ nadirlik ağırlığı (IDF)", "embedding",
     Weights(div=0.0, idf=True, pantry=False)),
    ("+ yumuşak eksik cezası", "embedding",
     Weights(div=0.0, idf=True, pantry=True)),
    ("+ çeşitlilik (yeni sistem)", "embedding", Weights()),
    ("Yeni sistem, TF-IDF ile", "tfidf", Weights()),
]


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


def evaluate(rec: Recommender) -> tuple[list[dict], dict[str, list]]:
    summary, details = [], {}
    for name, method, weights in CONFIGS:
        if method not in rec.methods:
            continue
        rows, times = [], []
        details[name] = []
        for case in TEST_SET:
            t0 = time.perf_counter()
            results = rec.search(case.ingredients, method=method, weights=weights, top_k=TOP_K)
            times.append(time.perf_counter() - t0)
            m = _metrics(case, results)
            rows.append(m)
            details[name].append((case, results, m))
        avg = {k: sum(r[k] for r in rows) / len(rows) for k in rows[0]}
        summary.append({"name": name, **avg, "ms": 1000 * sum(times) / len(times)})
    return summary, details


def _report(summary: list[dict], details: dict[str, list], rec: Recommender) -> str:
    lines = [
        "# Değerlendirme sonuçları",
        "",
        f"Test seti: {len(TEST_SET)} sorgu · veritabanı: {len(rec.df):,} tarif · "
        f"her sorguda ilk {TOP_K} sonuç değerlendirildi. Komut: `python -m src.evaluate`".replace(",", "."),
        "",
        "Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "
        "\"kıyma, patlıcan\" → karnıyarık, musakka…) **ilgili** sayılır.",
        "",
        "| Sistem | İsabet@5 | İlk sonuç doğru | Malzeme kapsama@5 | Ort. malzeme kullanımı | "
        "Alınacak eksik (ort.) | Süre (ms) |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in summary:
        lines.append(f"| {s['name']} | {s['p5']:.0%} | {s['hit1']:.0%} | {s['ing_cov']:.0%} | "
                     f"{s['use']:.0%} | {s['to_buy']:.2f} | {s['ms']:.0f} |")
    lines += [
        "",
        "- **İsabet@5:** İlk 5 sonucun kaçı beklenen yemeklerden.",
        "- **Malzeme kapsama@5:** Yazılan malzemelerin kaçı ilk 5 sonucun en az birinde kullanılıyor "
        "(sonuçlar tek malzemeye yığılıyor mu?).",
        "- **Ort. malzeme kullanımı:** Bir sonucun, yazılan malzemelerin ne kadarını kullandığı.",
        "- **Alınacak eksik:** Bir sonuç için alınması gereken malzeme sayısı (soğan, sarımsak gibi "
        "evde genelde bulunanlar hariç). Düşük olması iyidir.",
        "",
        "## Sorgu bazında sonuçlar (yeni sistem)",
        "",
    ]
    new_name = "+ çeşitlilik (yeni sistem)"
    old_name = "Karma skor (eski sistem)"
    old_by_query = {tuple(c.ingredients): m for c, _, m in details.get(old_name, [])}
    for case, results, m in details.get(new_name, []):
        old = old_by_query.get(tuple(case.ingredients))
        change = f" (eski: {old['p5']:.0%})" if old else ""
        lines.append(f"**{', '.join(case.ingredients)}** — isabet {m['p5']:.0%}{change}, "
                     f"malzeme kapsama {m['ing_cov']:.0%}")
        for r in results[:TOP_K]:
            mark = "✓" if case.is_relevant(r) else "✗"
            lines.append(f"- {mark} {r['title']} · kullanılan: {', '.join(r['matched_user'])}")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rec = Recommender()
    unknown = [u for c in TEST_SET for u in c.ingredients
               if not any(u == n or u in n.split() or set(u.split()) <= set(n.split())
                          for n in rec._recipes_by_name)]
    if unknown:
        print("Uyarı: veri setinde hiç geçmeyen test malzemeleri:", sorted(set(unknown)))
    summary, details = evaluate(rec)
    print(f"\n{'Sistem':32s} {'İsabet@5':>9s} {'İlk':>6s} {'Kapsama@5':>10s} "
          f"{'Kullanım':>9s} {'Eksik':>6s} {'ms':>5s}")
    for s in summary:
        print(f"{s['name']:32s} {s['p5']:9.0%} {s['hit1']:6.0%} {s['ing_cov']:10.0%} "
              f"{s['use']:9.0%} {s['to_buy']:6.2f} {s['ms']:5.0f}")
    out = config.ROOT / "reports" / "degerlendirme.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(_report(summary, details, rec), encoding="utf-8")
    print(f"\nRapor: {out}")


if __name__ == "__main__":
    main()
