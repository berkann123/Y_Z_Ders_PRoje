"""Arayüzden tarif ekleme: kimlik, doğrulama ve dosyaya yazma (geçici klasörde)."""
import json

import pytest

from src import config, tarif_ekle


@pytest.fixture
def klasor(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "RECIPES_DIR", tmp_path)
    (tmp_path / "corba.json").write_text(json.dumps([
        {"id": "corba-001", "baslik": "Mercimek Çorbası", "malzemeler": ["1 su bardağı mercimek"],
         "yapilis": ["Haşlayın."]},
        {"id": "corba-009", "baslik": "Ezogelin", "malzemeler": ["1 su bardağı mercimek"],
         "yapilis": ["Haşlayın."]},
    ], ensure_ascii=False), encoding="utf-8")
    return tmp_path


def yeni(**alan):
    return {"baslik": "Yayla Çorbası", "malzemeler": ["1 su bardağı pirinç", "2 su bardağı yoğurt"],
            "yapilis": ["Pirinci haşlayın."], **alan}


def test_satirlar_bos_satir_ve_numaralari_atar():
    assert tarif_ekle.satirlar("1. Soğanı doğrayın.\n\n- Kavurun\n  ") == ["Soğanı doğrayın.", "Kavurun"]


def test_sonraki_kimlik_en_buyuk_numaradan_devam_eder(klasor):
    assert tarif_ekle.sonraki_kimlik("corba") == "corba-010"
    assert tarif_ekle.sonraki_kimlik("tatli") == "tatli-001"   # dosyası olmayan kategori


def test_gecerli_tarif_hata_vermez(klasor):
    assert tarif_ekle.dogrula("corba", yeni()) == ([], [])


@pytest.mark.parametrize("satir", ["200 gr domuz pastırması", "1 su bardağı kırmızı şarap", "Jambon"])
def test_domuz_ve_alkol_reddedilir(klasor, satir):
    hatalar, _ = tarif_ekle.dogrula("corba", yeni(malzemeler=["1 adet soğan", satir]))
    assert any("Domuz" in h for h in hatalar)


def test_parantez_ici_ve_sirke_serbest(klasor):
    hatalar, _ = tarif_ekle.dogrula("corba", yeni(malzemeler=["1 su bardağı üzüm suyu (şarap yerine)",
                                                              "1 kaşık şarap sirkesi"]))
    assert hatalar == []


def test_ayni_ad_ve_bos_alanlar_reddedilir(klasor):
    hatalar, _ = tarif_ekle.dogrula("corba", yeni(baslik="mercimek çorbası", yapilis=[]))
    assert any("zaten var" in h for h in hatalar)
    assert any("yapılış" in h for h in hatalar)


def test_kaydet_dosyanin_sonuna_ekler(klasor):
    rid = tarif_ekle.kaydet("corba", yeni(porsiyon=4))
    veri = json.loads((klasor / "corba.json").read_text(encoding="utf-8"))
    assert rid == "corba-010"
    assert veri[-1] == {"id": "corba-010", **yeni(porsiyon=4)}
    assert len(veri) == 3
