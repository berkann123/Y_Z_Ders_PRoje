"""SofrAI (Dolapta Ne Var?) — Streamlit arayüzü.   Çalıştırma:  streamlit run app.py
Renkler ve yazı tipleri: .streamlit/config.toml"""
import time

import pandas as pd
import streamlit as st

from src import config, llm
from src.categories import emoji
from src.images import photo_for
from src.ingredients import is_staple
from src.recommender import Filters, MethodUnavailable, Recommender, default_weights
from src.ture_gore import suggest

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
#stamp: tarif veritabanının değişme zamanı; yeni tarif eklenip indeksler kurulunca motor yeniden yüklenir
#kod: motorun kodunun kimliği; src/recommender.py değişince eski motor hafızada kalmaz, yenisi yüklenir
#(adları "_" ile başlamamalı: Streamlit alt çizgili parametreleri önbellek anahtarına katmaz)
@st.cache_resource(show_spinner="Tarif veritabanı yükleniyor...", max_entries=1)
def get_recommender(stamp: float, kod: int) -> Recommender:
    return Recommender()


def recipes_stamp() -> float:
    return config.RECIPES_PATH.stat().st_mtime if config.RECIPES_PATH.exists() else 0.0

#bu blok arama motoru oluşmaz ise çökmesini engeller
try:
    rec = get_recommender(recipes_stamp(), id(Recommender))
except (FileNotFoundError, RuntimeError) as e:
    st.error(f"{e}  \nAyrıntılar için README dosyasına bak.")
    st.stop()


#proje başlığı, alt başlık ve kısa açıklama: ortada, alt alta (anchor=False: başlıkta bağlantı simgesi çıkmaz)
#üst görsel: bakır kaplarda Osmanlı sofrası (kaynak bilgisi: assets/arayuz/README.md)
#boyutu orta sütun belirler (telefonda tam genişlik): st.image'a sayı verilirse Streamlit resmi yeniden sıkıştırır, kalite düşer
tarif_sayisi = f"{len(rec.df):,}".replace(",", ".")   # 1791 -> 1.791
with st.container(gap=None):   # aralarında ek boşluk yok: açılış ekranı kaydırmadan sığsın
    with st.columns([1, 1.6, 1])[1]:
        st.image(config.ROOT / "assets/arayuz/osmanli_sofrasi.jpg", width="stretch",
                 alt="Bakır kapların önünde et yemekleri, mantı, dolma ve ekmekle dolu Osmanlı sofrası")
    st.title("SOFRAI", anchor=False, text_alignment="center")
    st.header("DOLAPTA NE VAR?", anchor=False, text_alignment="center")
    st.markdown(f"**Elindeki malzemeleri yaz, {tarif_sayisi} Türk ve dünya mutfağı tarifinden sana en uygun 5 tanesini bulalım.**",
                text_alignment="center")
#Bu blok uygulamanın Gemini'ye bağlanıp bağlanamayacağını kontrol ediyor
if not llm.available():
    st.info("Gemini anahtarı yok: malzemeler yerleşik sözlükle ayıklanacak.")
#kullanıcıdan bilgi aldığın
#içine yazdığın herşey bekletilir butona bastığında sıralanır
with st.form("query"):
    text = st.text_input("Malzemeler", placeholder="ör. kıyma, patlıcan, domates, soğan")
    f1, f2, f3 = st.columns([2, 2, 1], vertical_alignment="bottom")   # seçim kutuları ve buton yan yana
    group = f1.selectbox("Yemek türü", ["Hepsi", *rec.groups, REGIONAL],
                         help="Yöresel: bir şehre ya da bölgeye özgü tarifler (her kategoriden)")
    time_label = f2.selectbox("En fazla süre", list(TIME_OPTIONS))
    submitted = f3.form_submit_button("Tarif bul", type="primary", width="stretch")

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

#Kullanıcının seçtiği kategori ve süreyi aramanın anlayacağı filtreye çevirir
filters = Filters(group=None if group in ("Hepsi", REGIONAL) else group,
                  tag="yöresel" if group == REGIONAL else None,
                  max_minutes=TIME_OPTIONS[time_label])

