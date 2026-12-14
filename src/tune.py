"""Sıralama ağırlıklarının her arama yöntemi için ayarlanması (ağırlık taraması).

Ezberlemeyi önlemek için test sorguları ikiye ayrılır (bkz. src/evaluate.py):
  Ayar seti   (TEST_SET, 25 sorgu)    : ağırlıklar bu sette denenip en iyisi seçilir.
  Ölçüm seti  (HOLDOUT_SET, 38 sorgu) : seçilen ağırlıklar bu sette, hiç görmediği sorgularla ölçülür.

Her sorgu için adaylar ve özellikleri (benzerlik, kapsama, eksik oranı) bir kez hesaplanır;
sonra her ağırlık kombinasyonu bu özelliklerle yeniden puanlanır. Gemini her sorgu için
yalnızca bir kez çağrılır (sorgu vektörü önbellekte kalır).

Çalıştırma:   python -m src.tune
Çıktı:        reports/agirlik_ayari.md
"""
import itertools
import sys

import numpy as np

from . import config
from .evaluate import HOLDOUT_SET, TEST_SET, TOP_K, Case, search_methods
from .ingredients import is_pantry
from .recommender import MethodUnavailable, Recommender, Weights, default_weights

# Benzerlik ağırlığı 1'e sabit; diğerleri ona göre (skorun sırası ölçekten bağımsızdır).
# Eski varsayılan (0.4 / 0.35 / 0.25 / 0.25) bu ölçekte 1 / 0.875 / 0.625 / 0.625'tir ve taramada vardır.
GRID = {
    "cov": [0.0, 0.25, 0.5, 0.875, 1.5],
    "miss": [0.0, 0.25, 0.625, 1.0],
    "div": [0.0, 0.3, 0.625, 1.0],
    "key": [0.0, 0.25, 0.5, 1.0],
}


def features(rec: Recommender, cases: list[Case], method: str) -> list[tuple[Case, list[dict], dict, str | None]]:
    """Her sorgunun tüm adayları (ağırlıktan bağımsız özellikleriyle)."""
    out = []
    for case in cases:
        results = rec.search(case.ingredients, method=method, weights=Weights(div=0.0, key=0.0), top_k=0)
        weight = {u: 1.0 + rec.idf(u) for u in case.ingredients}
        key_ing = max(case.ingredients, key=rec.idf) if len(case.ingredients) > 1 else None
        out.append((case, results, weight, key_ing))
    return out


def score_all(feats: list, w: Weights) -> dict:
    """Verilen ağırlıklarla her sorgunun ilk 5'i ve ortalama metrikler."""
    p5, hit1, ing_cov, use, to_buy = [], [], [], [], []
    for case, results, weight, key_ing in feats:
        if not results:
            for metric in (p5, hit1, ing_cov, use, to_buy):
                metric.append(0.0)
            continue
        sim = np.array([r["similarity"] for r in results])
        cov = np.array([r["coverage"] for r in results])
        miss = np.array([r["missing_ratio"] for r in results])
        no_key = np.array([key_ing is not None and key_ing not in r["matched_user"] for r in results])
        scores = w.sim * sim + w.cov * cov - w.miss * miss - w.key * no_key
        order = np.argsort(-scores, kind="stable")
        ranked = [{**results[i], "score": float(scores[i])} for i in order[: max(TOP_K * 5, 50)]]
        top = Recommender._diversify(ranked, weight, w.div, TOP_K)
        p5.append(sum(case.is_relevant(r) for r in top) / TOP_K)
        hit1.append(float(case.is_relevant(top[0])))
        ing_cov.append(len({u for r in top for u in r["matched_user"]}) / len(case.ingredients))
        use.append(np.mean([len(r["matched_user"]) / len(case.ingredients) for r in top]))
        to_buy.append(np.mean([sum(not is_pantry(m) for m in r["missing"]) for r in top]))
    return {name: float(np.mean(v)) for name, v in
            (("p5", p5), ("hit1", hit1), ("ing_cov", ing_cov), ("use", use), ("to_buy", to_buy))}


def normalized(w: Weights) -> Weights:
    """Arayüzdeki 0-1 kaydırıcılara sığsın diye sim + cov + miss = 1 olacak şekilde ölçekler (0.05 adım)."""
    total = w.sim + w.cov + w.miss

    def r(x: float) -> float:
        return round(round(x / total / 0.05) * 0.05, 2)
    return Weights(sim=r(w.sim), cov=r(w.cov), miss=r(w.miss), div=r(w.div), key=r(w.key))


