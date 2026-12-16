# Projekt: Õpiralli
# Autorid: Kristho Kaldmaa ja Rasmus Zirel
# Fail: Andmete laadimine ja salvestamine
# Abivahendid: Tehisaru kasutatud JSON-failide
# käsitlemise mõistmiseks ja koodi kontrollimiseks.
# Täpsem kirjeldus Moodle'i esituses.

import json


def laadi_andmed(failinimi="kasutajad.json"):
    """Laeb andmed JSON-failist või loob tühja andmesõnastiku."""
    try:
        with open(failinimi, "r", encoding="utf-8") as fail:
            return json.load(fail)
    except FileNotFoundError:
        return {"kasutajad": {}}

def salvesta_andmed(andmed, failinimi="kasutajad.json"):
    """Salvestab kasutajate andmed JSON-faili."""
    with open(failinimi, "w", encoding="utf-8") as fail:
        json.dump(andmed, fail, ensure_ascii=False, indent=4)
