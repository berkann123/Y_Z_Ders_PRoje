"""Tarif testinin kendisi doğru ölçüyor mu? (Gemini kullanmaz)"""
import pytest

from src import config
from src.ingredients import is_staple
from src.recommender import Recommender
from src.tarif_testi import GEMINI_SAMPLE, build_queries, gemini_sample, summarize


@pytest.fixture(scope="module")
def motor():
    if not config.RECIPES_PATH.exists():
        pytest.skip("İşlenmiş veri yok: önce `python -m src.preprocess` çalıştırın")
    return Recommender()


@pytest.mark.parametrize("n", [3, 5])
def test_sorgular_ayni_malzemeler_ama_karisik_sirada(motor, n):
    sorgular = build_queries(motor, n)
    karisik = 0
    for q, core in zip(sorgular, motor.df["core"]):
        ilk_n = list(dict.fromkeys(c for c in core if not is_staple(c)))[:n] or list(dict.fromkeys(core))[:n]
        assert sorted(q["query"]) == sorted(ilk_n)
        karisik += q["query"] != ilk_n
    assert karisik > 0.7 * len(sorgular)   # 3 malzemede 6 sıradan 5'i farklıdır


def test_sorgular_her_calistirmada_ayni(motor):
    assert [q["query"] for q in build_queries(motor)] == [q["query"] for q in build_queries(motor)]


def test_gemini_ornegi_olcum_yarisindan_ve_butun_turlerden(motor):
    ornek = gemini_sample(build_queries(motor))
    assert len({q["id"] for q in ornek}) == GEMINI_SAMPLE
    assert {q["half"] for q in ornek} == {"ölçüm"}
    assert {q["group"] for q in ornek} == set(motor.groups)


def test_ozet_bulma_ve_uygun_ayri_sayilir():
    # 1. sorguda tarif ilk sırada; 2.'de uygun başka tarif ilk sırada, kendisi 4.; 3.'de ikisi de yok
    s = summarize([{"rank": 1, "fit": 1}, {"rank": 4, "fit": 1}, {"rank": None, "fit": None}])
    assert (s["at1"], s["at5"], s["fit1"], s["fit5"]) == pytest.approx((1 / 3, 2 / 3, 2 / 3, 2 / 3))
    assert s["mrr"] == pytest.approx((1 + 1 / 4) / 3)
