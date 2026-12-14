"""SofrAI (Dolapta Ne Var?) — Streamlit arayüzü.   Çalıştırma:  streamlit run app.py
Renkler ve yazı tipleri: .streamlit/config.toml"""
import time

import pandas as pd
import streamlit as st

from src import config, llm
from src.categories import emoji
from src.images import photo_for
from src.recommender import Filters, MethodUnavailable, Recommender, Weights, default_weights

#tarayıcı sekme ayarı; "centered": içerik sayfanın ortasında tek sütun
st.set_page_config(page_title="SofrAI · Dolapta Ne Var?", page_icon="🍳", layout="centered")

# Süreler aktif yapılış süresidir; "180 dk ve üstü" süre sınırı koymaz
TIME_OPTIONS = {"Fark etmez": None, "15 dk": 15, "30 dk": 30, "45 dk": 45, "60 dk": 60,
                "90 dk": 90, "120 dk": 120, "180 dk ve üstü": None}
# "Yemek türü" listesinin son seçeneği: kategori değil, "yöresel" etiketli tarifler (her kategoriden)
REGIONAL = "Yöresel"
# Bir aramada sıralanan tarif sayısı: ekranda 5'erli gösterilir ("başka 5 tarif göster" ile 10 grup)
SEARCH_K = 50

#Fonksiyonun döndürdüğü nesneyi hafızada saklar. Fonksiyon ikinci kez çağrılınca yeniden çalışmaz, aynı nesneyi verir.
@st.cache_resource(show_spinner="Tarif veritabanı yükleniyor...")
def get_recommender() -> Recommender:
    return Recommender()

#bu blok arama motoru oluşmaz ise çökmesini engeller
try:
    rec = get_recommender()
except (FileNotFoundError, RuntimeError) as e:
    st.error(f"{e}  \nAyrıntılar için README dosyasına bak.")
    st.stop()


#proje başlığı, alt başlık ve kısa açıklama: ortada, alt alta (anchor=False: başlıkta bağlantı simgesi çıkmaz)
st.title("SOFRAI", anchor=False, text_alignment="center")
st.header("_Dolapta Ne Var?_", anchor=False, text_alignment="center")
st.markdown(f"Elindeki malzemeleri yaz, {len(rec.df):,} Türk ve dünya mutfağı tarifinden sana en uygun 5 tanesini bulalım."
            .replace(",", "."), text_alignment="center")
#Bu blok uygulamanın Gemini'ye bağlanıp bağlanamayacağını kontrol ediyor
if not llm.available():
    st.info("Gemini anahtarı yok: malzemeler yerleşik sözlükle ayıklanacak.")
