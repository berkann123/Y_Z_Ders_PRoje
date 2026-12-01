"""Tarif Agent — Streamlit arayüzü.   Çalıştırma:  streamlit run app.py"""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import streamlit as st

from src import config, llm
from src.ingredients import clean_ingredient
from src.recommender import Recommender, Weights

st.set_page_config(page_title="Tarif Agent", page_icon="🍳", layout="wide")


@st.cache_resource(show_spinner="Tarif veritabanı yükleniyor...")
def get_recommender() -> Recommender:
    return Recommender()


try:
    rec = get_recommender()
except FileNotFoundError as e:
    st.error(f"{e}  \nAyrıntılar için README dosyasına bak.")
    st.stop()

# Ana yöntem embedding; indeks yoksa kelime tabanlı TF-IDF yedek olarak kullanılır
method = "embedding" if "embedding" in rec.methods else "tfidf"

# ---------------------------------------------------------------- Ana sayfa
st.title("🍳 Tarif Agent")
st.write("Elindeki malzemeleri yaz, sana fotoğraflı 5 tarif önerelim.")

if not llm.available():
    st.warning("Gemini anahtarı yok: sözlük yedeği kullanılacak, tarifler İngilizce kalacak.")

with st.form("query"):
    text = st.text_input("Malzemeler", placeholder="ör. soğan, tavuk, biber")
    # Form içinde olduğu için ayarlar "Tarif bul"a basılınca uygulanır
    with st.expander("⚙️ Gelişmiş ayarlar"):
        st.markdown("**Sıralama ağırlıkları**")
        st.caption("Skor = benzerlik·w₁ + kapsama·w₂ − eksik_oranı·w₃")
        c1, c2, c3 = st.columns(3)
        w_sim = c1.slider("Benzerlik (w₁)", 0.0, 1.0, 0.4, 0.05,
                          help="Tarif genel olarak malzemelerine ne kadar benziyor")
        w_cov = c2.slider("Kapsama (w₂)", 0.0, 1.0, 0.35, 0.05,
                          help="Yazdığın malzemelerin kaçı tarifte geçiyor")
        w_miss = c3.slider("Eksik malzeme cezası (w₃)", 0.0, 1.0, 0.25, 0.05,
                           help="Tarifte olup sende olmayan malzemelerin oranı")
        gemini = f"Gemini bağlı ({config.GEMINI_MODEL})" if llm.available() else "Gemini bağlı değil"
        st.caption(f"Arama yöntemi: {rec.methods[method]} · {gemini} · "
                   + f"Veritabanı: {len(rec.df):,} tarif".replace(",", "."))
    submitted = st.form_submit_button("Tarif bul", type="primary")

if not submitted or not text.strip():
    st.stop()

timings = {}

t0 = time.perf_counter()
with st.spinner("Malzemeler ayıklanıyor..."):
    extracted = llm.extract_ingredients(text)
timings["1. Malzeme ayıklama"] = time.perf_counter() - t0

if extracted["error"]:
    st.info(f"LLM'e ulaşılamadı, sözlük kullanıldı. ({extracted['error'][:150]})")
if not extracted["en"]:
    st.warning("Metinde tanıdığım bir malzeme bulamadım. Virgülle ayırarak tekrar dener misin?")
    st.stop()

st.markdown("**Algılanan malzemeler:** " + " ".join(f"`{m}`" for m in extracted["tr"]))
en_to_tr = {clean_ingredient(en): tr for tr, en in zip(extracted["tr"], extracted["en"])}

t0 = time.perf_counter()
ranked = rec.search(extracted["en"], method=method, weights=Weights(w_sim, w_cov, w_miss), top_k=20)
timings["2-3. Vektörleştirme + benzerlik + sıralama"] = time.perf_counter() - t0
if not ranked:
    st.warning("Uygun tarif bulunamadı.")
    st.stop()
top = ranked[: config.TOP_K]

