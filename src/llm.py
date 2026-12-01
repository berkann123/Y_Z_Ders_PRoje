"""Gemini ile konuşan tek dosya: malzeme ayıklama ve tarif çevirisi.

Sağlayıcı değiştirmek istenirse yalnızca bu dosya değişir.
API anahtarı yoksa ya da çağrı başarısız olursa çağıran taraf yedek yola geçer.
"""
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import config
from .ingredients import dictionary_extract

_client = None
_cache_lock = threading.Lock()
_cache: dict | None = None


def available() -> bool:
    return bool(config.GEMINI_API_KEY)


def _get_client():
    global _client
    if _client is None:
        from google import genai
        from google.genai import types
        # Tek bir çağrı en fazla 30 sn beklesin; uzarsa yedek modele geçilir
        _client = genai.Client(api_key=config.GEMINI_API_KEY,
                               http_options=types.HttpOptions(timeout=30_000))
    return _client


TRANSIENT = (429, 500, 503, 504)  # hız sınırı, geçici yoğunluk ya da zaman aşımı


def _is_retryable(e: Exception) -> bool:
    from google.genai import errors

    if isinstance(e, errors.APIError):
        return getattr(e, "code", None) in TRANSIENT
    # Bozuk JSON, zaman aşımı ve bağlantı hataları da geçici sayılır
    return isinstance(e, (json.JSONDecodeError, TimeoutError, ConnectionError)) or \
        "timeout" in type(e).__name__.lower()


def _generate_json(prompt: str, retries: int = 2):
    """Ana modeli dener; geçici hatada yeniden dener, olmazsa yedek modellere geçer."""
    models = [config.GEMINI_MODEL, *config.GEMINI_FALLBACKS]
    last_error = None
    for model in models:
        for attempt in range(retries):
            try:
                return _call(model, prompt)
            except Exception as e:  # noqa: BLE001
                if not _is_retryable(e):
                    raise
                last_error = e
                if attempt < retries - 1:
                    time.sleep(1.5)
    raise last_error


def _call(model: str, prompt: str):
    from google.genai import types

    resp = _get_client().models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
            thinking_config=types.ThinkingConfig(thinking_level=config.GEMINI_THINKING),
        ),
    )
    return json.loads(resp.text)


# ---------------------------------------------------------------------------
# 1) Malzeme ayıklama (Türkçe serbest metin -> Türkçe + İngilizce malzeme listesi)
# ---------------------------------------------------------------------------
EXTRACT_PROMPT = """Sen bir mutfak asistanısın. Kullanıcının elindeki yemek malzemelerini metinden ayıkla.
Kurallar:
- Sadece yiyecek malzemelerini al; miktarları, sıfatları ve dolgu kelimeleri at.
- Her malzemenin Türkçe yalın halini ve Amerikan tarif sitelerinde geçen İngilizce karşılığını ver.
- İngilizce adlar küçük harf, tekil ve sade olsun (ör. "onion", "chicken", "bell pepper").
- "biber" tek başına geçiyorsa "bell pepper", "pul biber" ise "red pepper flakes" kullan.
Sadece şu JSON'u döndür: {{"tr": ["..."], "en": ["..."]}} (iki liste aynı sırada ve aynı uzunlukta)

Metin: {text}"""


def extract_ingredients(text: str) -> dict:
    """Dönüş: {"tr": [...], "en": [...], "source": "llm" | "sözlük", "error": str|None}"""
    error = None
    if available():
        try:
            data = _generate_json(EXTRACT_PROMPT.format(text=text))
            tr, en = data.get("tr", []), data.get("en", [])
            if tr and len(tr) == len(en):
                return {"tr": tr, "en": en, "source": "llm", "error": None}
            error = "LLM beklenmeyen bir çıktı verdi"
        except Exception as e:  # noqa: BLE001 - her hatada sözlüğe düş
            error = f"{type(e).__name__}: {e}"
    tr, en = dictionary_extract(text)
    return {"tr": tr, "en": en, "source": "sözlük", "error": error}


# ---------------------------------------------------------------------------
# 2) Tarif çevirisi (önbellekli, paralel)
# ---------------------------------------------------------------------------
TRANSLATE_PROMPT = """Aşağıdaki İngilizce yemek tarifini akıcı ve doğal bir Türkçeye çevir.
- Ölçüleri olduğu gibi bırak ama birim adlarını Türkçeleştir (cup -> su bardağı, tbsp -> yemek kaşığı, tsp -> çay kaşığı, oz -> ons, lb -> libre).
- "core_tr" listesi, "core" listesindeki her öğenin kısa Türkçe karşılığı olsun (aynı sıra, aynı uzunluk).
- Yapılışı numaralı adımlara böl.
Sadece şu JSON'u döndür:
{{"title": "...", "ingredients": ["..."], "steps": ["..."], "core_tr": ["..."]}}

Başlık: {title}
Malzemeler:
{ingredients}
core: {core}
Yapılış:
{instructions}"""


def _load_cache() -> dict:
    global _cache
    if _cache is None:
        if config.TRANSLATION_CACHE.exists():
            _cache = json.loads(config.TRANSLATION_CACHE.read_text(encoding="utf-8"))
        else:
            _cache = {}
    return _cache


def _save_cache() -> None:
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = config.TRANSLATION_CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps(_cache, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(config.TRANSLATION_CACHE)


def translate_recipe(recipe: dict) -> dict:
    """Dönüş: çeviri sözlüğü + {"cached": bool} ya da {"error": str}."""
    key = str(recipe["id"])
    with _cache_lock:
        hit = _load_cache().get(key)
    if hit:
        return {**hit, "cached": True}
    if not available():
        return {"error": "API anahtarı yok"}
    try:
        data = _generate_json(TRANSLATE_PROMPT.format(
            title=recipe["title"],
            ingredients="\n".join(f"- {x}" for x in recipe["ingredients"]),
            core=json.dumps(recipe["core"]),
            instructions=recipe["instructions"],
        ))
        if len(data.get("core_tr", [])) != len(recipe["core"]):
            data["core_tr"] = list(recipe["core"])
        result = {k: data[k] for k in ("title", "ingredients", "steps", "core_tr")}
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}
    with _cache_lock:
        _load_cache()[key] = result
        _save_cache()
    return {**result, "cached": False}


def translate_many(recipes: list[dict]) -> list[dict]:
    with ThreadPoolExecutor(max_workers=len(recipes) or 1) as pool:
        return list(pool.map(translate_recipe, recipes))


if __name__ == "__main__":
    # Hesabında kullanılabilen modelleri listeler:  python -m src.llm
    if not available():
        raise SystemExit("Önce .env dosyasına GEMINI_API_KEY yaz.")
    for m in _get_client().models.list():
        print(m.name)
