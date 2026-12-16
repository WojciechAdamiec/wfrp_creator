from hashlib import sha256
from random import Random


SEED_ALGORITHM = "wfrp-v1"


def seeded_random(seed: str, purpose: str) -> Random:
    material = f"{SEED_ALGORITHM}\0{purpose}\0{seed}".encode("utf-8")
    return Random(int.from_bytes(sha256(material).digest(), "big"))