#kullanıcıdan bilgi aldığın
#içine yazdığın herşey bekletilir butona bastığında sıralanır
with st.form("query"):
    text = st.text_input("Malzemeler", placeholder="ör. kıyma, patlıcan, domates, soğan")
    f1, f2 = st.columns(2)
    group = f1.selectbox("Yemek türü", ["Hepsi", *rec.groups, REGIONAL],
                         help="Yöresel: bir şehre ya da bölgeye özgü tarifler (her kategoriden)")
    time_label = f2.selectbox("En fazla süre", list(TIME_OPTIONS))
    # Form içinde olduğu için ayarlar "Tarif bul"a basılınca uygulanır
    with st.expander("⚙️ Gelişmiş ayarlar"):
        st.markdown("**Sıralama ağırlıkları**")
        st.caption("Skor = benzerlik·w₁ + kapsama·w₂ − eksik_oranı·w₃  ·  "
                   "Çeşitlilik (w₄): listede henüz kullanılmamış bir malzemeni kullanan tarife bonus  ·  "
                   "Başlangıç değerleri varsayılan arama yönteminin test setinde seçilen ağırlıklarıdır")
        # Kaydırıcılar varsayılan yöntemin ayarlanmış ağırlıklarıyla açılır (bkz. reports/agirlik_ayari.md)
        varsayilan = default_weights(rec.default_method)
        c1, c2, c3, c4 = st.columns(4)
        w_sim = c1.slider("Benzerlik (w₁)", 0.0, 1.0, varsayilan.sim, 0.05,
                          help="Tarif genel olarak malzemelerine ne kadar benziyor")
        w_cov = c2.slider("Kapsama (w₂)", 0.0, 1.0, varsayilan.cov, 0.05,
                          help="Yazdığın malzemelerin tarifte geçenleri. Nadir malzemeler "
                               "(enginar) yaygın olanlardan (limon) daha çok puan getirir.")
        w_miss = c3.slider("Eksik malzeme cezası (w₃)", 0.0, 1.0, varsayilan.miss, 0.05,
                           help="Tarifte olup sende olmayan malzemelerin oranı. Soğan, sarımsak "
                                "gibi evde genelde bulunanlar daha az ceza verir.")
        w_div = c4.slider("Çeşitlilik (w₄)", 0.0, 1.0, varsayilan.div, 0.05,
                          help="Sonuçların hep aynı malzemeye (ör. hep brokoli) yığılmasını önler. "
                               "0 yaparsan sıralama yalnızca skora göre olur.")
        methods = list(rec.methods)
        method = st.radio("Arama yöntemi", methods,
                          index=methods.index(rec.default_method),
                          format_func=rec.methods.get, horizontal=True,
                          help="Gemini embedding kelimelerin anlamına bakar ve test setinde en isabetli "
                               "yöntem çıktı; her aramada Google'a bir istek gönderir (~0,4 sn). "
                               "TF-IDF yazdığın kelimelerin birebir aynısını arar, en hızlısıdır. Yerel "
                               "model bilgisayarında çalışır, ilk kullanımda ~20 sn yüklenir. "
                               "Karşılaştırma: reports/degerlendirme.md")
        gemini = f"Gemini bağlı ({config.GEMINI_MODEL})" if llm.available() else "Gemini bağlı değil"
        st.caption(f"{gemini} · "
                   + f"Veritabanı: {len(rec.df):,} tarif".replace(",", "."))
    submitted = st.form_submit_button("Tarif bul", type="primary")

# Streamlit her buton tıklamasında sayfayı baştan çalıştırır. Arama sonucu hafızada
# (session_state) tutulur; "başka 5 tarif" ya da "bunu gösterme" denince arama tekrarlanmaz,
# Gemini'ye yeniden istek gitmez.
st.session_state.setdefault("sayfa", 0)       # kaçıncı 5'li grup gösteriliyor (0 = ilk 5)
st.session_state.setdefault("gizli", set())   # "Bunu gösterme" denen tariflerin kimlikleri

#yeni arama: eski sonuç, sayfa ve gizlenenler sıfırlanır
if submitted:
    st.session_state.pop("sonuc", None)
    st.session_state.sayfa = 0
    st.session_state.gizli = set()

if submitted and text.strip():
    notes = []    # arama sırasındaki bilgi notları; sayfa yenilense de gösterilir
    #bekleme simgesinin dönmesi
    timings = {}
    t0 = time.perf_counter()
    with st.spinner("Malzemeler ayıklanıyor..."):
        extracted = llm.extract_ingredients(text)
    timings["1. Malzeme ayıklama"] = time.perf_counter() - t0

    #geminiye bağlanmaz ise kullanıcıya not göster sözlük kullanıldı
    if extracted["error"] and llm.available():
        notes.append(f"ℹ️ Gemini'ye ulaşılamadı, yerleşik sözlük kullanıldı. ({extracted['error'][:120]})")

    if not extracted["query"]:
        for note in notes:
            st.caption(note)
        st.warning("Metinde tanıdığım bir malzeme bulamadım. Virgülle ayırarak tekrar dener misin?")
        st.stop()

    #Kullanıcının seçtiği kategori ve süreyi aramanın anlayacağı filtreye çevirir
    filters = Filters(group=None if group in ("Hepsi", REGIONAL) else group,
                      tag="yöresel" if group == REGIONAL else None,
                      max_minutes=TIME_OPTIONS[time_label])
    #her adımın kaç saniye sürdüğünü ölçmek
    t0 = time.perf_counter()
    with st.spinner("Tarifler aranıyor..."):
        # Kaydırıcılara dokunulmadıysa her yöntem kendi ayarlanmış ağırlıklarını kullanır (None);
        # dokunulduysa seçilen değerler; ana malzeme cezası ve Gemini sıralaması varsayılandan alınır
        ayarlar = (w_sim, w_cov, w_miss, w_div)
        dokunulmadi = ayarlar == (varsayilan.sim, varsayilan.cov, varsayilan.miss, varsayilan.div)
        weights = None if dokunulmadi else Weights(*ayarlar, key=varsayilan.key,
                                                   rerank=varsayilan.rerank)
        try:
            ranked = rec.search(extracted["query"], method=method, weights=weights,
                                filters=filters, top_k=SEARCH_K)
        #gemini çalışmaz ise çökmesin TF-IDF ile arasın
        except MethodUnavailable as e:   # ör. Gemini kotası doldu: arama TF-IDF ile yapılır
            notes.append(f"ℹ️ {e} TF-IDF ile arandı.")
            method = "tfidf"
            ranked = rec.search(extracted["query"], method=method, weights=weights,
                                filters=filters, top_k=SEARCH_K)
    # Gemini sıralaması istendi ama Gemini cevap vermediyse sonuçlar skora göre kalır
    if (ranked and method.startswith("gemini") and (weights or default_weights(method)).rerank
            and "llm_rank" not in ranked[0]):
        notes.append("ℹ️ Gemini sıralaması şu an kullanılamadı; sonuçlar skora göre sıralandı.")
    timings["2-3. Vektörleştirme + benzerlik + sıralama"] = time.perf_counter() - t0
    if not ranked:
        for note in notes:
            st.caption(note)
        st.warning("Bu filtrelerle uygun tarif bulunamadı. Yemek türünü ya da süreyi genişletmeyi dene.")
        st.stop()
    st.session_state.sonuc = {"extracted": extracted, "ranked": ranked, "method": method,
                              "group": group, "time_label": time_label,
                              "timings": timings, "notes": notes}

