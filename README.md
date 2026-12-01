# 🍳 Tarif Agent

Elindeki malzemeleri Türkçe yazarsın, 10.000 tariflik veritabanından sana fotoğraflı 5 tarif önerilir.

## Akış

```
Kullanıcı girdisi (TR)
  → ① Malzeme ayıklama      (Gemini; yoksa Türkçe sözlük + kök eşleme)   src/llm.py, src/ingredients.py
  → ② Vektörleştirme        (embedding: all-MiniLM-L6-v2, 384 boyut)     src/recommender.py
  → ③ Benzerlik + sıralama  (kosinüs + karma skor)                        src/recommender.py
  → ④ LLM ile çeviri        (Gemini, önbellekli ve paralel)                src/llm.py
  → ⑤ Arayüz                (Streamlit)                                    app.py
```

**Karma skor:** `skor = 0.4·benzerlik + 0.35·kapsama − 0.25·eksik_oranı`
(ağırlıklar arayüzdeki kaydırıcılarla değiştirilebilir)

Embedding indeksi yoksa uygulama otomatik olarak kelime tabanlı TF-IDF yöntemine düşer.

## Kurulum

1. Sanal ortam ve paketler (PyTorch dahil, birkaç yüz MB):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements-embedding.txt
   ```
2. **Veri seti:** Kaggle'dan *Food Ingredients and Recipe Dataset with Images* setini indir,
   zip'i `data/raw/` klasörüne çıkar. (İçinde bir CSV ve `Food Images` klasörü olmalı.)
3. **Gemini anahtarı:** https://aistudio.google.com/apikey adresinden ücretsiz anahtar al.
   `.env.example` dosyasını `.env` adıyla kopyala ve `GEMINI_API_KEY=` satırına yapıştır.
4. Ön işleme ve embedding indeksi (bir kere çalıştırılır, ~2 dakika):
   ```powershell
   .\.venv\Scripts\python.exe -m src.preprocess --embeddings
   ```
5. Uygulamayı başlat:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

### Yardımcı komutlar

- Hesabında kullanılabilen Gemini modellerini listele: `python -m src.llm`
- Model değiştirmek için `.env` içine `GEMINI_MODEL=...` yaz. Varsayılan: `gemini-3.5-flash-lite`
  (yoğunlukta sırayla `gemini-3.1-flash-lite` ve `gemini-3.5-flash` denenir).
- **Sunumdan önce** demo sorgularını önbelleğe al: `python -m src.warmup`
  (kendi sorguların için: `python -m src.warmup "somon, limon" "kıyma, soğan"`)

## Notlar

- Arama süresi: ~0,12 sn (10.000 tarif). Uygulamanın ilk açılışı modeli yüklediği için ~20 sn sürer.
- Çeviriler `data/cache/translations.json` dosyasında saklanır; aynı tarif ikinci kez anında gelir.
- Gemini'ye ulaşılamazsa uygulama çökmez: malzemeler sözlükle ayıklanır, tarifler İngilizce gösterilir.
- Veri seti Epicurious kaynaklıdır (Batı mutfağı ağırlıklı); Türk mutfağına özgü malzemelerde sonuçlar sınırlı olabilir.