def tune(rec: Recommender, method: str) -> dict:
    tune_feats = features(rec, TEST_SET, method)
    hold_feats = features(rec, HOLDOUT_SET, method)
    trials = []
    for cov, miss, div, key in itertools.product(*GRID.values()):
        w = Weights(sim=1.0, cov=cov, miss=miss, div=div, key=key)
        trials.append((score_all(tune_feats, w), w))
    # En yüksek isabet@5; eşitlikte ilk sonuç, sonra malzeme kapsama, sonra eski ağırlıklara en yakın olan
    old = Weights()
    ref = Weights(sim=1.0, cov=old.cov / old.sim, miss=old.miss / old.sim, div=old.div / old.sim, key=0.0)

    def distance(w: Weights) -> float:
        return sum(abs(getattr(w, k) - getattr(ref, k)) for k in GRID)

    trials.sort(key=lambda t: (-t[0]["p5"], -t[0]["hit1"], -t[0]["ing_cov"], distance(t[1])))
    best = normalized(trials[0][1])
    # Karşılaştırma için: eski ağırlıklardan daha fazla eksik malzeme gerektirmeyen en iyi kombinasyon
    old_tune = score_all(tune_feats, old)
    frugal = next((normalized(w) for m, w in trials if m["to_buy"] <= old_tune["to_buy"] + 1e-9), old)
    return {
        "best": best,
        "old": old,
        "old_tune": old_tune,
        "old_hold": score_all(hold_feats, old),
        "best_tune": score_all(tune_feats, best),
        "best_hold": score_all(hold_feats, best),
        "frugal": frugal,
        "frugal_tune": score_all(tune_feats, frugal),
        "frugal_hold": score_all(hold_feats, frugal),
        "current": default_weights(method),
        "top": [(m, normalized(w)) for m, w in trials[:5]],
        "n_trials": len(trials),
    }


def _w(w: Weights) -> str:
    return f"{w.sim:.2f} / {w.cov:.2f} / {w.miss:.2f} / {w.div:.2f} / {w.key:.2f}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rec = Recommender()
    lines = [
        "# Sıralama ağırlıklarının ayarı",
        "",
        f"Veritabanı: {len(rec.df):,} tarif. ".replace(",", ".")
        + f"Ayar seti: {len(TEST_SET)} sorgu (ağırlıklar burada seçildi) · "
        f"ölçüm seti: {len(HOLDOUT_SET)} sorgu (seçilen ağırlıklar burada, hiç görmediği sorgularla "
        "ölçüldü). Komut: `python -m src.tune`",
        "",
        "Ağırlıklar: benzerlik / kapsama / eksik cezası / çeşitlilik / ana malzeme cezası. "
        f"Her yöntem için {len(list(itertools.product(*GRID.values())))} kombinasyon denendi.",
        "",
        "- **Yeni (seçilen):** ayar setinde isabet@5'i en yüksek olan (eşitlikte ilk sonuç, malzeme "
        "kapsama, sonra eski ağırlıklara yakınlık). Uygulama bunu kullanır (src/recommender.py, METHOD_WEIGHTS).",
        "- **Eksik artmadan en iyi:** eski ağırlıklardan daha fazla eksik malzeme gerektirmeyen "
        "kombinasyonlar arasında en isabetlisi (karşılaştırma için).",
        "",
        "| Yöntem | Ağırlıklar | İsabet@5 (ayar) | İsabet@5 (ölçüm) | İlk sonuç (ölçüm) | Malzeme kapsama@5 (ölçüm) | "
        "Ort. malzeme kullanımı (ölçüm) | Alınacak eksik (ölçüm) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for label, method in search_methods(rec):
        try:
            res = tune(rec, method)
        except MethodUnavailable as e:
            print(f"Atlandı ({label}): {e}")
            continue
        for name, w, t, h in (("eski", res["old"], res["old_tune"], res["old_hold"]),
                              ("yeni (seçilen)", res["best"], res["best_tune"], res["best_hold"]),
                              ("eksik artmadan en iyi", res["frugal"], res["frugal_tune"], res["frugal_hold"])):
            row = (f"| {label} · {name} | {_w(w)} | {t['p5']:.0%} | {h['p5']:.0%} | {h['hit1']:.0%} | "
                   f"{h['ing_cov']:.0%} | {h['use']:.0%} | {h['to_buy']:.2f} |")
            lines.append(row)
            print(row)
        print(f"  {label}: {res['n_trials']} kombinasyon denendi; ilk 5:")
        for m, w in res["top"]:
            print(f"    {_w(w)}  ayar isabet@5 {m['p5']:.0%}, ilk sonuç {m['hit1']:.0%}, "
                  f"alınacak eksik {m['to_buy']:.2f}")
    out = config.ROOT / "reports" / "agirlik_ayari.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nRapor: {out}")


if __name__ == "__main__":
    main()