#henüz arama yapılmadıysa burada dur
if "sonuc" not in st.session_state:
    st.stop()

sonuc = st.session_state.sonuc
extracted, ranked = sonuc["extracted"], sonuc["ranked"]
for note in sonuc["notes"]:
    st.caption(note, text_alignment="center")
#ekrana yazı yazdırma
st.markdown("**Algılanan malzemeler:** " + " ".join(f"`{m}`" for m in extracted["display"]),
            text_alignment="center")
#burada kullanıcının malzemeleri doğru yazılışlarına çeviriyor
query_to_display = dict(zip(extracted["query"], extracted["display"]))

#"Bunu gösterme" denen tarifler çıkarılır, kalanlar 5'erli gruplara bölünür
aday = [r for r in ranked if r["id"] not in st.session_state.gizli]
son_sayfa = max(0, (len(aday) - 1) // config.TOP_K)
st.session_state.sayfa = min(st.session_state.sayfa, son_sayfa)  # son tarif gizlenince taşmasın
bas = st.session_state.sayfa * config.TOP_K
top = aday[bas: bas + config.TOP_K]


#buton tıklanınca, sayfa yeniden çalışmadan önce çalışan fonksiyonlar
def sayfa_degistir(adim: int) -> None:
    st.session_state.sayfa += adim


def gizle(tarif_id: str) -> None:
    st.session_state.gizli.add(tarif_id)


def gizlenenleri_geri_getir() -> None:
    st.session_state.gizli = set()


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
            photo = photo_for(r["id"])
            if photo:
                st.image(str(photo.path), width="stretch")
                if photo.credit:  # lisans gereği fotoğrafçı ve lisans yazılır
                    st.caption(photo.credit)
            else:  # fotoğrafı olmayan tarifte kategori simgesi
                st.markdown(
                    f"<div style='font-size:4.5rem;text-align:center;line-height:1.4'>"
                    f"{emoji(r['group'])}</div>",
                    unsafe_allow_html=True,
                )
        with txt_col:
            st.subheader(f"{rank}. {r['title']}")
            meta = [f"{emoji(r['group'])} {r['group']}"]
            if r["total_min"]:
                meta.append(f"⏱️ {r['total_min']} dk")
            if r["servings"]:
                meta.append(f"👥 {r['servings']} kişilik")
            meta += [f"#{t}" for t in r["tags"]]
            st.caption("  ·  ".join(meta))
            st.progress(max(0.0, min(1.0, r["score"])), text=f"Uygunluk skoru: {r['score']:.2f}")
            st.markdown(
                f"✅ **Elindekilerden kullanılan:** {', '.join(matched) or '—'}  \n"
                f"🛒 **Eksik:** {missing_text}"
            )
            # Gemini'nin seçtiği ilk tarif çeşitlilik yüzünden öne alınmadı, not gösterilmez
            if (prev_score is not None and r["score"] < prev_score and r.get("new_ingredients")
                    and "llm_rank" not in r):
                new = ", ".join(query_to_display.get(m, m) for m in r["new_ingredients"])
                st.caption(f"🔀 Önceki tariflerde olmayan **{new}** malzemeni kullandığı için öne alındı.")
            with st.expander("Malzemeler ve yapılışı"):
                # "Hamuru için:" gibi bölüm başlıkları kalın yazılır
                st.markdown("\n".join(f"\n**{x}**\n" if x.endswith(":") else f"- {x}"
                                      for x in r["ingredients"]))
                st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(r["steps"], 1)))
                if r["note"]:
                    st.caption(f"📝 {r['note']}")
            # Tarif listeden çıkar, yerine sıradaki tarif gelir
            st.button("Bunu gösterme", icon=":material/thumb_down:", type="tertiary",
                      key=f"gizle_{r['id']}", on_click=gizle, args=(r["id"],))


