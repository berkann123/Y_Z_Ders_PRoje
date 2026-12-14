"""Öneri motoru, TF-IDF ile (bilgisayarda çalışır, Gemini kotası harcamaz)."""
import pytest

from src import config
from src.recommender import Filters, Recommender


@pytest.fixture(scope="module")
def motor():
    if not config.RECIPES_PATH.exists():
        pytest.skip("İşlenmiş veri yok: önce `python -m src.preprocess` çalıştırın")
    return Recommender()


def ara(motor, malzemeler, **kw):
    return motor.search(malzemeler, method="tfidf", **kw)


def test_en_fazla_bes_sonuc_ve_her_biri_malzeme_kullanir(motor):
    sonuc = ara(motor, ["kıyma", "patlıcan", "domates", "soğan"])
    assert 0 < len(sonuc) <= config.TOP_K
    assert all(r["matched_user"] for r in sonuc)


@pytest.mark.parametrize("malzemeler, beklenen", [
    (["kıyma", "patlıcan", "domates", "soğan"], "karnıyarık"),
    (["mercimek", "soğan", "havuç"], "mercimek çorbası"),
])
def test_bilinen_yemek_ilk_bese_girer(motor, malzemeler, beklenen):
    basliklar = [r["title"].lower() for r in ara(motor, malzemeler)]
    assert any(beklenen in b for b in basliklar), basliklar


def test_bos_girdi_bos_liste(motor):
    assert ara(motor, []) == []


def test_kategori_filtresi(motor):
    grup = motor.groups[0]
    sonuc = ara(motor, ["soğan", "domates"], filters=Filters(group=grup))
    assert sonuc and all(r["group"] == grup for r in sonuc)


def test_sure_filtresi(motor):
    sonuc = ara(motor, ["yumurta", "domates", "biber"], filters=Filters(max_minutes=20))
    assert all(r["total_min"] is not None and r["total_min"] <= 20 for r in sonuc)
