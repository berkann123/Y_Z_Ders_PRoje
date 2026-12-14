# Sıralama ağırlıklarının ayarı

Veritabanı: 1.000 tarif. Ayar seti: 25 sorgu (ağırlıklar burada seçildi) · ölçüm seti: 38 sorgu (seçilen ağırlıklar burada, hiç görmediği sorgularla ölçüldü). Komut: `python -m src.tune`

Ağırlıklar: benzerlik / kapsama / eksik cezası / çeşitlilik / ana malzeme cezası. Her yöntem için 320 kombinasyon denendi.

- **Yeni (seçilen):** ayar setinde isabet@5'i en yüksek olan (eşitlikte ilk sonuç, malzeme kapsama, sonra eski ağırlıklara yakınlık). Uygulama bunu kullanır (src/recommender.py, METHOD_WEIGHTS).
- **Eksik artmadan en iyi:** eski ağırlıklardan daha fazla eksik malzeme gerektirmeyen kombinasyonlar arasında en isabetlisi (karşılaştırma için).

| Yöntem | Ağırlıklar | İsabet@5 (ayar) | İsabet@5 (ölçüm) | İlk sonuç (ölçüm) | Malzeme kapsama@5 (ölçüm) | Ort. malzeme kullanımı (ölçüm) | Alınacak eksik (ölçüm) |
|---|---|---|---|---|---|---|---|
| TF-IDF · eski | 0.40 / 0.35 / 0.25 / 0.25 / 0.00 | 70% | 44% | 71% | 100% | 82% | 1.45 |
| TF-IDF · yeni (seçilen) | 0.30 / 0.45 / 0.30 / 0.30 / 0.30 | 75% | 47% | 71% | 99% | 81% | 1.65 |
| TF-IDF · eksik artmadan en iyi | 0.35 / 0.30 / 0.35 / 0.20 / 0.10 | 74% | 46% | 68% | 100% | 80% | 1.45 |
| Yerel MiniLM · eski | 0.40 / 0.35 / 0.25 / 0.25 / 0.00 | 70% | 43% | 79% | 100% | 82% | 1.47 |
| Yerel MiniLM · yeni (seçilen) | 0.45 / 0.25 / 0.30 / 0.30 / 0.25 | 75% | 47% | 82% | 99% | 78% | 1.61 |
| Yerel MiniLM · eksik artmadan en iyi | 0.45 / 0.10 / 0.45 / 0.30 / 0.45 | 74% | 44% | 66% | 97% | 74% | 1.43 |
| Gemini embedding-2 · eski | 0.40 / 0.35 / 0.25 / 0.25 / 0.00 | 78% | 50% | 74% | 100% | 83% | 1.55 |
| Gemini embedding-2 · yeni (seçilen) | 1.00 / 0.00 / 0.00 / 0.60 / 0.00 | 90% | 55% | 79% | 100% | 74% | 1.75 |
| Gemini embedding-2 · eksik artmadan en iyi | 0.45 / 0.10 / 0.45 / 0.30 / 0.20 | 75% | 45% | 76% | 100% | 75% | 1.24 |
