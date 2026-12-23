"""Fotoğraf kontrolü: tarifleri fotoğraflarıyla tek tek gör, yanlış eşleşmeleri düzelt,
yeni tarif ekle.

Çalıştırma:  streamlit run review_photos.py

Her değişiklik anında kaydedilir: arşiv eşleşmeleri `data/foto_eslesme.json` dosyasına,
yüklenen kendi fotoğrafların `assets/images/<tarif kimliği>.<uzantı>` olarak.
Ana uygulama bir sonraki aramada yeni hali kullanır.
"Yeni tarif ekle" görünümü tarifi kategori dosyasına (`data/recipes/<kod>.json`) yazar ve
arama indekslerini yeniden kurar (bkz. src/tarif_ekle.py).
"""
import io
import json
import math
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageOps

from src import config, tarif_ekle
from src.categories import CATEGORIES
from src.images import (ARCHIVE_DIR, EXTENSIONS, IMAGE_DIR, archive_credits, archive_photos,
                        credit_text, load_map, own_photo, save_map)

st.set_page_config(page_title="Fotoğraf kontrolü", page_icon="🖼️", layout="wide")

NONE = "— Fotoğraf yok —"
NEW_RECIPE = "➕ Yeni tarif ekle"
PER_PAGE, COLS = 30, 5


def load_recipes() -> list[dict]:
    recipes = []
    for cat in CATEGORIES:
        path = config.RECIPES_DIR / f"{cat.code}.json"
        if path.exists():
            for r in json.loads(path.read_text(encoding="utf-8")):
                recipes.append({"id": r["id"], "title": r["baslik"], "cat": cat.name, "emoji": cat.emoji,
                                "tags": r.get("etiketler", [])})
    return recipes


@st.cache_data(max_entries=2000, show_spinner=False)
def thumbnail(path: str, mtime: float) -> bytes:
    """Kartlar aynı boyda dursun diye 4:3 kırpılmış küçük kopya (mtime değişince yenilenir)."""
    img = ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert("RGB"), (480, 360))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def show_thumb(path: Path) -> None:
    st.image(thumbnail(str(path), path.stat().st_mtime), width="stretch")


def placeholder(emoji: str) -> None:
    st.markdown(
        f"<div style='aspect-ratio:4/3;display:flex;align-items:center;justify-content:center;"
        f"font-size:4rem;background:rgba(128,128,128,.12);border-radius:.5rem'>{emoji}</div>",
        unsafe_allow_html=True,
    )


