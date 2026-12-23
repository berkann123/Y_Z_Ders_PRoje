"""Öneri motoru, TF-IDF ile (bilgisayarda çalışır, Gemini kotası harcamaz)."""
import numpy as np
import pytest

from src import config
from src.recommender import REPEAT_LIMIT, WORLD_TAG, Filters, Recommender, is_world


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


# ---- Mutfak kuralı: önce Türk mutfağı, Türk tarifleri tekrar edince dünya mutfağı

def tarif(no, skor, dunya=False):
    """Kuralı denemek için uydurma sonuç."""
    return {"row": no, "id": str(no), "score": skor, "matched_user": ["kabak"],
            "tags": [WORLD_TAG] if dunya else []}


def sirala(tarifler, benzer, k=5):
    """`benzer`: birbirinin tekrarı olan tariflerin numaraları."""
    def tablo(satirlar):
        return np.array([[a in benzer and b in benzer for b in satirlar] for a in satirlar])
    secilen = Recommender._diversify(sorted(tarifler, key=lambda r: -r["score"]), {"kabak": 1.0, "un": 0.5}, 0.0, k,
                                     turk=0.03, gap=0.06, similar=tablo)
    return [r["row"] for r in secilen]


def test_turk_tarifi_az_farkla_gerideyken_one_gecer():
    assert sirala([tarif(1, 0.81, dunya=True), tarif(2, 0.80)], set()) == [2, 1]


def test_cok_daha_uygun_dunya_tarifi_onde_kalir():
    assert sirala([tarif(1, 0.81, dunya=True), tarif(2, 0.70)], set()) == [1, 2]


def test_tekrar_eden_turk_tariflerinin_arasina_dunya_tarifi_girer():
    turk = [tarif(i, 0.80 - i / 1000) for i in range(1, 6)]
    dunya = [tarif(i, 0.76, dunya=True) for i in (10, 11, 12)]
    assert sirala(turk + dunya, {1, 2, 3, 4, 5}) == [1, 2, 10, 3, 11]


def test_turk_tarifleri_farkliysa_dunya_tarifi_araya_girmez():
    turk = [tarif(i, 0.80 - i / 1000) for i in range(1, 6)]
    assert sirala([*turk, tarif(10, 0.76, dunya=True)], set()) == [1, 2, 3, 4, 5]


def test_uygun_olmayan_dunya_tarifi_tekrar_olsa_da_girmez():
    turk = [tarif(i, 0.80 - i / 1000) for i in range(1, 6)]
    assert sirala([*turk, tarif(10, 0.60, dunya=True)], {1, 2, 3, 4, 5}) == [1, 2, 3, 4, 5]


def test_ana_malzemeyi_kullanmayan_dunya_tarifi_araya_girmez():
    turk = [tarif(i, 0.80 - i / 1000) for i in range(1, 6)]
    baska = {**tarif(10, 0.76, dunya=True), "matched_user": ["un"]}   # kabak yok
    assert sirala([*turk, baska], {1, 2, 3, 4, 5}) == [1, 2, 3, 4, 5]


def test_gercek_aramada_ilk_sonuc_turk_mutfagindan(motor):
    for malzemeler in (["yumurta", "domates", "biber"], ["kıyma", "patlıcan"], ["mercimek", "soğan"]):
        assert not is_world(ara(motor, malzemeler)[0]), malzemeler


def test_gercek_aramada_dunya_tarifi_tekrardan_sonra_girer(motor):
    sonuc = ara(motor, ["kabak", "yumurta", "un"], top_k=30)
    girenler = [i for i, r in enumerate(sonuc) if r["instead_of_repeat"]]
    assert girenler and girenler[0] >= REPEAT_LIMIT
    assert all(is_world(sonuc[i]) for i in girenler)
    assert all(b - a > 1 for a, b in zip(girenler, girenler[1:]))   # üst üste iki kez girmez


def test_malzeme_sirasi_tfidf_skorunu_degistirmez(motor):
    """TF-IDF'te iki ayrı malzemeden sahte ikili ("patates havuç") üretilmez; sıra fark etmez."""
    for malzemeler in (["tavuk but", "patates", "havuç"], ["kuru fasulye", "soğan", "domates salça"]):
        duz = motor.search(malzemeler, method="tfidf", top_k=10)
        ters = motor.search(malzemeler[::-1], method="tfidf", top_k=10)
        assert [r["id"] for r in duz] == [r["id"] for r in ters]
        assert [r["score"] for r in duz] == pytest.approx([r["score"] for r in ters])
    terimler = set(motor.vectorizer.get_feature_names_out())
    assert "kuru fasulye" in terimler and "patates havuç" not in terimler
