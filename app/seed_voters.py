"""Seed a made-up voter register so the polling-unit finder can be demonstrated.

Nothing here is real. Names are common Nigerian names drawn at random, VINs are random
strings in the 19-character PVC format, and dates of birth are random. The register is
generated from a fixed seed, so every fresh deploy gets the same voters.
"""
import random

from app.models import PollingUnit, Voter

VOTERS_PER_UNIT = 4

# Three voters the finder offers as "Try a demo voter", chosen to show each tracking state.
DEMO_VOTERS = [
    # Result published
    {"surname": "Okafor", "other_names": "Chiamaka Adaeze", "vin": "34B7D20586143970621", "dob": "1990-05-14", "pu_code": "SIM-00008"},
    # Result under review
    {"surname": "Bello", "other_names": "Aminu Sani", "vin": "70A3C44291805662318", "dob": "1985-11-02", "pu_code": "SIM-00007"},
    # Nothing submitted yet
    {"surname": "Adeyemi", "other_names": "Folake Titilayo", "vin": "41D8E90327716204957", "dob": "1994-03-21", "pu_code": "SIM-00721"},
]

SURNAMES = [
    "Abubakar", "Adamu", "Adebayo", "Adeleke", "Adeyemi", "Afolabi", "Agbaje", "Ahmed", "Ajayi", "Akande",
    "Aliyu", "Amadi", "Anyanwu", "Babatunde", "Balogun", "Bello", "Chukwu", "Danjuma", "Eze", "Ezeh",
    "Garba", "Hassan", "Ibrahim", "Idris", "Igwe", "Ike", "Musa", "Nnadi", "Nwachukwu", "Nwosu",
    "Obi", "Odukoya", "Ogunleye", "Ojo", "Okafor", "Okeke", "Okon", "Okoro", "Olawale", "Oluwaseun",
    "Onyeka", "Sanni", "Suleiman", "Tijani", "Udo", "Umar", "Usman", "Uche", "Yakubu", "Yusuf",
]
GIVEN = [
    "Abdullahi", "Adaeze", "Adebola", "Amaka", "Aminu", "Bisi", "Chidi", "Chinedu", "Chioma", "Damilola",
    "Emeka", "Fatima", "Funmilayo", "Habiba", "Halima", "Ifeanyi", "Kelechi", "Kemi", "Musa", "Ngozi",
    "Nkechi", "Obinna", "Olumide", "Rasheed", "Sadiya", "Segun", "Tobi", "Tunde", "Uchenna", "Zainab",
]


def _vin(rng):
    """19 characters, like a PVC VIN: a 5-character hex block then 14 digits."""
    return "".join(rng.choice("0123456789ABCDEF") for _ in range(5)) + "".join(rng.choice("0123456789") for _ in range(14))


def _dob(rng):
    return f"{rng.randint(1950, 2006)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"


def seed_voters(db):
    """Fill voter_register once; later starts leave it alone."""
    if db.query(Voter).count() > 0:
        return 0
    units = db.query(PollingUnit).order_by(PollingUnit.id).all()
    if not units:
        return 0
    by_code = {u.code: u for u in units}
    rng = random.Random(2027)
    seen = {v["vin"] for v in DEMO_VOTERS}
    rows = []
    for v in DEMO_VOTERS:
        pu = by_code.get(v["pu_code"]) or units[0]
        rows.append(Voter(vin=v["vin"], surname=v["surname"], other_names=v["other_names"], dob=v["dob"],
                          state=pu.state, pu_id=pu.id))
    for pu in units:
        for _ in range(VOTERS_PER_UNIT):
            vin = _vin(rng)
            while vin in seen:
                vin = _vin(rng)
            seen.add(vin)
            rows.append(Voter(vin=vin, surname=rng.choice(SURNAMES),
                              other_names=f"{rng.choice(GIVEN)} {rng.choice(GIVEN)}",
                              dob=_dob(rng), state=pu.state, pu_id=pu.id))
    db.bulk_save_objects(rows)
    db.commit()
    return len(rows)
