"""Translation strings for the baby-game UI.

Holds the ``STRINGS`` dict keyed by language code. Every language must share
the exact same key set (enforced by ``tests/test_i18n.py``).
"""

from __future__ import annotations

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "title": "baby log",
        "day": "DAY",
        "feeds": "FEEDS",
        "sleep": "SLEEP",
        "hours": "h",
        "from_birth": "from birth",
        "wild_poo": "A wild POO appeared!",
        "wild_pee": "A wild PEE appeared!",
        "used_diaper": ">> baby used DIAPER CHANGE",
        "sleepy": "baby is sleepy...",
        "used_sleep": ">> baby used SLEEP",
        "hungry": "baby is hungry!",
        "drinks_bottle": ">> baby drinks BOTTLE",
        "ml_gained": "+{ml}ml!",
        "level_up": "LEVEL UP!",
        "weight_change": "weight: {sign}{g}g",
        "waah": "WAAAH!",
        "defeated": "POO was defeated!",
        "defeated_pee": "PEE was defeated!",
        "time": "Time",
        "nap_over": "baby wakes up!",
    },
    "es": {
        "title": "registro del bebé",
        "day": "DÍA",
        "feeds": "TOMAS",
        "sleep": "SUEÑO",
        "hours": "h",
        "from_birth": "desde nacer",
        "wild_poo": "¡Apareció un POPÓ salvaje!",
        "wild_pee": "¡Apareció un PIPÍ salvaje!",
        "used_diaper": ">> bebé usa CAMBIO DE PAÑAL",
        "sleepy": "el bebé tiene sueño...",
        "used_sleep": ">> el bebé usa DORMIR",
        "hungry": "¡el bebé tiene hambre!",
        "drinks_bottle": ">> el bebé bebe BIBERÓN",
        "ml_gained": "¡+{ml}ml!",
        "level_up": "¡SUBIÓ DE NIVEL!",
        "weight_change": "peso: {sign}{g}g",
        "waah": "¡BUAAA!",
        "defeated": "¡POPÓ derrotado!",
        "defeated_pee": "¡PIPÍ derrotado!",
        "time": "Hora",
        "nap_over": "¡el bebé se despierta!",
    },
}
"""UI text keyed by language code. Keys must be identical across languages."""
