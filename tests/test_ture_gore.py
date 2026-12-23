"""Malzeme yazılmadığında yapılan öneri: seçilen türden, ana malzemesi farklı tarifler (Gemini kullanmaz)."""
import pytest

from src import config
from src.recommender import Filters, Recommender, is_world
from src.ture_gore import head, suggest


@pytest.fixture(scope="module")
def motor():
    if not config.RECIPES_PATH.exists():
        pytest.skip("İşlenmiş veri yok: önce `python -m src.preprocess` çalıştırın")
    return Recommender()


@pytest.mark.parametrize("ad, asil", [
    ("köftelik bulgur", "bulgur"), ("kuru fasulye", "fasulye"), ("hamsi balık", "hamsi"),
    ("kemiksiz tavuk göğüs", "tavuk"), ("domates salça", "domates"), ("nohut", "nohut"),
])
def test_malzemenin_asil_adi(ad, asil):
    assert head(ad) == asil


def test_bakliyat_ve_pilavlar_farkli_malzemelerden(motor):
    ilk5 = suggest(motor, Filters(group="Bakliyat ve Pilavlar"))[:5]
    assert {"nohut", "fasulye", "bulgur", "pirinç", "mercimek"} == {r["main_key"] for r in ilk5}
    assert {"Etli Nohut", "Etsiz Kuru Fasulye", "Sebzeli Bulgur Pilavı"} <= {r["title"] for r in ilk5}


def test_her_turde_ilk_bes_farkli_malzeme_ve_turk_mutfagi(motor):
    for grup in motor.groups:
        ilk5 = suggest(motor, Filters(group=grup))[:5]
        assert len({r["main_key"] for r in ilk5}) == 5, grup
        assert all(r["group"] == grup and not is_world(r) for r in ilk5), grup


def test_tur_secilmezse_her_tarif_baska_turden(motor):
    ilk5 = suggest(motor)[:5]
    assert len({r["group"] for r in ilk5}) == len({r["main_key"] for r in ilk5}) == 5


def test_yoresel_ve_sure_filtresi(motor):
    assert all("yöresel" in r["tags"] for r in suggest(motor, Filters(tag="yöresel")))
    kisa = suggest(motor, Filters(group="Çorbalar", max_minutes=30))
    assert kisa and all(r["total_min"] <= 30 for r in kisa)


def test_ayni_tarif_iki_kez_gelmez_ve_uygun_tarif_yoksa_liste_bos(motor):
    kimlikler = [r["id"] for r in suggest(motor, Filters(group="Tatlılar"), top_k=1000)]
    assert len(kimlikler) == len(set(kimlikler)) == (motor.df["group"] == "Tatlılar").sum()
    assert suggest(motor, Filters(max_minutes=-1)) == []
