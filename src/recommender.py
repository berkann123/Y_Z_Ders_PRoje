"""Vektörleştirme + benzerlik + karma sıralama.

Skor = w_sim * benzerlik + w_cov * kapsama - w_miss * eksik_oranı
  benzerlik   : sorgu ile tarif vektörü arasındaki kosinüs benzerliği
  kapsama     : kullanıcının malzemelerinden tarifte geçenlerin ağırlıklı oranı (0-1).
                Ağırlık = nadirlik (IDF): az tarifte geçen "enginar", her yerde geçen
                "limon"dan daha çok puan getirir.
  eksik_oranı : tarifin temel malzemelerinden kullanıcıda olmayanların oranı (0-1).
                Soğan, sarımsak gibi evde genelde bulunanlar 0.3 malzeme sayılır.
  ana malzeme : yazılanların en nadirini kullanmayan tarif ayrıca w_key kadar ceza alır.
Ağırlıklar yönteme göre değişir (METHOD_WEIGHTS).
Sıralama: skorlar hesaplandıktan sonra listede henüz kullanılmamış bir malzemeni
kullanan tariflere w_div oranında bonus verilerek sonuçlar çeşitlendirilir.
"""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from . import config, llm
from .categories import NAMES
from .ingredients import PANTRY_WEIGHT, is_pantry, is_staple, matches
from .preprocess import embedding_text, gemini_inputs


@lru_cache(maxsize=20000)
def _pantry(name: str) -> bool:
    return is_pantry(name)

METHODS = {"tfidf": "TF-IDF (kelime tabanlı)", "embedding": "Embedding – yerel (MiniLM)",
           "gemini": "Embedding – Gemini"}
# Test setinde en isabetli yöntem Gemini embedding oldu (bkz. reports/degerlendirme.md).
# Gemini anahtarı ya da indeksi yoksa TF-IDF kullanılır (bkz. Recommender.default_method).
DEFAULT_METHOD = "gemini"


class MethodUnavailable(RuntimeError):
    """Seçilen arama yöntemi şu an çalışmıyor (ör. Gemini'ye ulaşılamadı)."""


@dataclass
class Weights:
    sim: float = 0.4
    cov: float = 0.35
    miss: float = 0.25
    div: float = 0.25   # listede henüz kullanılmamış malzemeni kullanan tarife verilen bonus
    key: float = 0.0    # ana malzemeni (yazdıklarının en nadiri) kullanmayan tarife ceza
    idf: bool = True     # kapsamada nadirlik ağırlığı (kapatılırsa her malzeme eşit sayılır)
    pantry: bool = True  # soğan, sarımsak gibi eksikler hafif sayılsın mı
    rerank: bool = False  # Gemini yönteminde ilk sonucu, en iyi adaylar arasından Gemini seçsin mi


# Her yöntemin kendi ağırlıkları: test setinin ayar kısmında taranıp seçildi,
# ayrı ölçüm setinde doğrulandı (bkz. python -m src.tune, reports/agirlik_ayari.md).
# Listede olmayan yöntem Weights() varsayılanlarını kullanır.
METHOD_WEIGHTS: dict[str, Weights] = {
    # TF-IDF: 1000 tarif testi ve etiketli sorgular birlikte ayarlandı (src.tarif_testi);
    # görmediği yarılarda Bulma@5 %92,6 -> %94,2, İsabet@5 %46,8 -> %47,4, ilk sonuç %71 -> %76.
    "tfidf": Weights(sim=0.32, cov=0.48, miss=0.2, div=0.3, key=0.16),
    "embedding": Weights(sim=0.45, cov=0.25, miss=0.3, div=0.3, key=0.25),
    # Gemini'nin benzerliği tek başına en isabetlisi: kapsama ve eksik cezası isabeti düşürdü.
    # İlk sonucu Gemini seçer (ilk sonuç doğruluğu %86 -> %92, 63 sorgu).
    "gemini": Weights(sim=1.0, cov=0.0, miss=0.0, div=0.6, key=0.0, rerank=True),
}


