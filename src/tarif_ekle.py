"""Arayüzden yeni tarif ekleme: doğrulama, kategori dosyasına yazma, indeksleri yeniden kurma.

Fotoğraf arayüzündeki (review_photos.py) "Yeni tarif ekle" formu bu dosyayı kullanır.
"""
import json
import re
import subprocess
import sys

from . import config, llm
from .categories import BY_CODE
from .ingredients import split_ingredient_line, tr_lower

# Domuz eti ve alkol yasak. Parantez içi açıklamalar ("üzüm suyu (mirin yerine)") ve
# "şarap sirkesi" sayılmaz. tests/test_veri.py de bu kuralı kullanır.
YASAK = re.compile(r"\b(domuz\w*|jambon\w*|bacon|pancetta|prosciutto|rakı\w*|votka\w*|viski\w*|"
                   r"konyak\w*|bira|likör\w*|şarap(?!\s+sirke)\w*|mirin|sake)\b", re.IGNORECASE)


def yasak_malzemeler(malzemeler: list[str]) -> list[str]:
    """Domuz eti ya da alkol içeren malzeme satırları."""
    return [s for s in malzemeler if YASAK.search(re.sub(r"\([^)]*\)", " ", s))]


def satirlar(metin: str) -> list[str]:
    """Metin kutusundaki her dolu satır bir öğe ("1. Soğanı doğrayın." -> "Soğanı doğrayın.")."""
    out = []
    for line in metin.splitlines():
        line = re.sub(r"^\s*(\d+[.)]|[-•*])\s+", "", line).strip()
        if line:
            out.append(line)
    return out


def _dosya(code: str):
    return config.RECIPES_DIR / f"{code}.json"


def _oku(code: str) -> list[dict]:
    path = _dosya(code)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def sonraki_kimlik(code: str) -> str:
    """Kategorideki en büyük sıra numarasının bir fazlası: corba-164 varsa corba-165."""
    sayilar = [int(m.group(1)) for r in _oku(code)
               if (m := re.fullmatch(rf"{code}-(\d+)", str(r.get("id", ""))))]
    return f"{code}-{max(sayilar, default=0) + 1:03d}"


def _baslik_anahtari(baslik: str) -> str:
    return re.sub(r"[^a-zçğıöşü0-9]", "", tr_lower(baslik))


def dogrula(code: str, tarif: dict) -> tuple[list[str], list[str]]:
    """Dönüş: (hatalar, uyarılar). Hata varsa tarif kaydedilmez."""
    hatalar, uyarilar = [], []
    if code not in BY_CODE:
        hatalar.append("Geçerli bir kategori seç.")
    baslik = tarif.get("baslik", "").strip()
    if not baslik:
        hatalar.append("Tarif adı boş olamaz.")
    if not tarif.get("malzemeler"):
        hatalar.append("En az bir malzeme satırı yaz.")
    if not tarif.get("yapilis"):
        hatalar.append("En az bir yapılış adımı yaz.")
    if yasak := yasak_malzemeler(tarif.get("malzemeler", [])):
        hatalar.append("Domuz eti ve alkol içeren malzeme eklenemez: " + "; ".join(yasak))
    if baslik:
        anahtar = _baslik_anahtari(baslik)
        for c in BY_CODE:
            for r in _oku(c):
                if _baslik_anahtari(r.get("baslik", "")) == anahtar:
                    hatalar.append(f"Bu adla bir tarif zaten var: {r['id']} ({r['baslik']}).")
    cekirdek = {c for s in tarif.get("malzemeler", []) for c in split_ingredient_line(s)}
    if tarif.get("malzemeler") and len(cekirdek) < 2:
        uyarilar.append(f"Malzemelerden yalnızca {sorted(cekirdek)} ayıklanabildi; "
                        "her satıra bir malzeme yazdığından emin ol.")
    return hatalar, uyarilar


def kaydet(code: str, tarif: dict) -> str:
    """Tarifi kategori dosyasının sonuna ekler, verdiği kimliği döndürür."""
    tarifler = _oku(code)
    rid = sonraki_kimlik(code)
    tarifler.append({"id": rid, **tarif})
    text = json.dumps(tarifler, ensure_ascii=False, indent=2) + "\n"
    _dosya(code).write_text(text, encoding="utf-8")
    return rid


def indeksleri_kur() -> tuple[bool, str]:
    """Arama indekslerini yeniden kurar (python -m src.preprocess). Kurulu olan indeksler korunur:
    yerel embedding varsa o da yenilenir; Gemini'ye yalnızca yeni tarif gönderilir."""
    komut = [sys.executable, "-m", "src.preprocess"]
    if config.EMB_PATH.exists():
        komut.append("--embeddings")
    if llm.available() and config.gemini_emb_path(config.GEMINI_EMBED_MODEL).exists():
        komut.append("--gemini")
    sonuc = subprocess.run(komut, cwd=config.ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    return sonuc.returncode == 0, (sonuc.stdout + sonuc.stderr).strip()