def tr_lower(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


# ---------------------------------------------------------------- Kaydetme
def set_archive(rid: str, title: str) -> None:
    choice = st.session_state[f"sel_{rid}"]
    mapping = dict(load_map())
    if choice == NONE:
        mapping.pop(rid, None)
        st.toast(f"{title}: arşiv fotoğrafı kaldırıldı")
    else:
        mapping[rid] = {"baslik": title, "foto": choice}
        st.toast(f"{title} → {Path(choice).stem}")
    save_map(mapping)


def upload_own(rid: str, title: str) -> None:
    file = st.session_state.get(f"up_{rid}")
    if file is None:
        return
    ext = Path(file.name).suffix.lower()
    for old in EXTENSIONS:  # tarifin tek bir kendi fotoğrafı olur
        (IMAGE_DIR / f"{rid}{old}").unlink(missing_ok=True)
    (IMAGE_DIR / f"{rid}{ext}").write_bytes(file.getvalue())
    st.toast(f"{title}: kendi fotoğrafın kaydedildi")


def remove_own(rid: str, title: str) -> None:
    if path := own_photo(rid):
        path.unlink()
        st.toast(f"{title}: kendi fotoğrafın kaldırıldı")


# ---------------------------------------------------------------- Yeni tarif
def new_recipe_form(recipes: list[dict], photos: list[str]) -> None:
    """Tarifi doğrular, kategori dosyasına sıradaki kimlikle yazar, fotoğrafını bağlar,
    istenirse arama indekslerini yeniden kurar."""
    st.caption("Tarif, seçtiğin kategorinin dosyasına sıradaki kimlikle kaydedilir. Malzemelerde ve "
               "yapılışta **her satıra bir öğe** yaz. Domuz eti ve alkol içeren malzeme kabul edilmez.")
    all_tags = sorted({t for r in recipes for t in r["tags"]}, key=tr_lower)
    with st.form("yeni_tarif", clear_on_submit=False):
        c1, c2 = st.columns([2, 3])
        cat = c1.selectbox("Kategori", CATEGORIES, format_func=lambda c: f"{c.emoji} {c.name}")
        title = c2.text_input("Tarif adı", placeholder="ör. Yayla Çorbası")
        c3, c4 = st.columns(2)
        servings = c3.number_input("Porsiyon (isteğe bağlı)", min_value=0, max_value=50, value=0,
                                   help="0 bırakırsan porsiyon yazılmaz.")
        minutes = c4.number_input("Süre, dakika (isteğe bağlı)", min_value=0, max_value=1440, value=0,
                                  help="Aktif hazırlık + pişirme süresi. 0 bırakırsan süre yazılmaz.")
        tags = st.multiselect("Etiketler (isteğe bağlı)", all_tags, accept_new_options=True,
                              placeholder="ör. vejetaryen, fırın, yöresel… listede yoksa yazıp Enter'a bas")
        ingredients = st.text_area("Malzemeler (her satıra bir malzeme)", height=200,
                                   placeholder="1 su bardağı pirinç\n2 su bardağı yoğurt\n1 adet yumurta\nTuz")
        steps = st.text_area("Yapılış (her satıra bir adım)", height=200,
                             placeholder="Pirinci haşlayın.\nYoğurdu yumurtayla çırpıp terbiye hazırlayın.")
        note = st.text_input("Not (isteğe bağlı)", placeholder="ör. Bu ölçülerle 4 kase çıkar.")
        st.markdown("**Fotoğraf** (isteğe bağlı; ikisi de verilirse kendi fotoğrafın gösterilir)")
        p1, p2 = st.columns(2)
        archive = p1.selectbox("Arşivden seç", [NONE, *photos],
                               format_func=lambda f: f if f == NONE else Path(f).stem)
        upload = p2.file_uploader("Kendi fotoğrafını yükle", type=[e[1:] for e in EXTENSIONS])
        rebuild = st.checkbox("Kaydettikten sonra arama indekslerini güncelle", value=True,
                              help="Ana uygulamanın yeni tarifi araması için gerekli. Birkaç dakika sürebilir; "
                                   "kapatırsan daha sonra `python -m src.preprocess` çalıştırmalısın.")
        submitted = st.form_submit_button("Tarifi kaydet", type="primary")

    if not submitted:
        return
    recipe = {"baslik": title.strip()}
    if servings:
        recipe["porsiyon"] = int(servings)
    if minutes:
        recipe["sure_dk"] = int(minutes)
    if tags:
        recipe["etiketler"] = [t.strip() for t in tags if t.strip()]
    recipe["malzemeler"] = tarif_ekle.satirlar(ingredients)
    recipe["yapilis"] = tarif_ekle.satirlar(steps)
    if note.strip():
        recipe["not"] = note.strip()

    errors, warnings = tarif_ekle.dogrula(cat.code, recipe)
    for e in errors:
        st.error(e)
    if errors:
        return
    for w in warnings:
        st.warning(w)

    rid = tarif_ekle.kaydet(cat.code, recipe)
    if archive != NONE:
        mapping = dict(load_map())
        mapping[rid] = {"baslik": recipe["baslik"], "foto": archive}
        save_map(mapping)
    if upload is not None:
        (IMAGE_DIR / f"{rid}{Path(upload.name).suffix.lower()}").write_bytes(upload.getvalue())
    st.success(f"**{recipe['baslik']}** kaydedildi: `{rid}` ({cat.name})")
    if archive == NONE and upload is None:
        st.info("Tarifin fotoğrafı yok. \"Tarifler\" görünümünden sonradan ekleyebilirsin.")

    if rebuild:
        with st.spinner("Arama indeksleri güncelleniyor…"):
            ok, output = tarif_ekle.indeksleri_kur()
        if ok:
            st.success("Arama indeksleri güncellendi; ana uygulama yeni tarifi bir sonraki aramada bulur.")
        else:
            st.error("İndeksler güncellenemedi. Tarif kaydedildi; hatayı düzeltip "
                     "`python -m src.preprocess` komutunu çalıştır.")
        with st.expander("Ön işleme çıktısı"):
            st.code(output or "(çıktı yok)", language=None)
    else:
        st.info("Arama indeksleri güncellenmedi. Ana uygulamada görünmesi için "
                "`python -m src.preprocess` komutunu çalıştır.")


# ---------------------------------------------------------------- Sayfa
recipes = load_recipes()
mapping = load_map()
photos = archive_photos()
options = [NONE, *photos]
uses: dict[str, list[str]] = {}
for r in recipes:
    if r["id"] in mapping:
        uses.setdefault(mapping[r["id"]]["foto"], []).append(r["title"])
own_ids = {r["id"] for r in recipes if own_photo(r["id"])}

with st.sidebar:
    st.header("🖼️ Fotoğraf kontrolü")
    view = st.radio("Görünüm", ["Tarifler", f"Fotoğraf arşivi ({len(photos)})", NEW_RECIPE])
    if view == "Tarifler":
        counts = {c.name: sum(r["cat"] == c.name for r in recipes) for c in CATEGORIES}
        cat = st.selectbox("Kategori", ["Hepsi", *counts],
                           format_func=lambda c: f"Hepsi ({len(recipes)})" if c == "Hepsi" else f"{c} ({counts[c]})")
        show = st.radio("Göster", ["Hepsi", "Fotoğraflı", "Temsili", "Fotoğrafsız"], horizontal=True,
                        help="Temsili: aynı yemeğin fotoğrafı bulunamadı, benzer bir yemeğin fotoğrafı kullanılıyor.")
        query = st.text_input("Ara (tarif adı ya da kod)")

if view == NEW_RECIPE:
    st.header(NEW_RECIPE)
    new_recipe_form(recipes, photos)
    st.stop()

st.header("🖼️ Fotoğraf kontrolü")
with_photo = sum(r["id"] in mapping or r["id"] in own_ids for r in recipes)
# Temsili: aynı yemeğin fotoğrafı yok, benzer yemeğin fotoğrafı kullanılıyor (kendi fotoğrafın varsa o gösterilir)
representative = {r["id"] for r in recipes
                  if mapping.get(r["id"], {}).get("temsili") and r["id"] not in own_ids}
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Tarif", len(recipes))
m2.metric("Arşiv fotoğrafı", sum(r["id"] in mapping and r["id"] not in own_ids for r in recipes))
m3.metric("Temsili", len(representative))
m4.metric("Kendi fotoğrafın", len(own_ids))
m5.metric("Fotoğrafsız", len(recipes) - with_photo)

if view != "Tarifler":
    st.caption("Wikimedia Commons'tan alınmış ücretsiz lisanslı fotoğraflar ve onları kullanan tarifler.")
    credits = archive_credits()
    for start in range(0, len(photos), 6):
        for col, name in zip(st.columns(6), photos[start:start + 6]):
            with col.container(border=True):
                show_thumb(ARCHIVE_DIR / name)
                used = uses.get(name, [])
                st.markdown(f"**{Path(name).stem}** · {len(used)} tarif")
                if used:
                    st.caption(", ".join(used))
                if name in credits:
                    st.caption(credit_text(credits[name]))
    st.stop()

st.caption("Yanlış fotoğrafı açılır listeden değiştir ya da **— Fotoğraf yok —** seç; değişiklik anında "
           "kaydedilir. 📤 ile tarife kendi fotoğrafını yükleyebilirsin; kendi fotoğrafın arşivden önce gelir. "
           "Listeden elle seçtiğin fotoğraf artık temsili sayılmaz.")


def scroll_to_top() -> None:
    """Alttaki düğmeyle sayfa değişince yeni sayfanın başına çık."""
    components.html("<script>window.parent.document.querySelectorAll('section, [data-testid=stMain]')"
                    ".forEach(e => e.scrollTo({top: 0}));</script>", height=0)


PREV, NEXT = "◀ Önceki", "Sonraki ▶"


def page_numbers(page: int, pages: int) -> list:
    """Gösterilecek düğmeler: ilk, son ve seçilinin iki yanı; atlanan aralığa "…" girer.
    "…" düğmesi ("gap", a, b) olarak saklanır, basılınca o aralığın ortasına gider.
    Ör. 1/60 -> 1 2 3 … 60   10/60 -> 1 … 8 9 10 11 12 … 60"""
    nums = sorted({1, pages, *range(max(1, page - 2), min(pages, page + 2) + 1)})
    out: list = []
    for prev, cur in zip([None, *nums], nums):
        if prev is not None and cur - prev > 1:
            out.append(("gap", prev + 1, cur - 1))
        out.append(cur)
    return out


def go_to(key: str, pills_key: str, page: int, pages: int) -> None:
    """Alttaki düğmelerden birine basılınca gösterilen sayfayı değiştirir."""
    choice = st.session_state.get(pills_key)
    if isinstance(choice, tuple):                     # "…" -> atlanan aralığın ortası
        target = (choice[1] + choice[2]) // 2
    else:
        target = {PREV: page - 1, NEXT: page + 1}.get(choice, choice)
    if isinstance(target, int) and 1 <= target <= pages and target != page:
        st.session_state[key] = target
        st.session_state.scroll_top = True


def jump(key: str, jump_key: str) -> None:
    """Açılır listeden seçilen sayfaya git."""
    st.session_state[key] = st.session_state[jump_key]
    st.session_state.scroll_top = True


def pagination(key: str, page: int, pages: int) -> None:
    """Listenin altında: ◀ Önceki · sayfa numaraları · Sonraki ▶ ve yanında 1..son sayfa açılır listesi.
    Dar ekranda alt alta geçer."""
    st.divider()
    options = [*([PREV] if page > 1 else []), *page_numbers(page, pages), *([NEXT] if page < pages else [])]
    pills_key = f"pg_{key}_{page}"   # her sayfada yeni anahtar: seçili değer hep o sayfa olur
    jump_key = f"jump_{key}_{page}"
    left, right = st.columns([5, 1], vertical_alignment="center")
    right.selectbox("Sayfaya git", range(1, pages + 1), index=page - 1, key=jump_key,
                    format_func=lambda p: f"{p} / {pages}", label_visibility="collapsed",
                    on_change=jump, args=(key, jump_key))
    left.pills("Sayfalar", options, default=page, required=True, key=pills_key, label_visibility="collapsed",
             format_func=lambda o: "…" if isinstance(o, tuple) else str(o),
             on_change=go_to, args=(key, pills_key, page, pages), width="stretch", wrap=True)
    st.caption(f"Sayfa {page} / {pages} · {len(shown)} tarif")


def visible(r: dict) -> bool:
    """Sol menüdeki "Göster" seçimine uyuyor mu?"""
    has_photo = r["id"] in mapping or r["id"] in own_ids
    return {"Hepsi": True, "Fotoğraflı": has_photo, "Temsili": r["id"] in representative,
            "Fotoğrafsız": not has_photo}[show]


shown = [r for r in recipes
         if (cat == "Hepsi" or r["cat"] == cat) and visible(r)
         and (not query.strip() or tr_lower(query.strip()) in tr_lower(f"{r['title']} {r['id']}"))]
if not shown:
    st.info("Bu filtrelerle tarif yok.")
    st.stop()

pages = math.ceil(len(shown) / PER_PAGE)
# Sayfa, listenin altındaki düğmelerle ve açılır listeyle seçilir;
# filtre değişince sayfa 1'den başlar (anahtar filtreye göre değişir)
page_key = f"page_{cat}_{show}_{query}"
page = min(max(st.session_state.get(page_key, 1), 1), pages)
if st.session_state.pop("scroll_top", False):
    scroll_to_top()
st.sidebar.caption(f"{len(shown)} tarif gösteriliyor")
chunk = shown[(page - 1) * PER_PAGE: page * PER_PAGE]

for start in range(0, len(chunk), COLS):
    for col, r in zip(st.columns(COLS), chunk[start:start + COLS]):
        rid, title = r["id"], r["title"]
        current = mapping.get(rid, {}).get("foto")
        own = own_photo(rid)
        with col.container(border=True):
            if own:
                show_thumb(own)
            elif current and (ARCHIVE_DIR / current).exists():
                show_thumb(ARCHIVE_DIR / current)
            else:
                placeholder(r["emoji"])
            st.markdown(f"**{title}**")
            st.caption(f"`{rid}` · {r['cat']}" + ("  ·  📷 kendi fotoğrafın" if own else "")
                       + ("  ·  🔁 temsili" if rid in representative else ""))
            st.selectbox("Arşiv fotoğrafı", options, key=f"sel_{rid}",
                         index=options.index(current) if current in options else 0,
                         format_func=lambda f: f if f == NONE else Path(f).stem,
                         on_change=set_archive, args=(rid, title), label_visibility="collapsed")
            with st.popover("📤 Yükle", width="stretch"):
                st.file_uploader("Fotoğraf seç", type=[e[1:] for e in EXTENSIONS], key=f"up_{rid}",
                                 on_change=upload_own, args=(rid, title))
                if own:
                    st.button("Kendi fotoğrafımı kaldır", key=f"del_{rid}",
                              on_click=remove_own, args=(rid, title))

if pages > 1:
    pagination(page_key, page, pages)
