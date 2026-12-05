"""Tarif kategorileri: projenin tek kaynağı.

Her kategorinin tarifleri `data/recipes/<kod>.json` dosyasında durur ve kimlikleri
o kodla başlar ("et-001", "tavuk-014"). Sıra, arayüzdeki "Yemek türü" listesinin sırasıdır.
`hedef`, o kategoride toplanması planlanan tarif sayısıdır (ön işleme ilerlemeyi gösterir).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    code: str     # dosya adı ve tarif kimliği öneki
    name: str     # arayüzde görünen ad
    emoji: str
    target: int   # planlanan tarif sayısı


CATEGORIES: list[Category] = [
    Category("corba", "Çorbalar", "🍲", 40),
    Category("et", "Kırmızı Et Yemekleri", "🥩", 60),
    Category("tavuk", "Tavuk Yemekleri", "🍗", 50),
    Category("balik", "Balık ve Deniz Ürünleri", "🐟", 30),
    Category("sebze", "Sebze Yemekleri", "🥘", 50),
    Category("zeytinyagli", "Zeytinyağlılar", "🫒", 40),
    Category("bakliyat", "Bakliyat ve Pilavlar", "🫘", 60),
    Category("makarna", "Makarnalar", "🍝", 30),
    Category("hamur", "Hamur İşleri", "🥐", 50),
    Category("kahvalti", "Kahvaltılık", "🍳", 30),
    Category("meze", "Salata ve Soğuk Mezeler", "🥗", 45),
    Category("tatli", "Tatlılar", "🍮", 85),
]

BY_CODE = {c.code: c for c in CATEGORIES}
BY_NAME = {c.name: c for c in CATEGORIES}
NAMES = [c.name for c in CATEGORIES]


def emoji(name: str) -> str:
    c = BY_NAME.get(name)
    return c.emoji if c else "🍽️"