# ---------------------------------------------------------------- Kartlar
def render_card(slot, rank: int, r: dict, tr: dict | None) -> None:
    """tr=None ise çeviri sürüyor demektir; kart önce orijinal haliyle çizilir."""
    pending = tr is None
    ok = not pending and "error" not in tr
    title = tr["title"] if ok else r["title"]
    core_tr = dict(zip(r["core"], tr["core_tr"])) if ok else {}
    matched = [en_to_tr.get(m, m) for m in r["matched_user"]]
    missing = [core_tr.get(m, m) for m in r["missing"]]

    with slot.container(border=True):
        img_col, txt_col = st.columns([1, 2])
        with img_col:
            st.image(str(config.DATA_DIR / r["image_path"]), width="stretch")
        with txt_col:
            st.subheader(f"{rank}. {title}")
            st.progress(max(0.0, min(1.0, r["score"])), text=f"Skor: {r['score']:.2f}")
            st.markdown(
                f"✅ **Eşleşen:** {', '.join(matched) or '—'}  \n"
                f"🛒 **Eksik:** {', '.join(missing) or 'yok'}"
            )
            why = f"Elindeki **{', '.join(matched)}** bu tarifte kullanılıyor. " if matched else ""
            why += (f"Ek olarak {len(missing)} malzeme gerekiyor." if missing
                    else "Temel malzemeler (tuz, yağ vb.) dışında ekstra bir şey gerekmiyor.")
            st.caption(why)
            # Kart güncellenirken öğe sayısı aynı kalmalı; yoksa Streamlit eski öğeleri bırakır.
            if pending:
                st.caption("⏳ Türkçeye çevriliyor...")
            elif not ok:
                st.caption(f"⚠️ Çeviri yapılamadı, orijinal metin gösteriliyor. ({tr['error'][:120]})")
            else:
                st.caption("🌐 Çeviri: " + ("önbellekten" if tr.get("cached") else "Gemini"))
            with st.expander("Malzemeler ve yapılışı"):
                st.markdown("\n".join(f"- {x}" for x in (tr["ingredients"] if ok else r["ingredients"])))
                if ok:
                    st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(tr["steps"], 1)))
                else:
                    st.write(r["instructions"])


# Kartları hemen çiz, çeviriler geldikçe tek tek Türkçeye güncelle
slots = [st.empty() for _ in top]
for rank, (slot, r) in enumerate(zip(slots, top), start=1):
    render_card(slot, rank, r, None)

t0 = time.perf_counter()
translations: list[dict] = [{}] * len(top)
with ThreadPoolExecutor(max_workers=len(top)) as pool:
    futures = {pool.submit(llm.translate_recipe, r): i for i, r in enumerate(top)}
    for fut in as_completed(futures):
        i = futures[fut]
        translations[i] = fut.result()
        render_card(slots[i], i + 1, top[i], translations[i])
timings["4. LLM çevirisi"] = time.perf_counter() - t0

# ---------------------------------------------------------------- Şeffaflık paneli
with st.expander("🔍 Nasıl çalışıyor?"):
    st.markdown(
        "**Akış:** Kullanıcı girdisi → Malzeme ayıklama → Vektörleştirme → "
        "Benzerlik ve sıralama → LLM ile çeviri → Arayüz"
    )
    st.markdown(f"**Ayıklama kaynağı:** {extracted['source']}  \n"
                f"**Aramaya giden sorgu:** `{', '.join(extracted['en'])}`  \n"
                f"**Yöntem:** {rec.methods[method]}")
    cached = sum(1 for t in translations if t.get("cached"))
    st.markdown(f"**Çeviri önbelleği:** {cached}/{len(translations)} tarif önbellekten geldi")
    st.dataframe(pd.DataFrame(
        {"Adım": list(timings), "Süre (sn)": [round(v, 3) for v in timings.values()]}
    ), hide_index=True)
    st.markdown("**İlk 20 aday ve skorları**")
    st.dataframe(pd.DataFrame([{
        "Tarif": r["title"], "Benzerlik": round(r["similarity"], 3),
        "Kapsama": round(r["coverage"], 2), "Eksik oranı": round(r["missing_ratio"], 2),
        "Skor": round(r["score"], 3),
    } for r in ranked]), hide_index=True)
