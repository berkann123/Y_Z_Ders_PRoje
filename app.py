"""Tarif Agent — Streamlit arayüzü.   Çalıştırma:  streamlit run app.py"""
import time

import pandas as pd
import streamlit as st

from src import config, llm
from src.images import image_for
from src.recommender import DEFAULT_METHOD, Filters, Recommender, Weights

st.set_page_config(page_title="Tarif Agent", page_icon="🍳", layout="wide")

GROUP_EMOJI = {
    "Çorba": "🍲", "Kek & Kurabiye": "🍪", "Tatlı": "🍰", "Tavuk": "🍗",
    "Balık & Deniz Ürünleri": "🐟", "Et Yemekleri": "🥩", "Hamur İşi": "🥐",
    "Pilav & Makarna": "🍝", "Bakliyat": "🫘", "Sebze & Zeytinyağlı": "🥦",
    "Salata & Meze": "🥗", "Kahvaltılık": "🍳", "İçecek": "🥤", "Diğer": "🍽️",
}
TIME_OPTIONS = {"Fark etmez": None, "15 dk": 15, "30 dk": 30, "45 dk": 45, "60 dk": 60}


@st.cache_resource(show_spinner="Tarif veritabanı yükleniyor...")
def get_recommender() -> Recommender:
    return Recommender()


try:
    rec = get_recommender()
except (FileNotFoundError, RuntimeError) as e:
    st.error(f"{e}  \nAyrıntılar için README dosyasına bak.")
    st.stop()


# ---------------------------------------------------------------- Ana sayfa
st.title("🍳 Tarif Agent")
st.write(f"Elindeki malzemeleri yaz, {len(rec.df):,} Türk mutfağı tarifinden sana en uygun 5 tanesini bulalım."
         .replace(",", "."))

if not llm.available():
    st.info("Gemini anahtarı yok: malzemeler yerleşik sözlükle ayıklanacak.")

with st.form("query"):
    text = st.text_input("Malzemeler", placeholder="ör. kıyma, patlıcan, domates, soğan")
    f1, f2 = st.columns(2)
    group = f1.selectbox("Yemek türü", ["Hepsi", *rec.groups])
    time_label = f2.selectbox("En fazla süre", list(TIME_OPTIONS))
    # Form içinde olduğu için ayarlar "Tarif bul"a basılınca uygulanır
    with st.expander("⚙️ Gelişmiş ayarlar"):
        st.markdown("**Sıralama ağırlıkları**")
        st.caption("Skor = benzerlik·w₁ + kapsama·w₂ − eksik_oranı·w₃  ·  "
                   "Çeşitlilik (w₄): listede henüz kullanılmamış bir malzemeni kullanan tarife bonus")
        c1, c2, c3, c4 = st.columns(4)
        w_sim = c1.slider("Benzerlik (w₁)", 0.0, 1.0, 0.4, 0.05,
                          help="Tarif genel olarak malzemelerine ne kadar benziyor")
        w_cov = c2.slider("Kapsama (w₂)", 0.0, 1.0, 0.35, 0.05,
                          help="Yazdığın malzemelerin tarifte geçenleri. Nadir malzemeler "
                               "(enginar) yaygın olanlardan (limon) daha çok puan getirir.")
        w_miss = c3.slider("Eksik malzeme cezası (w₃)", 0.0, 1.0, 0.25, 0.05,
                           help="Tarifte olup sende olmayan malzemelerin oranı. Soğan, sarımsak "
                                "gibi evde genelde bulunanlar daha az ceza verir.")
        w_div = c4.slider("Çeşitlilik (w₄)", 0.0, 1.0, 0.25, 0.05,
                          help="Sonuçların hep aynı malzemeye (ör. hep brokoli) yığılmasını önler. "
                               "0 yaparsan sıralama yalnızca skora göre olur.")
        methods = list(rec.methods)
        method = st.radio("Arama yöntemi", methods, index=methods.index(DEFAULT_METHOD),
                          format_func=rec.methods.get, horizontal=True,
                          help="TF-IDF yazdığın kelimelerin birebir aynısını arar; hızlıdır ve test "
                               "setinde daha isabetli çıktı. Embedding kelimelerin anlamına bakar "
                               "(yazım farklarında işe yarar); ilk kullanımda model ~20 sn yüklenir.")
        gemini = f"Gemini bağlı ({config.GEMINI_MODEL})" if llm.available() else "Gemini bağlı değil"
        st.caption(f"{gemini} · "
                   + f"Veritabanı: {len(rec.df):,} tarif".replace(",", "."))
    submitted = st.form_submit_button("Tarif bul", type="primary")

if not submitted or not text.strip():
    st.stop()

timings = {}
t0 = time.perf_counter()
with st.spinner("Malzemeler ayıklanıyor..."):
    extracted = llm.extract_ingredients(text)
timings["1. Malzeme ayıklama"] = time.perf_counter() - t0

if extracted["error"] and llm.available():
    st.caption(f"ℹ️ Gemini'ye ulaşılamadı, yerleşik sözlük kullanıldı. ({extracted['error'][:120]})")