#sıra numarası gruplar boyunca devam eder: 2. grupta 6, 7, 8...
for rank, r in enumerate(top, start=bas + 1):
    render_card(rank, r, max((x["score"] for x in aday[: rank - 1]), default=None))

# ---------------------------------------------------------------- Başka seçenekler
kalan = len(aday) - (bas + len(top))   # bu gruptan sonra gösterilecek tarif sayısı
if top:
    st.caption(f"{bas + 1}–{bas + len(top)}. tarifler gösteriliyor · bu aramada {len(aday)} uygun tarif var",
               text_alignment="center")
with st.container(horizontal=True, horizontal_alignment="center"):
    st.button("Önceki 5", icon=":material/arrow_back:", key="onceki",
              disabled=st.session_state.sayfa == 0, on_click=sayfa_degistir, args=(-1,))
    st.button(f"Bunları beğenmedim, başka {min(kalan, config.TOP_K) or config.TOP_K} tarif göster",
              icon=":material/refresh:", key="sonraki", disabled=kalan == 0,
              on_click=sayfa_degistir, args=(1,))
    if st.session_state.gizli:
        st.button(f"Gizlenen {len(st.session_state.gizli)} tarifi geri getir", icon=":material/undo:",
                  key="geri_getir", on_click=gizlenenleri_geri_getir)
if kalan == 0:
    st.info("Listenin sonuna geldin. Farklı sonuçlar için malzemeleri değiştirmeyi ya da "
            "süreyi, yemek türünü genişletmeyi dene.", title="Başka tarif kalmadı")

# ---------------------------------------------------------------- Şeffaflık paneli
with st.expander("🔍 Nasıl çalışıyor?"):
    reranked = bool(ranked) and "llm_rank" in ranked[0]
    st.markdown(
        "**Akış:** Kullanıcı girdisi → Malzeme ayıklama → Vektörleştirme → Benzerlik ve sıralama → "
        + (f"Gemini ilk sonucu seçer (en iyi {config.RERANK_N} aday arasından) → " if reranked else "")
        + "Arayüz"
    )
    st.markdown(f"**Ayıklama kaynağı:** {extracted['source']}  \n"
                f"**Aramaya giden sorgu:** `{', '.join(extracted['query'])}`  \n"
                f"**Yöntem:** {rec.methods[sonuc['method']]}  \n"
                f"**Filtre:** {sonuc['group']} · {sonuc['time_label']}")
    st.dataframe(pd.DataFrame(
        {"Adım": list(sonuc["timings"]), "Süre (sn)": [round(v, 3) for v in sonuc["timings"].values()]}
    ), hide_index=True)
    st.markdown(f"**Sıralanan {len(ranked)} aday ve skorları**")
    st.dataframe(pd.DataFrame([{
        "Tarif": r["title"], "Tür": r["group"], "Benzerlik": round(r["similarity"], 3),
        "Kapsama": round(r["coverage"], 2), "Eksik oranı": round(r["missing_ratio"], 2),
        "Skor": round(r["score"], 3), "Sıralama skoru (çeşitlilik dahil)": round(r["rank_score"], 3),
        "Gemini seçti": "✓" if "llm_rank" in r else "",
    } for r in ranked]), hide_index=True)
