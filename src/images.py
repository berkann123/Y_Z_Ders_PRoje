"""Tarif fotoğrafları.

Bir tarifin fotoğrafı iki yerden gelir; ilk bulunan kullanılır:

1. **Kendi fotoğrafın:** `assets/images/<tarif kimliği>.jpg` (ör. et-001.jpg; .jpeg, .png, .webp de olur).
2. **Wikimedia Commons arşivi:** `data/foto_eslesme.json` tarifi `assets/images/commons/` içindeki
   bir fotoğrafa bağlar. Arşiv fotoğrafları ücretsiz lisanslıdır (CC BY, CC BY-SA, CC0, kamu malı);
   lisans gereği altlarında fotoğrafçı ve lisans yazılır (`assets/images/commons/credits.json`).

Aynı yemeğin fotoğrafı yoksa benzer yemeğin fotoğrafı "temsili" diye işaretlenir. Eşleşmeler
`streamlit run review_photos.py` ile tek tek kontrol edilip düzeltilebilir.
"""
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import config

IMAGE_DIR = config.ROOT / "assets" / "images"
ARCHIVE_DIR = IMAGE_DIR / "commons"
CREDITS_PATH = ARCHIVE_DIR / "credits.json"
MAP_PATH = config.DATA_DIR / "foto_eslesme.json"
EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


@dataclass(frozen=True)
class Photo:
    path: Path
    credit: str | None = None   # arşiv fotoğrafında Markdown kaynak satırı


def own_photo(recipe_id: str) -> Path | None:
    """Kullanıcının tarif kimliğiyle koyduğu fotoğraf."""
    for ext in EXTENSIONS:
        path = IMAGE_DIR / f"{recipe_id}{ext}"
        if path.exists():
            return path
    return None


def _mtime(path: Path) -> float:
    return path.stat().st_mtime if path.exists() else 0.0


@lru_cache(maxsize=8)
def _read_json(path: Path, mtime: float) -> dict:
    # mtime anahtarın parçası: dosya değişince yeniden okunur
    return json.loads(path.read_text(encoding="utf-8")) if mtime else {}


def load_map() -> dict[str, dict]:
    """Tarif kimliği → {"baslik", "foto"}. Önbellekten gelir; değiştirmeden önce kopyala."""
    return _read_json(MAP_PATH, _mtime(MAP_PATH))


def save_map(mapping: dict[str, dict]) -> None:
    text = json.dumps(dict(sorted(mapping.items())), ensure_ascii=False, indent=2) + "\n"
    MAP_PATH.write_text(text, encoding="utf-8")


def archive_credits() -> dict[str, dict]:
    """Arşiv dosya adı → kaynak bilgisi (author, license, license_url, source)."""
    return {v["file"]: v for v in _read_json(CREDITS_PATH, _mtime(CREDITS_PATH)).values()}


def archive_photos() -> list[str]:
    """Arşivdeki fotoğrafların dosya adları."""
    return sorted(p.name for p in ARCHIVE_DIR.iterdir() if p.suffix.lower() in EXTENSIONS)


def _url(u: str) -> str:
    return u.replace("(", "%28").replace(")", "%29")


def credit_text(info: dict, representative: bool = False) -> str:
    """Lisansın istediği kaynak satırı: fotoğrafçı, lisans ve Commons bağlantısı.
    representative=True: fotoğraf tarifin kendisini değil, benzer bir yemeği gösterir (temsili)."""
    author = info.get("author", "").strip()
    m = re.match(r"No machine-readable author provided\. (.+) assumed", author)
    if m:
        author = m.group(1)
    if not author or author == "Bilinmiyor":
        author = "Wikimedia Commons"
    parts = [f"[{author}]({_url(info['source'])})" if info.get("source") else author]
    lic = info.get("license", "")
    if lic:
        parts.append(f"[{lic}]({_url(info['license_url'])})" if info.get("license_url") else lic)
    if info.get("degisiklik"):   # lisans, fotoğraf değiştirildiyse belirtilmesini ister (ör. "kırpıldı")
        parts.append(info["degisiklik"])
    prefix = "Temsili fotoğraf (benzer yemek) · " if representative else ""
    return prefix + "Fotoğraf: " + " · ".join(parts)


def photo_for(recipe_id: str) -> Photo | None:
    if own := own_photo(recipe_id):
        return Photo(own)
    entry = load_map().get(recipe_id)
    if entry and (path := ARCHIVE_DIR / entry["foto"]).exists():
        # "temsili": aynı yemeğin fotoğrafı bulunamadı, benzer bir yemeğin fotoğrafı gösteriliyor
        representative = bool(entry.get("temsili"))
        info = archive_credits().get(entry["foto"])
        if info:
            return Photo(path, credit_text(info, representative))
        return Photo(path, "Temsili fotoğraf (benzer yemek)" if representative else None)
    return None
