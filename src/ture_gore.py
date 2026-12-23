"""Malzeme yazılmadığında öneri: seçilen yemek türünden, ana malzemesi birbirinden farklı tarifler.

1. Her tarifin ana malzemesi bulunur: başlığında adı geçen malzeme ("Etli Nohut" -> nohut,
   "Sebzeli Bulgur Pilavı" -> bulgur). Türün çoğunda olan malzeme (tavuk yemeklerinde tavuk) ayırt edici
   olmadığı için sayılmaz.
2. Ana malzemeler, türde kaç Türk tarifinde geçtiğine göre sıralanır; her birinden sırayla bir tarif alınır:
   nohutlu, bulgurlu, pirinçli, mercimekli, fasulyeli... Bütün malzemeler dolaşılınca baştan başlanır.
3. Aynı ana malzemenin tarifleri arasından en tipik olan seçilir (kendi fotoğrafı olan hafifçe öne
   geçer). Önce Türk mutfağı, o malzemenin Türk tarifleri bitince dünya mutfağı.
Tür seçilmediyse (Hepsi, Yöresel) türler sırayla dolaşılır. Gemini kullanılmaz, internet gerekmez.
"""
import re
from collections import Counter

import numpy as np

from .images import load_map, own_photo
from .ingredients import is_pantry, is_staple, tr_lower
from .preprocess import MODIFIERS
from .recommender import WORLD_TAG, Filters, Recommender, is_world

COMMON = 0.5      # türdeki Türk tariflerinin bu kadarından fazlasında geçen malzeme ayırt edici değildir
WINDOW = 5        # bir ekrandaki tarif sayısı: bu kadar ardışık tarifin ana malzemesi farklı olsun
SUFFIXES = {"lı", "li", "lu", "lü", "ı", "i", "u", "ü", "sı", "si", "su", "sü"}   # "mantarlı" = mantar + lı
# Asıl malzeme bunlardan önceki kelimedir: "hamsi balık" -> hamsi, "domates salça" -> domates, "mısır un" -> mısır
TAILS = {"balık", "fileto", "pirzola", "suyu", "salça", "sos", "sosu", "püresi", "un"}
# Başlıkta geçmiyorsa ana malzeme sayılmayacak yardımcı malzemeler ("tavuk suyu", "galeta un", "yaş maya"...)
HELPERS = {"suyu", "sos", "sosu", "salça", "un", "maya", "harcı", "püresi", "yağ", "şerbeti", "hamuru", "bulyon",
           "vanilin", "tuzu", "dereotu", "karbonat", "ekmek", "kabuk", "dilimleri", "garnitür"}


# "Etli Nohut" yine nohut yemeğidir: et ve kıyma başlıkta ikinci malzeme sayılmaz
MEAT = {"et", "kıyma"}
# Tipiklikten düşülenler: başlıktaki her kelime, başlıktaki her fazla malzeme, temsili (benzer yemeğe ait) fotoğraf
WORD_COST, EXTRA_COST, PHOTO_COST = 0.07, 0.18, 0.09
KIND_BONUS = 0.09   # başlığında türün adı geçen yemek: pilavlarda "pilavı", çorbalarda "çorbası"


def head(name: str) -> str:
    """Malzemenin asıl adı: "köftelik bulgur" -> bulgur, "kuru fasulye" -> fasulye, "hamsi balık" -> hamsi."""
    words = name.split()
    if "tavuk" in words:   # göğüs, but, baget... hepsi tavuk
        return "tavuk"
    while len(words) > 1 and words[-1] in TAILS:
        words.pop()
    return words[-1]


