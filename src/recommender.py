"""Vektörleştirme + benzerlik + karma sıralama.

Skor = w_sim * benzerlik + w_cov * kapsama - w_miss * eksik_oranı
  benzerlik   : sorgu ile tarif vektörü arasındaki kosinüs benzerliği
  kapsama     : kullanıcının malzemelerinden kaçı tarifte geçiyor (0-1)
  eksik_oranı : tarifin temel malzemelerinden kaçı kullanıcıda yok (0-1)
"""
from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd

from . import config
from .ingredients import clean_ingredient, is_staple, matches
from .preprocess import embedding_text

METHODS = {"tfidf": "TF-IDF (kelime tabanlı)", "embedding": "Embedding (anlamsal)"}


@dataclass
class Weights:
    sim: float = 0.4
    cov: float = 0.35
    miss: float = 0.25


class Recommender:
    def __init__(self):
        if not config.RECIPES_PATH.exists():
            raise FileNotFoundError("Önce `python -m src.preprocess` çalıştırılmalı.")
        self.df: pd.DataFrame = pd.read_pickle(config.RECIPES_PATH)
        tfidf = joblib.load(config.TFIDF_PATH)
        self.vectorizer, self.tfidf_matrix = tfidf["vectorizer"], tfidf["matrix"]
        self.embeddings = np.load(config.EMB_PATH) if config.EMB_PATH.exists() else None
        self._embedder = None
        if self.embeddings is not None:
            # Modeli uygulama açılırken bir kere yükle; ilk sorgu beklemesin
            from sentence_transformers import SentenceTransformer
            self._embedder = SentenceTransformer(config.EMBED_MODEL)

    @property
    def methods(self) -> dict[str, str]:
        return {k: v for k, v in METHODS.items() if k == "tfidf" or self.embeddings is not None}

    # -- Vektörleştirme + benzerlik -------------------------------------------
    def _similarities(self, ingredients: list[str], method: str) -> np.ndarray:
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
    def search(self, user_en: list[str], method: str | None = None, weights: Weights | None = None,
               top_k: int = config.TOP_K, n_candidates: int = 300) -> list[dict]:
        w = weights or Weights()
        method = method or ("embedding" if self.embeddings is not None else "tfidf")
        user =[c for c in (clean_ingredient(x) for x in user_en) if c]
        if not user:
            return []
        sims = self._similarities(user, method)
        cand_idx = np.argsort(-sims)[:n_candidates]

        results = []
        for i in cand_idx:
            row = self.df.iloc[i]
            core = row["core"]
            matched_user = [u for u in user if any(matches(u, r) for r in core)]
            missing = [r for r in core
                       if not is_staple(r) and not any(matches(u, r) for u in user)]
            essential = [r for r in core if not is_staple(r)] or core
            coverage = len(matched_user) / len(user)
            miss_ratio = len(missing) / len(essential)
            score = w.sim * float(sims[i]) + w.cov * coverage - w.miss * miss_ratio
            results.append({
                "id": int(row["id"]), "title": row["title"], "image_path": row["image_path"],
                "ingredients": row["ingredients"], "instructions": row["instructions"],
                "core": core, "similarity": float(sims[i]), "coverage": coverage,
                "missing_ratio": miss_ratio, "matched_user": matched_user,
                "missing": missing, "score": score,
            })
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:top_k] if top_k else results
