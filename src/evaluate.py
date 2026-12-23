"""Öneri sisteminin değerlendirilmesi (test seti + metrikler + karşılaştırma).

Her test sorgusu için "beklenen yemekler" elle tanımlanmıştır: bir tarif, başlığı
beklenen kalıba uyuyorsa (ör. "kıyma, patlıcan" -> karnıyarık, musakka…) ya da beklenen
kategorideyse "ilgili" sayılır. Sorgular iki sete ayrılır:
  Ayar seti  (TEST_SET, 25 sorgu)   : sıralama ağırlıkları bu sette seçilir (bkz. src/tune.py).
  Ölçüm seti (HOLDOUT_SET, 38 sorgu): ağırlık seçiminde hiç kullanılmaz; sistemin görmediği
                                      sorgulardaki başarısını gösterir.
Testler iki şekilde çalıştırılır:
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
from .recommender import MethodUnavailable, Recommender, Weights, search_only_weights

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

# Ölçüm seti: ağırlık ayarında kullanılmaz. Beklenen yemekler, o malzemelerle yapılan bilinen
# yemeklerin adlarıdır ve sistemin sonuçlarına bakılmadan yazıldı. Her sorgu için veride
# beklenen yemeklerden en az 2 tarif vardır.
HOLDOUT_SET: list[Case] = [
    Case(["kırmızı mercimek", "bulgur", "soğan", "salça"], r"mercimek köfte|ezogelin"),
    Case(["kuşbaşı et", "patlıcan", "domates"],
         r"patlıcan kebab|patlıcanlı kebap|islim|tas kebab|etli güveç|hünkar|beğendi|patlıcan kapama|"
         r"patlıcan yemeğ|etli patlıcan"),
    Case(["tavuk göğüs", "yoğurt", "sarımsak"],
         r"tavuk şiş|şiş tavuk|yoğurtlu.*tavu|tavu.*yoğurt|marine.*tavuk|tavuk kebab|tavuklu ali nazik"),
    Case(["hamsi", "mısır un"], r"hamsi"),
    Case(["levrek", "limon", "zeytinyağı"], r"levrek"),
    Case(["karides", "tereyağı", "sarımsak"], r"karides"),
    Case(["semizotu", "yoğurt", "sarımsak"], r"semizot|pirpirim"),
    Case(["enginar", "bezelye", "havuç"], r"enginar"),
    Case(["patlıcan", "biber", "domates", "yoğurt"],
         r"şakşuka|közleme|babagannuş|patlıcan ezme|söğürme|ali ?nazik|patlıcan salata|yoğurtlu patlıcan|"
         r"patlıcanlı yoğurt"),
    Case(["nohut", "tahin", "limon"], r"humus|falafel|topik"),
    Case(["yeşil mercimek", "bulgur", "soğan"],
         r"mercimekli bulgur|bulgurlu mercimek|mercimek köfte|mercimekli pilav|malhıta|mahluta"),
    Case(["kıyma", "yufka", "soğan"],
         r"kıymalı.*(böre|gözleme)|(böre|gözleme).*kıyma|çiğ böre|kol böre|su böre|talaş|avcı böre|"
         r"karnıyarık böre|sembusek|samsa|patlıcan böre"),
    Case(["un", "maya", "beyaz peynir"],
         r"\bpide|poğaça|\baçma\b|pişi|bazlama|gözleme|katmer|peynirli (ekme|çöre)"),
    Case(["kaşar peynir", "sucuk", "yumurta"],
         r"sucuklu (yumurta|tost|pide|omlet|menemen|böre|poğaça|pizza)|tost|omlet|menemen"),
    Case(["irmik", "süt", "şeker"], r"irmik|revani|muhallebi|kalbura|izmir bombası|şekerpare"),
    Case(["ceviz", "yufka", "şeker"], r"baklava|sarığı|burma|bülbül yuvası|saray sarması"),
    Case(["kakao", "un", "yumurta", "şeker"],
         r"çikolata|kakao|brownie|browni|sufle|profiterol|\bkek\b|\bpasta\b|islak"),
    Case(["mantar", "krema", "makarna"], r"makarna|fettuccine|penne|spagetti|linguine|lazanya|\berişte\b"),
    Case(["ıspanak", "yumurta", "beyaz peynir"], r"ıspana(k|ğ)"),
    Case(["kabak", "kıyma", "pirinç"], r"kabak dolma|kıymalı kabak|kabak sarma|kabak yemeğ|etli kabak"),
    Case(["biber", "kıyma", "pirinç"], r"biber dolma|etli dolma|kıymalı dolma|dolmalık biber|etli biber"),
    Case(["pırasa", "kıyma"], r"pırasa"),
    Case(["kereviz", "portakal", "havuç"], r"kereviz"),
    Case(["bezelye", "patates", "havuç"], r"bezelye|garnitür|türlü"),
    Case(["mısır un", "tereyağı", "peynir"], r"kuymak|mıhlama|muhlama|mısır ekme"),
    Case(["bulgur", "kıyma", "ceviz"], r"içli köfte|oruk|kibe|irok|analı kızlı|yuvalama"),
    Case(["süt", "nişasta", "şeker"],
         r"muhallebi|kazandibi|tavuk ?göğs|supangle|puding|keşkül|dilber|sütlü nuriye|süt dilimi|güllaç|"
         r"pelte|krem karamel|magnolia"),
    Case(["tarhana", "tereyağı"], r"tarhana"),
    Case(["uskumru", "soğan"], r"uskumru|çiroz|palamut|fırında balık|balık buğulama|alabalık|istavrit|hamsi"),
    Case(["ahtapot", "limon"], r"ahtapot"),
    Case(["kırmızı biber", "ceviz", "galeta un"], r"muhammara|acuka|biber ezme|cevizli biber"),
    Case(["havuç", "yoğurt", "sarımsak"],
         r"havuç tarator|yoğurtlu havuç|havuçlu yoğurt|havuç salata|havuç meze|tarator"),
    Case(["kuzu", "patates", "soğan"], r"kuzu|tandır|etli güveç|et haşlama|tas kebab|orman kebab"),
    Case(["kıyma", "patates", "kaşar peynir"],
         r"patates (oturtma|graten|musakka|dizme|köfte)|patatesli (köfte|oturtma|musakka|graten|kıymalı)|"
         r"kıymalı (rulo )?patates|köfte patates|patates köfte"),
    Case(["arpa şehriye", "tavuk", "domates"], r"arpa şehriye|tavuk suyu|tavuklu (pilav|şehriye)|şehriyeli tavuk"),
    Case(["kıyma", "patlıcan", "biber"],
         r"karnı ?yarık|musakka|patlıcan kebab|islim|ali ?nazik|oturtma|kıymalı patlıcan|patlıcan dolma|"
         r"hünkar|beğendi"),
    Case(["yumurta", "patates", "un"],
         r"patates (köfte|mücver|kroket|pişi|top|börek)|mücver|kaygana|"
         r"patatesli (pişi|börek|gözleme|poğaça|omlet|lokma|top|mücver)"),
    Case(["pirinç", "kıyma", "soğan", "üzüm"],
         r"iç pilav|perde pilav|kıymalı pilav|etli pilav|özbek|ali paşa|etli dolma|lahana (dolma|sarma)|"
         r"biber dolma|kabak dolma|etli yaprak"),
]

# 1) Arama yöntemleri: her yöntem üç ayarla çalıştırılır
#    sadece benzerlik: sonuçlar yalnızca modelin benzerlik puanıyla sıralanır (modelin kendi başarısı)
#    eski ağırlıklar : karma skor + nadirlik + yumuşak eksik cezası + çeşitlilik, 0.4/0.35/0.25/0.25
#    tam sistem      : yöntemin ayarlanmış ağırlıkları + ana malzeme cezası (uygulamadaki hali)
SIM_ONLY = Weights(sim=1.0, cov=0.0, miss=0.0, div=0.0, idf=False, pantry=False)
FULL = Weights()   # eski (tüm yöntemler için ortak) ağırlıklar
GEMINI_MODELS = ["gemini-embedding-001", "gemini-embedding-2"]

# 2) Sıralama özelliklerinin etkisi (her satır bir öncekine bir özellik ekler; yerel MiniLM ile)
ABLATION: list[tuple[str, str, Weights]] = [
    ("Sadece anlamsal benzerlik", "embedding", SIM_ONLY),
    ("Karma skor (eski sistem)", "embedding", Weights(div=0.0, idf=False, pantry=False)),
    ("+ nadirlik ağırlığı (IDF)", "embedding", Weights(div=0.0, idf=True, pantry=False)),
    ("+ yumuşak eksik cezası", "embedding", Weights(div=0.0, idf=True, pantry=True)),
    ("+ çeşitlilik", "embedding", FULL),
    ("+ ayarlanmış ağırlıklar ve ana malzeme cezası", "embedding", search_only_weights("embedding")),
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


def _run(rec: Recommender, method: str, weights: Weights, test_set: list[Case]) -> tuple[list, list, list]:
    rows, times, cases = [], [], []
    # Isınma: modelin yüklenmesi (~20 sn) ve bağlantı kurulumu süreye sayılmasın
    rec.search(["domates"], method=method, weights=weights, top_k=1)
    llm.embed_query.cache_clear()   # süre ölçümü her ayarda Gemini isteğini de içersin
    for case in test_set:
        t0 = time.perf_counter()
        results = rec.search(case.ingredients, method=method, weights=weights, top_k=TOP_K)
        times.append(time.perf_counter() - t0)
        m = _metrics(case, results)
        rows.append(m)
        cases.append((case, results, m))
    return rows, times, cases


def evaluate(rec: Recommender, configs: list[tuple[str, str, Weights]],
             test_set: list[Case] = TEST_SET) -> tuple[list[dict], dict[str, list]]:
    summary, details = [], {}
    for name, method, weights in configs:
        for attempt in range(2):
            try:
                rows, times, cases = _run(rec, method, weights, test_set)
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


def _case_lines(details: list) -> list[str]:
    lines = []
    for case, results, m in details:
        lines.append(f"**{', '.join(case.ingredients)}** — isabet {m['p5']:.0%}, malzeme kapsama {m['ing_cov']:.0%}")
        for r in results[:TOP_K]:
            mark = "✓" if case.is_relevant(r) else "✗"
            lines.append(f"- {mark} {r['title']} · kullanılan: {', '.join(r['matched_user'])}")
        lines.append("")
    return lines


def _report(methods: list[tuple[str, str]], cmp_summary: list[dict], cmp_details: dict[str, list],
            hold_summary: list[dict], hold_details: dict[str, list],
            abl_summary: list[dict], abl_details: dict[str, list], rec: Recommender) -> str:
    lines = [
        "# Değerlendirme sonuçları",
        "",
        f"Veritabanı: {len(rec.df):,} tarif · ayar seti: {len(TEST_SET)} sorgu · ölçüm seti: "
        f"{len(HOLDOUT_SET)} sorgu · her sorguda ilk {TOP_K} sonuç değerlendirildi. "
        "Komut: `python -m src.evaluate`".replace(",", "."),
        "",
        "Bir sonuç, başlığı sorgu için elle belirlenen beklenen yemeklerden biriyse (ör. "
        "\"kıyma, patlıcan\" → karnıyarık, musakka…) **ilgili** sayılır. Sıralama ağırlıkları "
        "**ayar setinde** seçildi (`python -m src.tune`); **ölçüm seti** bu seçimde hiç kullanılmadı, "
        "sistemin görmediği sorgulardaki başarısını gösterir.",
        "",
        "## 1. Arama yöntemlerinin karşılaştırması",
        "",
        "Her yöntem üç ayarla çalıştırıldı. **Sadece benzerlik:** sonuçlar yalnızca yöntemin benzerlik "
        "puanıyla sıralanır, yöntemin kendi başarısını gösterir. **Eski ağırlıklar:** karma skor "
        "(0,4 / 0,35 / 0,25), nadirlik ağırlığı, yumuşak eksik cezası ve çeşitlilik (0,25); tüm "
        "yöntemlerde aynı. **Tam sistem:** yöntemin ayarlanmış ağırlıkları ve ana malzeme cezası; "
        "uygulamadaki hali budur. Embedding yöntemlerinde adaylara TF-IDF'in en iyi 300 adayı da "
        "eklenir. Gemini'nin süresi internet üzerinden yapılan isteği de içerir.",
        "",
        f"### 1a. Ölçüm seti ({len(HOLDOUT_SET)} sorgu, ağırlık seçiminde kullanılmadı)",
        "",
        *_table(hold_summary),
        "",
        f"### 1b. Ayar seti ({len(TEST_SET)} sorgu, ağırlıklar bu sette seçildi)",
        "",
        *_table(cmp_summary),
        "",
        "### Sorgu bazında isabet@5 (ayar seti, tam sistem)",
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
        "Ayar seti yerel MiniLM embedding'iyle, her satırda bir özellik eklenerek çalıştırıldı.",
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
        f"## 3. Sorgu bazında sonuçlar: ölçüm seti (varsayılan sistem: {rec.methods[rec.default_method]})",
        "",
    ]
    default_method = rec.default_method
    if default_method == "gemini":   # karşılaştırmada Gemini modelleri adıyla ölçülür
        default_method = f"gemini:{config.GEMINI_EMBED_MODEL}"
    default = next((f"{label} · tam sistem" for label, m in methods if m == default_method), None)
    lines += _case_lines(hold_details.get(default, []))
    lines += [f"## 4. Sorgu bazında sonuçlar: ayar seti (varsayılan sistem)", ""]
    lines += _case_lines(cmp_details.get(default, []))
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
    unknown = [u for c in TEST_SET + HOLDOUT_SET for u in c.ingredients
               if not any(u == n or u in n.split() or set(u.split()) <= set(n.split())
                          for n in rec._recipes_by_name)]
    if unknown:
        print("Uyarı: veri setinde hiç geçmeyen test malzemeleri:", sorted(set(unknown)))
    methods = search_methods(rec)
    configs = [(f"{label} · {mode}", method, weights)
               for label, method in methods
               for mode, weights in (("sadece benzerlik", SIM_ONLY), ("eski ağırlıklar", FULL),
                                     ("tam sistem", search_only_weights(method)))]
    hold_summary, hold_details = evaluate(rec, configs, HOLDOUT_SET)
    _print("Arama yöntemleri · ölçüm seti", hold_summary)
    cmp_summary, cmp_details = evaluate(rec, configs, TEST_SET)
    _print("Arama yöntemleri · ayar seti", cmp_summary)
    available = {m for _, m in methods}
    abl_summary, abl_details = evaluate(rec, [c for c in ABLATION if c[1] in available])
    _print("Sıralama özellikleri (yerel MiniLM, ayar seti)", abl_summary)
    out = config.ROOT / "reports" / "degerlendirme.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(_report(methods, cmp_summary, cmp_details, hold_summary, hold_details,
                           abl_summary, abl_details, rec), encoding="utf-8")
    print(f"\nRapor: {out}")


if __name__ == "__main__":
    main()