def main_ingredient(recipe: dict, counts: Counter, n: int) -> tuple[str, str | None, int]:
    """Tarifin ana malzemesi: (asıl adı, kartta yazılan hali, başlıkta kaç malzeme geçtiği)."""
    title = re.findall(r"[a-zçğıöşü]+", tr_lower(recipe["title"]))
    best, in_title = None, set()
    for name in recipe["core"]:
        h = head(name)
        if is_staple(name) or counts[h] > COMMON * n:
            continue
        words = [w for w in name.split() if w not in MODIFIERS]
        if any(w in title for w in words):                                                   # "Etli Nohut" -> nohut
            rank = 3
        elif any(t.startswith(w) and t[len(w):] in SUFFIXES for t in title for w in words):  # "Mantarlı Makarna"
            rank = 2
        elif not is_pantry(name) and not HELPERS & set(name.split()):                        # "Karnıyarık" -> kıyma
            rank = 1
        else:
            continue
        if rank > 1:
            in_title.add(h)
        if best is None or (rank, counts[h]) > best[0]:
            best = ((rank, counts[h]), h, name)
    if best is None:
        return recipe["title"], None, 0   # belirgin ana malzemesi yok: tek başına bir grup
    return best[1], best[2], len(in_title - MEAT) or len(in_title)


def _one_group(rec: Recommender, rows: np.ndarray) -> list[dict]:
    """Tek bir türün tarifleri: ana malzemeler sırayla dolaşılır."""
    recipes = [rec.recipe(i) for i in rows]
    # Malzemelerin yaygınlığına türün bütün Türk tariflerinde bakılır (süre filtresinden etkilenmez)
    whole = rec.df[rec.df["group"] == recipes[0]["group"]]
    turkish = [core for core, tags in zip(whole["core"], whole["tags"]) if WORLD_TAG not in tags]
    counts = Counter(h for core in turkish for h in {head(name) for name in core})
    similar_photo = {i for i, p in load_map().items() if p.get("temsili") and not own_photo(i)}
    m = rec.tfidf_matrix[rows]
    sim = (m @ m.T).toarray()
    # "Pilavlar" -> pilav, "Yemekleri" -> yeme (yemeği de yakalansın)
    kinds = tuple(re.sub(r"(lar|ler|ları|leri|k|kleri)$", "", w)
                  for w in tr_lower(recipes[0]["group"]).split() if len(w) > 3)
    by_main: dict[str, list[int]] = {}
    in_title, size = [], Counter()
    for j, r in enumerate(recipes):
        r["main_key"], r["main"], named = main_ingredient(r, counts, len(turkish))
        in_title.append(named)
        by_main.setdefault(r["main_key"], []).append(j)
        if not is_world(r):
            size[r["main_key"]] += 1.0 if named else 0.3
    for js in by_main.values():
        # Önce Türk mutfağı, sonra malzemesi başlığında yazan, sonra en tipik: aynı malzemeli tariflere en çok
        # benzeyen, kısa adlı ve başlığında tek malzeme geçen (Yeşil Mercimekli değil, Sebzeli Bulgur Pilavı)
        typical = {j: sim[j, js].mean() - WORD_COST * len(recipes[j]["title"].split())
                   - EXTRA_COST * max(0, in_title[j] - 1)
                   - PHOTO_COST * (recipes[j]["id"] in similar_photo)
                   + KIND_BONUS * any(w.startswith(kinds) for w in tr_lower(recipes[j]["title"]).split()) for j in js}
        js.sort(key=lambda j: (is_world(recipes[j]), not in_title[j], -typical[j]))
    order = sorted(by_main, key=lambda k: -size[k])
    out = []
    while any(by_main.values()):
        out += [recipes[by_main[k].pop(0)] for k in order if by_main[k]]
    return out


def suggest(rec: Recommender, filters: Filters | None = None, top_k: int = 50) -> list[dict]:
    filters = filters or Filters()
    allowed = np.flatnonzero(filters.mask(rec.df))
    groups = rec.df["group"].to_numpy()[allowed]
    queues = [_one_group(rec, allowed[groups == g]) for g in rec.groups if (groups == g).any()]
    if len(queues) == 1:
        return queues[0][:top_k]
    out: list[dict] = []
    while any(queues) and len(out) < top_k:
        for q in queues:            # her türden sırayla bir tarif
            if q:
                recent = {r["main_key"] for r in out[-(WINDOW - 1):]}
                j = next((j for j, r in enumerate(q) if r["main_key"] not in recent), 0)
                out.append(q.pop(j))
    return out[:top_k]