def default_weights(method: str) -> Weights:
    """Yöntemin varsayılan ağırlıkları ("gemini:<model>" da Gemini'ninkileri alır)."""
    return METHOD_WEIGHTS.get(method.split(":")[0], Weights())


@dataclass
class Filters:
    group: str | None = None        # ör. "Çorba"; None = hepsi
    max_minutes: int | None = None  # toplam süre üst sınırı; None = sınırsız
    tag: str | None = None          # ör. "yöresel": yalnızca bu etiketi taşıyan tarifler (her kategoriden)

    def mask(self, df: pd.DataFrame) -> np.ndarray:
        m = np.ones(len(df), dtype=bool)
        if self.group:
            m &= (df["group"] == self.group).to_numpy()
        if self.tag:
            m &= df["tags"].map(lambda tags: self.tag in tags).to_numpy(dtype=bool)
        if self.max_minutes:
            # Süresi bilinmeyen tarifler, süre filtresi seçildiyse gösterilmez
            m &= (df["total_min"] <= self.max_minutes).fillna(False).to_numpy()
        return m


class Recommender:
    def __init__(self):
        if not config.RECIPES_PATH.exists():
            raise FileNotFoundError("Henüz işlenmiş tarif yok. Tarifleri data/recipes/ klasörüne ekleyip "
                                    "`python -m src.preprocess` çalıştırın.")
        self.df: pd.DataFrame = pd.read_pickle(config.RECIPES_PATH)
        tfidf = joblib.load(config.TFIDF_PATH)
        self.vectorizer, self.tfidf_matrix = tfidf["vectorizer"], tfidf["matrix"]
        self.embeddings = np.load(config.EMB_PATH) if config.EMB_PATH.exists() else None
        if self.embeddings is not None and len(self.embeddings) != len(self.df):
            raise RuntimeError("Embedding indeksi tarif verisiyle uyuşmuyor; "
                               "`python -m src.preprocess --embeddings` ile yeniden kurun.")
        # Nadirlik ağırlığı için: malzeme adı -> içinde geçtiği tarifler
        self._recipes_by_name: dict[str, set[int]] = defaultdict(set)
        for i, core in enumerate(self.df["core"]):
            for name in core:
                self._recipes_by_name[name].add(i)
        self._idf_cache: dict[str, float] = {}
        self._embedder = None   # embedding modeli yalnızca o yöntem seçilince yüklenir (~20 sn)
        self._gemini: dict[str, np.ndarray | None] = {}

    def gemini_index(self, model: str) -> np.ndarray | None:
        """Modelin Gemini embedding indeksi; yoksa ya da eski tariflere aitse None."""
        if model not in self._gemini:
            path, index = config.gemini_emb_path(model), None
            if path.exists():
                data = np.load(path)
                if data["texts"].tolist() == gemini_inputs(self.df, model):
                    index = data["emb"]
            self._gemini[model] = index
        return self._gemini[model]

    @property
    def methods(self) -> dict[str, str]:
        """Arayüzde seçilebilen yöntemler (kurulu indeksi olanlar)."""
        out = {"tfidf": METHODS["tfidf"]}
        if self.embeddings is not None:
            out["embedding"] = METHODS["embedding"]
        if llm.available() and self.gemini_index(config.GEMINI_EMBED_MODEL) is not None:
            out["gemini"] = f"{METHODS['gemini']} ({config.GEMINI_EMBED_MODEL})"
        return out

    @property
    def default_method(self) -> str:
        """Varsayılan yöntem kuruluysa o, değilse TF-IDF."""
        return DEFAULT_METHOD if DEFAULT_METHOD in self.methods else "tfidf"

    @staticmethod
    def _gemini_model(method: str) -> str | None:
        """"gemini" -> ayarlardaki model; "gemini:<model>" -> o model (karşılaştırma için)."""
        if method == "gemini":
            return config.GEMINI_EMBED_MODEL
        return method.split(":", 1)[1] if method.startswith("gemini:") else None

    @property
    def groups(self) -> list[str]:
        """Tarifi olan kategoriler, tanımlandıkları sırayla."""
        present = set(self.df["group"])
        return [g for g in NAMES if g in present]

    def idf(self, ingredient: str) -> float:
        """Nadirlik ağırlığı: log(N / malzemeyi içeren tarif sayısı).
        Örn. limon ~2, enginar ~5. Hiç geçmeyen malzeme en yüksek ağırlığı alır."""
        if ingredient not in self._idf_cache:
            recipes = set()
            for name, idx in self._recipes_by_name.items():
                if matches(ingredient, name):
                    recipes |= idx
            self._idf_cache[ingredient] = float(np.log((len(self.df) + 1) / (len(recipes) + 1)))
        return self._idf_cache[ingredient]

    # -- Vektörleştirme + benzerlik -------------------------------------------
    def _similarities(self, ingredients: list[str], method: str) -> np.ndarray:
        if model := self._gemini_model(method):
            index = self.gemini_index(model)
            if index is None:
                raise MethodUnavailable(f"{model} indeksi yok; `python -m src.preprocess --gemini {model}`")
            try:
                q = llm.embed_query(embedding_text("", ingredients), model)
            except Exception as e:  # noqa: BLE001 - kota, ağ ya da anahtar hatası
                raise MethodUnavailable(f"Gemini'ye ulaşılamadı ({type(e).__name__}: {str(e)[:100]})") from e
            return index @ q
        if method == "embedding":
            if self._embedder is None:
                from sentence_transformers import SentenceTransformer
                self._embedder = SentenceTransformer(config.EMBED_MODEL)
            q = self._embedder.encode([embedding_text("", ingredients)], normalize_embeddings=True)
            return self.embeddings @ q[0]
        q = self.vectorizer.transform([" ".join(ingredients)])
        # TF-IDF vektörleri L2 normlu olduğu için nokta çarpım = kosinüs benzerliği
        return (self.tfidf_matrix @ q.T).toarray().ravel()

    # -- Sıralama --------------------------------------------------------------
    def search(self, user: list[str], method: str | None = None, weights: Weights | None = None,
               filters: Filters | None = None, top_k: int = config.TOP_K,
               n_candidates: int = 300) -> list[dict]:
        method = method or self.default_method
        w = weights or default_weights(method)
        user = list(dict.fromkeys(u for u in user if u))
        if not user:
            return []
        allowed = (filters or Filters()).mask(self.df)
        n = min(n_candidates, int(allowed.sum()))

        def top_n(scores: np.ndarray) -> np.ndarray:
            return np.argsort(-np.where(allowed, scores, -np.inf))[:n]

        sims = self._similarities(user, method)
        cand_idx = top_n(sims)
        if method != "tfidf":
            # Hibrit aday seçimi: anlamsal benzerliğin kaçırdığı, malzemesi birebir
            # tutan tarifleri (ör. "yumurta, domates, biber" -> menemen) kelime
            # tabanlı TF-IDF adaylarından ekle.
            kw_idx = top_n(self._similarities(user, "tfidf"))
            cand_idx = np.unique(np.concatenate([cand_idx, kw_idx]))

        # 1 + idf: nadir malzeme daha değerli, ama yumurta gibi yaygın malzemeler de sıfırlanmasın
        weight = {u: 1.0 + self.idf(u) if w.idf else 1.0 for u in user}
        total_weight = sum(weight.values()) or 1.0
        # Ana malzeme: yazılanların en nadiri ("lahana, pirinç, kıyma" -> lahana)
        key_ing = max(user, key=self.idf) if w.key and len(user) > 1 else None

        def miss_weight(r: str) -> float:
            return PANTRY_WEIGHT if w.pantry and _pantry(r) else 1.0

        results = []
        for i in cand_idx:
            row = self.df.iloc[i]
            core = row["core"]
            matched_user = [u for u in user if any(matches(u, r) for r in core)]
            if not matched_user:
                continue  # malzemelerinden hiçbirini kullanmayan tarif önerilmez
            missing = [r for r in core
                       if not is_staple(r) and not any(matches(u, r) for u in user)]
            essential = [r for r in core if not is_staple(r)] or core
            coverage = sum(weight[u] for u in matched_user) / total_weight
            miss_ratio = (sum(miss_weight(r) for r in missing)
                          / sum(miss_weight(r) for r in essential))
            score = w.sim * float(sims[i]) + w.cov * coverage - w.miss * miss_ratio
            if key_ing is not None and key_ing not in matched_user:
                score -= w.key
            # Eksik listesinde önce gerçekten alınması gerekenler, sonra evde olabilecekler
            missing.sort(key=_pantry)
            results.append({
                "id": row["id"], "title": row["title"], "group": row["group"],
                "tags": row["tags"], "note": row["note"], "ingredients": row["ingredients"],
                "steps": row["steps"], "core": core,
                "total_min": None if pd.isna(row["total_min"]) else int(row["total_min"]),
                "servings": None if pd.isna(row["servings"]) else int(row["servings"]),
                "similarity": float(sims[i]), "coverage": coverage,
                "missing_ratio": miss_ratio, "matched_user": matched_user,
                "missing": missing, "missing_pantry": [r for r in missing if _pantry(r)],
                "score": score,
            })
        results.sort(key=lambda r: r["score"], reverse=True)
        ranked = self._diversify(results, weight, w.div, top_k or len(results))
        if w.rerank and self._gemini_model(method) and ranked:
            ranked = self._llm_first(user, results[:config.RERANK_N], ranked)
        return ranked

    @staticmethod
    def _llm_first(user: list[str], head: list[dict], ranked: list[dict]) -> list[dict]:
        """Skoru en iyi adayları Gemini'ye sıralatır; Gemini'nin 1. seçtiği tarif listenin başına
        geçer, gerisi skor sırasıyla kalır. Testte ilk 5'in tamamını Gemini'ye bırakmak isabeti
        artırmadı, ilk sonucu ise belirgin iyileştirdi (bkz. reports/degerlendirme.md).
        Gemini'ye ulaşılamazsa liste değişmez, arama çökmez."""
        try:
            order = llm.rerank(user, [(r["title"], [c for c in r["core"] if not is_staple(c)] or r["core"])
                                      for r in head])
        except Exception:  # noqa: BLE001 - kota, ağ ya da bozuk cevap: skor sırası kullanılır
            return ranked
        first = head[order[0]]
        first["llm_rank"] = 1   # arayüzde "Gemini sırası" olarak gösterilir
        first["new_ingredients"] = []
        first.setdefault("rank_score", first["score"])
        rest = [r for r in ranked if r is not first]
        return [first] + rest[:len(ranked) - 1]

    @staticmethod
    def _diversify(results: list[dict], weight: dict[str, float], bonus: float,
                   k: int) -> list[dict]:
        """Sonuçları sırayla seçer; listede henüz hiçbir tarifin kullanmadığı bir
        malzemeni kullanan tarife (malzemenin ağırlığı oranında) bonus verir.
        Örn. "brokoli, limon, enginar, havuç": ilk sıralar brokoliyle dolunca, enginarlı
        bir tarif öne çıkar. Tüm malzemeleri kullanan tarifler varsa sıra değişmez."""
        total = sum(weight.values()) or 1.0
        pool = results[: max(k * 5, 50)]   # yalnızca en iyi adaylar arasında
        covered: set[str] = set()
        chosen = []
        while pool and len(chosen) < k:
            def gain(r: dict) -> float:
                if not chosen:   # ilk sonuç yalnızca skora göre seçilir
                    return 0.0
                return bonus * sum(weight[u] for u in r["matched_user"] if u not in covered) / total
            j = max(range(len(pool)), key=lambda j: pool[j]["score"] + gain(pool[j]))
            r = pool.pop(j)
            r["rank_score"] = r["score"] + gain(r)
            # Önceki tariflerde olmayan, bu tarifle listeye giren malzemeler (arayüzde gösterilir)
            r["new_ingredients"] = [u for u in r["matched_user"] if u not in covered] if chosen else []
            covered.update(r["matched_user"])
            chosen.append(r)
        return chosen
