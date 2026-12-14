"""Malzeme temizleme, eşleştirme ve sözlükle ayıklama (Gemini gerekmez)."""
import json

import pytest

from src import config
from src.ingredients import dictionary_extract, matches, split_ingredient_line


@pytest.mark.parametrize("satir, beklenen", [
    ("2 adet orta boy kuru soğan (ince doğranmış)", ["kuru soğan"]),
    ("1 tatlı kaşığı pulbiber", ["pul biber"]),
    ("Tuz, pul biber, nane", ["tuz", "pul biber", "nane"]),
    ("Hamuru için:", []),
])
def test_malzeme_satiri_cekirdek_ada_iner(satir, beklenen):
    assert split_ingredient_line(satir) == beklenen


@pytest.mark.parametrize("kullanici, tarif, eslesir", [
    ("soğan", "kuru soğan", True),
    ("tavuk", "tavuk göğüs", True),
    ("limon", "limon suyu", True),        # limonu olan limon suyunu da kullanabilir
    ("domates", "domates salça", False),  # türev ürün eşleşmez
    ("un", "galeta un", False),           # galeta unu un yerine geçmez
    ("biber", "pul biber", False),        # baharat yalnızca birebir eşleşir
])
def test_eslestirme_kurallari(kullanici, tarif, eslesir):
    assert matches(kullanici, tarif) is eslesir


@pytest.fixture(scope="module")
def sozluk():
    if not config.VOCAB_PATH.exists():
        pytest.skip("Sözlük yok: önce `python -m src.preprocess` çalıştırın")
    return set(json.loads(config.VOCAB_PATH.read_text(encoding="utf-8")))


@pytest.mark.parametrize("cumle, beklenen", [
    # "Elimde" içindeki "el" malzeme sanılmamalı
    ("Elimde tavuk but, patates ve havuç var.", ["tavuk but", "patates", "havuç"]),
    ("Elimde kıyma, kuru soğan ve galeta un var.", ["kıyma", "kuru soğan", "galeta un"]),
    # çoğul ve iyelik ekleri atılır
    ("Evde domateslerim ve biberlerim var", ["domates", "biber"]),
    # "el" bir malzeme adının parçasıysa kalır
    ("ras el hanout, tavuk", ["ras el hanout", "tavuk"]),
])
def test_sozlukle_ayiklama(sozluk, cumle, beklenen):
    assert dictionary_extract(cumle, sozluk) == beklenen
