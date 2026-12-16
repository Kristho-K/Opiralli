import json

"""Loeb andmed pythonisse."""
def laadi_andmed(failinimi="kasutajad.json"):
    try:
        with open(failinimi, "r", encoding="utf-8") as fail:
            return json.load(fail)
    except FileNotFoundError:
        return {"kasutajad": {}}

"""Kirjutab pythonis olevad andmed faili."""
def salvesta_andmed(andmed, failinimi="kasutajad.json"):
    with open(failinimi, "w", encoding="utf-8") as fail:
        json.dump(andmed, fail, ensure_ascii=False, indent=4)
