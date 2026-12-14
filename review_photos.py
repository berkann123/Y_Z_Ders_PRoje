"""Fotoğraf kontrolü: tarifleri fotoğraflarıyla tek tek gör, yanlış eşleşmeleri düzelt.

Çalıştırma:  streamlit run review_photos.py

Her değişiklik anında kaydedilir: arşiv eşleşmeleri `data/foto_eslesme.json` dosyasına,
yüklenen kendi fotoğrafların `assets/images/<tarif kimliği>.<uzantı>` olarak.
Ana uygulama bir sonraki aramada yeni hali kullanır.
"""
import io
import json
import math
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

from src import config
from src.categories import CATEGORIES
from src.images import (ARCHIVE_DIR, EXTENSIONS, IMAGE_DIR, archive_credits, archive_photos,
                        credit_text, load_map, own_photo, save_map)

st.set_page_config(page_title="Fotoğraf kontrolü", page_icon="🖼️", layout="wide")

NONE = "— Fotoğraf yok —"
PER_PAGE, COLS = 30, 5


def load_recipes() -> list[dict]:
    recipes = []
    for cat in CATEGORIES:
        path = config.RECIPES_DIR / f"{cat.code}.json"
        if path.exists():
            for r in json.loads(path.read_text(encoding="utf-8")):
                recipes.append({"id": r["id"], "title": r["baslik"], "cat": cat.name, "emoji": cat.emoji})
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
    view = st.radio("Görünüm", ["Tarifler", f"Fotoğraf arşivi ({len(photos)})"])
    if view == "Tarifler":
        counts = {c.name: sum(r["cat"] == c.name for r in recipes) for c in CATEGORIES}
        cat = st.selectbox("Kategori", ["Hepsi", *counts],
                           format_func=lambda c: f"Hepsi ({len(recipes)})" if c == "Hepsi" else f"{c} ({counts[c]})")
        show = st.radio("Göster", ["Hepsi", "Fotoğraflı", "Temsili", "Fotoğrafsız"], horizontal=True,
                        help="Temsili: aynı yemeğin fotoğrafı bulunamadı, benzer bir yemeğin fotoğrafı kullanılıyor.")
        query = st.text_input("Ara (tarif adı ya da kod)")

st.title("🖼️ Fotoğraf kontrolü")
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
if pages > 1:
    page = st.sidebar.selectbox("Sayfa", range(1, pages + 1), key=f"page_{cat}_{show}_{query}",
                                format_func=lambda p: f"{p} / {pages}")
else:
    page = 1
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
            with st.popover("📤 Kendi fotoğrafın", width="stretch"):
                st.file_uploader("Fotoğraf seç", type=[e[1:] for e in EXTENSIONS], key=f"up_{rid}",
                                 on_change=upload_own, args=(rid, title))
                if own:
                    st.button("Kendi fotoğrafımı kaldır", key=f"del_{rid}",
                              on_click=remove_own, args=(rid, title))
