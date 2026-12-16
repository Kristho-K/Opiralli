"""
Projekt: Õpiralli
Autorid: Kristho Kaldmaa ja Rasmus Zirel
Fail: Mänguloogika
Abivahendid: Tehisaru abi kasutatud funktsioonide
koostamisel, täiustamisel ja kontrollimisel.
Täpsem kirjeldus Moodle'i esituses.
"""

from datetime import datetime

def loo_kasutaja(andmed, nimi):
    """Loob uue kasutaja."""
    nimi = nimi.strip()

    if not nimi:
        raise ValueError("Kasutajanimi ei tohi olla tühi.")

    if nimi in andmed["kasutajad"]:
        raise ValueError("Selline kasutaja on juba olemas.")

    andmed["kasutajad"][nimi] = {
        "energia": 0,
        "viimane_oppimine": None,
        "arvestatud_kadu": 0,
        "paevad": {}
    }

def arvuta_energia(minutid, aine):
    """Arvutab õppimise eest saadavad baaspunktid."""
    if minutid <= 0:
        raise ValueError("Õppimisaeg peab olema positiivne.")

    if aine.lower().strip() in ["programmeerimine", "matemaatika"]:
        return minutid * 9
    else:
        return minutid * 6


def leia_tiitel(energia):
    """Tagastab energiapunktidele vastava tiitli."""
    if energia >= 10000:
        return "Geenius"
    elif energia >= 7000:
        return "Sessihani"
    elif energia >= 5000:
        return "Üleväsinud tudeng"
    elif energia >= 3500:
        return "Kofeiinisõltlane"
    elif energia >= 2000:
        return "Raamatukoi"
    elif energia >= 1000:
        return "Konspektikuningas"
    else:
        return "Päevavaras"


def paeva_kordaja(minutid):
    """Määrab õppimisaja põhjal päevase punktikordaja."""
    if minutid >= 180:
        return 1.0
    elif minutid >= 120:
        return 0.75
    else:
        return 0.5


def arvuta_paevased_punktid(oppimised):
    """Arvutab päeva õppimiskordade punktid koos kordajaga."""
    kokku_minutid = 0
    baaspunktid = 0

    for minutid, aine in oppimised:
        kokku_minutid += minutid
        baaspunktid += arvuta_energia(minutid, aine)

    return int(baaspunktid * paeva_kordaja(kokku_minutid) + 0.5)


def lisa_oppimine(andmed, nimi, aine, minutid, aeg=None):
    """Lisab õppimise ja uuendab kasutaja energiat."""

    if nimi not in andmed["kasutajad"]:
        raise ValueError("Kasutajat ei leitud.")

    if minutid <= 0:
        raise ValueError("Õppimisaeg peab olema positiivne.")

    aine = aine.strip()

    if not aine:
        raise ValueError("Õppeaine ei tohi olla tühi.")

    
    if aeg is None:
        aeg = datetime.now()

    uuenda_energiakadu(andmed, aeg)

    kasutaja = andmed["kasutajad"][nimi]
    tana = aeg.date().isoformat()


    if tana not in kasutaja["paevad"]:
        kasutaja["paevad"][tana] = {
            "sessioonid": [],
            "punktid": 0
        }

    paev = kasutaja["paevad"][tana]
    vanad_punktid = paev["punktid"]

    paev["sessioonid"].append({
        "aine": aine,
        "minutid": minutid
    })

    oppimised = []

    for sessioon in paev["sessioonid"]:
        oppimised.append(
            (sessioon["minutid"], sessioon["aine"])
        )

    uued_punktid = arvuta_paevased_punktid(oppimised)
    lisandunud_punktid = uued_punktid - vanad_punktid

    kasutaja["energia"] += lisandunud_punktid
    paev["punktid"] = uued_punktid

    kasutaja["viimane_oppimine"] = aeg.isoformat()
    kasutaja["arvestatud_kadu"] = 0

    return lisandunud_punktid


def uuenda_energiakadu(andmed, aeg=None):
    """Vähendab kasutajate energiat vastavalt õppimispausile."""

    if aeg is None:
        aeg = datetime.now()

    for kasutaja in andmed["kasutajad"].values():
        viimane = kasutaja["viimane_oppimine"]

        if viimane is None:
            continue

        viimane_aeg = datetime.fromisoformat(viimane)
        tunnid = int((aeg - viimane_aeg).total_seconds() // 3600)

        if tunnid <= 24:
            kadu = 0
        elif tunnid <= 48:
            kadu = (tunnid - 24) * 50
        else:
            kadu = 24 * 50 + (tunnid - 48) * 100

        juba_arvestatud = kasutaja["arvestatud_kadu"]
        uus_kadu = max(0, kadu - juba_arvestatud)

        kasutaja["energia"] = max(0, kasutaja["energia"] - uus_kadu)
        kasutaja["arvestatud_kadu"] = max(juba_arvestatud, kadu)


def kasutaja_info(andmed, nimi, aeg=None):
    """Tagastab kasutaja energia, tiitli ja õppimisajad."""

    if nimi not in andmed["kasutajad"]:
        raise ValueError("Kasutajat ei leitud.")

    if aeg is None:
        aeg = datetime.now()

    kasutaja = andmed["kasutajad"][nimi]
    tana = aeg.date().isoformat()

    tana_minutid = 0
    kogu_minutid = 0

    for kuupaev, paev in kasutaja["paevad"].items():
        for sessioon in paev["sessioonid"]:
            minutid = sessioon["minutid"]
            kogu_minutid += minutid

            if kuupaev == tana:
                tana_minutid += minutid

    return {
        "nimi": nimi,
        "energia": kasutaja["energia"],
        "tiitel": leia_tiitel(kasutaja["energia"]),
        "tana_minutid": tana_minutid,
        "kogu_minutid": kogu_minutid
    }


def edetabel(andmed):
    """Tagastab kasutajad energiapunktide järgi järjestatuna."""
    tulemused = []

    for nimi, kasutaja in andmed["kasutajad"].items():
        energia = kasutaja["energia"]

        tulemused.append({
            "nimi": nimi,
            "energia": energia,
            "tiitel": leia_tiitel(energia)
        })

    tulemused.sort(key=lambda kasutaja: kasutaja["energia"], reverse=True)

    return tulemused