if not extracted["query"]:
    st.warning("Metinde tanıdığım bir malzeme bulamadım. Virgülle ayırarak tekrar dener misin?")
    st.stop()

st.markdown("**Algılanan malzemeler:** " + " ".join(f"`{m}`" for m in extracted["display"]))
query_to_display = dict(zip(extracted["query"], extracted["display"]))

filters = Filters(group=None if group == "Hepsi" else group, max_minutes=TIME_OPTIONS[time_label])
t0 = time.perf_counter()
with st.spinner("Tarifler aranıyor..."):
    ranked = rec.search(extracted["query"], method=method,
                        weights=Weights(w_sim, w_cov, w_miss, w_div), filters=filters, top_k=20)
timings["2-3. Vektörleştirme + benzerlik + sıralama"] = time.perf_counter() - t0
if not ranked:
    st.warning("Bu filtrelerle uygun tarif bulunamadı. Yemek türünü ya da süreyi genişletmeyi dene.")
    st.stop()
top = ranked[: config.TOP_K]


# ---------------------------------------------------------------- Kartlar
def render_card(rank: int, r: dict, prev_score: float | None) -> None:
    matched = [query_to_display.get(m, m) for m in r["matched_user"]]
    to_buy = [m for m in r["missing"] if m not in r["missing_pantry"]]
    missing_text = ", ".join(to_buy) or "yok"
    if r["missing_pantry"]:
        missing_text += f"  ·  *evde olabilir:* {', '.join(r['missing_pantry'])}"
    elif not to_buy:
        missing_text = "yok (tuz, yağ gibi temel malzemeler hariç)"
    with st.container(border=True):
        img_col, txt_col = st.columns([1, 2])
        with img_col:
            img = image_for(r["title"], r["group"])
            if img:
                st.image(img["path"], width="stretch")
                author = img["author"] if len(img["author"]) <= 40 else img["author"][:37] + "…"
                note = " · temsili görsel" if img["kind"] == "kategori" else ""
                st.caption(f"📷 [{author}]({img['source']}) · "
                           f"[{img['license']}]({img['license_url'] or img['source']}){note}")
            else:  # fotoğraflar indirilmemişse kategori simgesi
                st.markdown(
                    f"<div style='font-size:4.5rem;text-align:center;line-height:1.4'>"
                    f"{GROUP_EMOJI.get(r['group'], '🍽️')}</div>",
                    unsafe_allow_html=True,
                )
        with txt_col:
            st.subheader(f"{rank}. {r['title']}")
            meta = [f"🏷️ {r['group']}"]
            if r["total_min"]:
                meta.append(f"⏱️ {r['total_min']} dk")
            if r["servings"]:
                meta.append(f"👥 {r['servings']} kişilik")
            st.caption("  ·  ".join(meta))
            st.progress(max(0.0, min(1.0, r["score"])), text=f"Uygunluk skoru: {r['score']:.2f}")
            st.markdown(
                f"✅ **Elindekilerden kullanılan:** {', '.join(matched) or '—'}  \n"
                f"🛒 **Eksik:** {missing_text}"
            )
            if prev_score is not None and r["score"] < prev_score and r.get("new_ingredients"):
                new = ", ".join(query_to_display.get(m, m) for m in r["new_ingredients"])
                st.caption(f"🔀 Üstteki tariflerde olmayan **{new}** malzemeni kullandığı için öne alındı.")
            with st.expander("Malzemeler ve yapılışı"):
                st.markdown("\n".join(f"- {x}" for x in r["ingredients"]))
                st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(r["steps"], 1)))


for rank, r in enumerate(top, start=1):
    render_card(rank, r, max((x["score"] for x in top[: rank - 1]), default=None))

# ---------------------------------------------------------------- Şeffaflık paneli
with st.expander("🔍 Nasıl çalışıyor?"):
    st.markdown(
        "**Akış:** Kullanıcı girdisi → Malzeme ayıklama → Vektörleştirme → "
        "Benzerlik ve sıralama → Arayüz"
    )
    st.markdown(f"**Ayıklama kaynağı:** {extracted['source']}  \n"
                f"**Aramaya giden sorgu:** `{', '.join(extracted['query'])}`  \n"
                f"**Yöntem:** {rec.methods[method]}  \n"
                f"**Filtre:** {group} · {time_label}")
    st.dataframe(pd.DataFrame(
        {"Adım": list(timings), "Süre (sn)": [round(v, 3) for v in timings.values()]}
    ), hide_index=True)
    st.markdown("**İlk 20 aday ve skorları**")
    st.dataframe(pd.DataFrame([{
        "Tarif": r["title"], "Tür": r["group"], "Benzerlik": round(r["similarity"], 3),
        "Kapsama": round(r["coverage"], 2), "Eksik oranı": round(r["missing_ratio"], 2),
        "Skor": round(r["score"], 3), "Sıralama skoru (çeşitlilik dahil)": round(r["rank_score"], 3),
    } for r in ranked]), hide_index=True)