#malzeme yazılmadıysa: uyarı + seçilen türden, ana malzemesi birbirinden farklı tarifler (Gemini kullanılmaz)
if submitted and not text.strip():
    ranked = suggest(rec, filters, top_k=SEARCH_K)
    if not ranked:
        st.warning("Malzeme yazmadın. Bu türde ve sürede tarif de bulunamadı; süreyi ya da yemek türünü genişlet.")
        st.stop()
    st.session_state.sonuc = {"extracted": None, "ranked": ranked, "group": group, "notes": []}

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

    #her adımın kaç saniye sürdüğünü ölçmek
    t0 = time.perf_counter()
    # Arama yöntemi ve ağırlıklar testlerde seçilen en iyi değerlerdir (bkz. src/recommender.py)
    method = rec.default_method
    with st.spinner("Tarifler aranıyor..."):
        try:
            ranked = rec.search(extracted["query"], method=method,
                                filters=filters, top_k=SEARCH_K)
        #gemini çalışmaz ise çökmesin TF-IDF ile arasın
        except MethodUnavailable as e:   # ör. Gemini kotası doldu: arama TF-IDF ile yapılır
            notes.append(f"ℹ️ {e} TF-IDF ile arandı.")
            method = "tfidf"
            ranked = rec.search(extracted["query"], method=method,
                                filters=filters, top_k=SEARCH_K)
    # Gemini sıralaması istendi ama Gemini cevap vermediyse sonuçlar skora göre kalır
    if (ranked and method.startswith("gemini") and default_weights(method).rerank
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
if extracted:
    st.markdown("**Algılanan malzemeler:** " + " ".join(f"`{m}`" for m in extracted["display"]),
                text_alignment="center")
else:   # malzemesiz öneri
    nereden = "Her türden" if sonuc["group"] == "Hepsi" else f"**{sonuc['group']}** türünden"
    st.warning(f"{nereden}, ana malzemesi birbirinden farklı tarifler gösteriliyor. "
               "Elindeki malzemeleri yazarsan sana en uygun tarifleri bulurum.",
               title="Malzeme yazmadın", icon=":material/warning:")
#burada kullanıcının malzemeleri doğru yazılışlarına çeviriyor
query_to_display = dict(zip(extracted["query"], extracted["display"])) if extracted else {}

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
def malzeme_uyumu(r: dict, prev_score: float | None) -> None:
    """Aramadaki kartta: puan, elindekilerden kullanılan ve eksik malzemeler, öne alınma nedeni."""
    matched = [query_to_display.get(m, m) for m in r["matched_user"]]
    to_buy = [m for m in r["missing"] if m not in r["missing_pantry"]]
    missing_text = ", ".join(to_buy) or "yok"
    if r["missing_pantry"]:
        missing_text += f"  ·  *evde olabilir:* {', '.join(r['missing_pantry'])}"
    elif not to_buy:
        missing_text = "yok (tuz, yağ gibi temel malzemeler hariç)"
    st.progress(max(0.0, min(1.0, r["score"])), text=f"Uygunluk skoru: {r['score']:.2f}")
    st.markdown(
        f"✅ **Elindekilerden kullanılan:** {', '.join(matched) or '—'}  \n"
        f"🛒 **Eksik:** {missing_text}"
    )
    # Türk tarifleri birbirini tekrar edince araya giren dünya mutfağı tarifi
    if r.get("instead_of_repeat"):
        st.markdown("🌍 Türk mutfağı tarifleri birbirine çok benzediği için **dünya mutfağından** önerildi.")
    # Gemini'nin seçtiği ilk tarif çeşitlilik yüzünden öne alınmadı, not gösterilmez
    elif (prev_score is not None and r["score"] < prev_score and r.get("new_ingredients")
            and "llm_rank" not in r):
        new = ", ".join(query_to_display.get(m, m) for m in r["new_ingredients"])
        st.markdown(f"🔀 Önceki tariflerde olmayan **{new}** malzemeni kullandığı için öne alındı.")


def render_card(rank: int, r: dict, prev_score: float | None) -> None:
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
            st.markdown("  ·  ".join(meta))
            if extracted:
                malzeme_uyumu(r, prev_score)
            else:   # malzemesiz öneri: karşılaştırılacak malzeme yok
                gereken = [m for m in r["core"] if not is_staple(m)] or r["core"]
                st.markdown((f"⭐ **Ana malzeme:** {r['main']}  \n" if r["main"] else "")
                            + f"🛒 **Gerekenler:** {', '.join(gereken)}")
            with st.expander("Malzemeler ve yapılışı"):
                # "Hamuru için:" gibi bölüm başlıkları kalın yazılır
                st.markdown("\n".join(f"\n**{x}**\n" if x.endswith(":") else f"- {x}"
                                      for x in r["ingredients"]))
                st.markdown("\n".join(f"{i}. {s}" for i, s in enumerate(r["steps"], 1)))
                if r["note"]:
                    st.markdown(f"📝 {r['note']}")
            # Tarif listeden çıkar, yerine sıradaki tarif gelir
            st.button("Bunu gösterme", icon=":material/thumb_down:", type="tertiary",
                      key=f"gizle_{r['id']}", on_click=gizle, args=(r["id"],))


#sıra numarası gruplar boyunca devam eder: 2. grupta 6, 7, 8...
for rank, r in enumerate(top, start=bas + 1):
    render_card(rank, r, max((x["score"] for x in aday[: rank - 1]), default=None) if extracted else None)

# ---------------------------------------------------------------- Başka seçenekler
kalan = len(aday) - (bas + len(top))   # bu gruptan sonra gösterilecek tarif sayısı
if top:
    st.markdown(f"{bas + 1}–{bas + len(top)}. tarifler gösteriliyor · bu aramada {len(aday)} uygun tarif var",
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

if not extracted:   # malzemesiz öneride puanlama yok, panel gösterilmez
    st.stop()

# ---------------------------------------------------------------- Şeffaflık paneli
with st.expander("🔍 Nasıl çalışıyor?"):
    reranked = bool(ranked) and "llm_rank" in ranked[0]
    st.markdown(
        "**Akış:** Kullanıcı girdisi → Malzeme ayıklama → Vektörleştirme → Benzerlik ve sıralama → "
        + (f"Gemini ilk sonucu seçer (en iyi {config.RERANK_N} aday arasından) → " if reranked else "")
        + "Arayüz"
    )
    st.markdown("**Mutfak:** Önce Türk mutfağı önerilir; Türk tarifleri birbirini tekrar ederse araya "
                "dünya mutfağından uygun bir tarif girer.")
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
        "Skor": round(r["score"], 3),
        "Sıralama skoru (çeşitlilik ve mutfak dahil)": round(r["rank_score"], 3),
        "Tekrar yerine": "🌍" if r.get("instead_of_repeat") else "",
        "Gemini seçti": "✓" if "llm_rank" in r else "",
    } for r in ranked]), hide_index=True)
