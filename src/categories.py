"""Tarif kategorileri: projenin tek kaynağı.

Her kategorinin tarifleri `data/recipes/<kod>.json` dosyasında durur ve kimlikleri
o kodla başlar ("et-001", "tavuk-014"). Sıra, arayüzdeki "Yemek türü" listesinin sırasıdır.
`hedef`, o kategoride toplanması planlanan tarif sayısıdır (ön işleme ilerlemeyi gösterir);
1791 tarife ulaşıldığında güncel sayılara eşitlendi.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    code: str     # dosya adı ve tarif kimliği öneki
    name: str     # arayüzde görünen ad
    emoji: str
    target: int   # planlanan tarif sayısı


CATEGORIES: list[Category] = [
    Category("corba", "Çorbalar", "🍲", 164),
    Category("et", "Kırmızı Et Yemekleri", "🥩", 312),
    Category("tavuk", "Tavuk Yemekleri", "🍗", 156),
    Category("balik", "Balık ve Deniz Ürünleri", "🐟", 105),
    Category("sebze", "Sebze Yemekleri", "🥘", 112),
    Category("zeytinyagli", "Zeytinyağlılar", "🫒", 26),
    Category("bakliyat", "Bakliyat ve Pilavlar", "🫘", 128),
    Category("makarna", "Makarnalar", "🍝", 108),
    Category("hamur", "Hamur İşleri", "🥐", 160),
    Category("kahvalti", "Kahvaltılık", "🍳", 94),
    Category("meze", "Salata ve Soğuk Mezeler", "🥗", 130),
    Category("tatli", "Tatlılar", "🍮", 296),
]

BY_CODE = {c.code: c for c in CATEGORIES}
BY_NAME = {c.name: c for c in CATEGORIES}
NAMES = [c.name for c in CATEGORIES]


def emoji(name: str) -> str:
    c = BY_NAME.get(name)
    return c.emoji if c else "🍽️"
