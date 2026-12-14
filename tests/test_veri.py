"""Tarif verisinin kuralları: benzersiz kimlik, fotoğraf, domuz eti ve alkol yok."""
import json
import re

import pytest

from src import config

FOTO_ESLESME = config.ROOT / "data" / "foto_eslesme.json"
COMMONS = config.ROOT / "assets" / "images" / "commons"

# Parantez içi açıklamalar ("üzüm suyu (mirin yerine)") ve sirke ("şarap sirkesi") hariç tutulur
YASAK = re.compile(r"\b(domuz\w*|jambon\w*|bacon|pancetta|prosciutto|rakı\w*|votka\w*|viski\w*|"
                   r"konyak\w*|bira|likör\w*|şarap(?!\s+sirke)\w*|mirin|sake)\b", re.IGNORECASE)


@pytest.fixture(scope="module")
def tarifler():
    out = []
    for dosya in sorted(config.RECIPES_DIR.glob("*.json")):
        out.extend(json.loads(dosya.read_text(encoding="utf-8")))
    return out


def test_kimlikler_benzersiz(tarifler):
    kimlikler = [t["id"] for t in tarifler]
    assert len(kimlikler) == len(set(kimlikler))


def test_her_tarifin_zorunlu_alanlari_var(tarifler):
    for t in tarifler:
        assert t["baslik"].strip(), t["id"]
        assert t["malzemeler"], t["id"]
        assert t["yapilis"], t["id"]


def test_malzemelerde_domuz_ve_alkol_yok(tarifler):
    bulunan = []
    for t in tarifler:
        for satir in t["malzemeler"]:
            metin = re.sub(r"\([^)]*\)", " ", satir if isinstance(satir, str) else json.dumps(satir))
            if YASAK.search(metin):
                bulunan.append((t["id"], satir))
    assert not bulunan


def test_her_tarifin_fotografi_var(tarifler):
    eslesme = json.loads(FOTO_ESLESME.read_text(encoding="utf-8"))
    eksik = [t["id"] for t in tarifler
             if t["id"] not in eslesme or not (COMMONS / eslesme[t["id"]]["foto"]).exists()]
    assert not eksik
