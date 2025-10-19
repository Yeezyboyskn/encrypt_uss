from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

from . import ALPHABET
from .utils import base62_decode_int, base62_encode_int


# Allowed characters set
ALPHABET_SET = set(ALPHABET)
BASE = len(ALPHABET)


def _idx(ch: str) -> int:
    return ALPHABET.index(ch)


def _ch(i: int) -> str:
    return ALPHABET[i % BASE]


def validate_plaintext(s: str) -> None:
    if not (1 <= len(s) <= 10):
        raise ValueError("La cadena debe tener entre 1 y 10 caracteres.")
    if any(c not in ALPHABET_SET for c in s):
        raise ValueError("Solo se permiten letras (a-z, A-Z) y números (0-9), sin espacios.")


def validate_ciphertext(s: str) -> None:
    # For our schemes, ciphertext is also strictly base62
    if not s:
        raise ValueError("Texto cifrado vacío.")
    if any(c not in ALPHABET_SET for c in s):
        raise ValueError("El texto cifrado debe contener solo [a-zA-Z0-9], sin espacios.")


# ------------------- Chaotic PRNG -------------------
@dataclass
class ChaoticPRNG:
    seed: int

    def __post_init__(self):
        # r in (3.86, 4.0) chaotic band, depend on seed
        self.r = 3.86 + (self.seed % 14000) / 14000.0 * (4.0 - 3.86)
        # initial x in (0,1) derived from seed
        self.x = (self.seed % 1000003) / 1000003.0
        if self.x == 0:
            self.x = 0.731271

    def next_fraction(self) -> float:
        # Logistic map
        self.x = self.r * self.x * (1.0 - self.x)
        return self.x - math.floor(self.x)

    def next_int(self, modulo: int = BASE) -> int:
        # Warm-up + scale
        _ = self.next_fraction()
        return int(self.next_fraction() * modulo) % modulo


# ------------------- Morphogram mapping (bijective 1->2 chars) -------------------
def morph_pair_map(idx: int) -> Tuple[int, int]:
    # Two different linear maps modulo 62; coefficients are co-prime with 62
    a1, b1 = 11, 7
    a2, b2 = 17, 13
    return (a1 * idx + b1) % BASE, (a2 * idx + b2) % BASE


def morph_pair_unmap(i1: int, i2: int) -> int:
    # Invert linear maps to retrieve original idx. Compute by trying both and matching.
    # We can precompute inverse of a1 and a2 modulo 62.
    def inv(a: int, m: int = BASE) -> int:
        for x in range(1, m):
            if (a * x) % m == 1:
                return x
        raise ValueError("No inverse")

    a1, b1 = 11, 7
    a2, b2 = 17, 13
    inv1, inv2 = inv(a1), inv(a2)
    # Candidate from map1 and map2 should be identical
    cand1 = (inv1 * (i1 - b1)) % BASE
    cand2 = (inv2 * (i2 - b2)) % BASE
    if cand1 != cand2:
        # If mismatch due to modulo ambiguity, trust cand1 but still constrain
        return cand1 % BASE
    return cand1


# ------------------- Method A: Hybrid Chaotic-Positional + Morphogram -------------------
def encrypt_hybrid(plaintext: str, seed: int) -> Tuple[str, List[dict]]:
    validate_plaintext(plaintext)
    prng = ChaoticPRNG(seed)
    details: List[dict] = []

    payload_chars: list[str] = []
    for i, ch in enumerate(plaintext):
        p = _idx(ch)
        k = prng.next_int(BASE)
        f = (i * i + 3 * i + 7) % BASE
        r = (p + f + k) % BASE
        m1, m2 = morph_pair_map(r)
        payload_chars.append(_ch(m1))
        payload_chars.append(_ch(m2))
        details.append({
            "pos": i,
            "char": ch,
            "p": p,
            "k": k,
            "f": f,
            "rot": r,
            "morph": _ch(m1) + _ch(m2),
        })

    header = "A" + base62_encode_int(seed, 8) + base62_encode_int(len(plaintext), 1)
    return header + "".join(payload_chars), details


def decrypt_hybrid(ciphertext: str) -> Tuple[str, List[dict]]:
    validate_ciphertext(ciphertext)
    if len(ciphertext) < 10:  # A + 8 seed + 1 length + at least 2 payload chars
        raise ValueError("Texto cifrado inválido o demasiado corto.")
    if ciphertext[0] != "A":
        raise ValueError("Cabecera no coincide con el método Híbrido (A).")
    seed = base62_decode_int(ciphertext[1:9])
    length = base62_decode_int(ciphertext[9:10])
    payload = ciphertext[10:]
    if len(payload) != length * 2:
        raise ValueError("Longitud de carga útil no coincide con cabecera.")
    prng = ChaoticPRNG(seed)

    details: List[dict] = []
    out_chars: list[str] = []
    for i in range(length):
        m1 = _idx(payload[2 * i])
        m2 = _idx(payload[2 * i + 1])
        r = morph_pair_unmap(m1, m2)
        k = prng.next_int(BASE)
        f = (i * i + 3 * i + 7) % BASE
        p = (r - f - k) % BASE
        ch = _ch(p)
        out_chars.append(ch)
        details.append({
            "pos": i,
            "morph": ALPHABET[m1] + ALPHABET[m2],
            "r": r,
            "k": k,
            "f": f,
            "p": p,
            "char": ch,
        })
    return "".join(out_chars), details


# ------------------- Method B: Affine-Helical block packing -------------------
def _mod_inverse(a: int, m: int = BASE) -> int:
    # Extended Euclid (small m, simple search ok)
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    raise ValueError("No inverse for a modulo m")


def _affine_params(seed: int) -> Tuple[int, int]:
    # Pick 'a' invertible modulo 62 (coprime with 62 -> odd and not multiple of 31)
    # Use seed to vary both 'a' and base offset 'b0'
    candidate = (5 + (seed % 25) * 2) | 1
    if candidate % 31 == 0:
        candidate = (candidate + 2) % BASE or 3
    a = candidate
    b0 = (seed // 7) % BASE
    return a, b0


def encrypt_helical(plaintext: str, seed: int) -> Tuple[str, List[dict]]:
    validate_plaintext(plaintext)
    a, b0 = _affine_params(seed)
    details: List[dict] = []
    inv_a = _mod_inverse(a)

    # Transform each symbol using position-varying affine shift, then pack pairs into 3 chars
    y: List[int] = []
    for i, ch in enumerate(plaintext):
        x = _idx(ch)
        b = (b0 + (i * (i + 1)) // 2) % BASE  # triangular drift
        yi = (a * x + b) % BASE
        y.append(yi)
        details.append({
            "pos": i,
            "char": ch,
            "x": x,
            "a": a,
            "b": b,
            "y": yi,
        })

    # Pack into base62 triples: z = y1 * 62 + y2 + offset, with a keystream-like offset
    offset = (seed % (BASE * BASE))
    triples: list[str] = []
    for i in range(0, len(y), 2):
        y1 = y[i]
        y2 = y[i + 1] if i + 1 < len(y) else BASE - 1  # pad with last symbol index
        z = (y1 * BASE + y2 + offset) % (BASE * BASE)
        # encode z in 3 base62 chars
        s = base62_encode_int(z, 3)
        triples.append(s)
        details.append({
            "block": i // 2,
            "y1": y1,
            "y2": y2,
            "offset": offset,
            "triple": s,
        })

    header = "B" + base62_encode_int(seed, 6) + base62_encode_int(len(plaintext), 1) + base62_encode_int(a, 2)
    return header + "".join(triples), details


def decrypt_helical(ciphertext: str) -> Tuple[str, List[dict]]:
    validate_ciphertext(ciphertext)
    if len(ciphertext) < 8:
        raise ValueError("Texto cifrado inválido o demasiado corto.")
    if ciphertext[0] != "B":
        raise ValueError("Cabecera no coincide con el método Helicoidal (B).")
    seed = base62_decode_int(ciphertext[1:7])
    length = base62_decode_int(ciphertext[7:8])
    a = base62_decode_int(ciphertext[8:10])
    inv_a = _mod_inverse(a)
    payload = ciphertext[10:]
    if len(payload) % 3 != 0:
        raise ValueError("La carga útil no está en bloques de 3 caracteres.")

    offset = (seed % (BASE * BASE))
    y: List[int] = []
    details: List[dict] = []
    for bi in range(0, len(payload), 3):
        z = base62_decode_int(payload[bi: bi + 3])
        val = (z - offset) % (BASE * BASE)
        y1, y2 = divmod(val, BASE)
        y.extend([y1, y2])
        details.append({
            "block": bi // 3,
            "z": z,
            "val": val,
            "y1": y1,
            "y2": y2,
        })

    # Truncate to original length
    y = y[:length]
    out: List[str] = []
    a, b0 = _affine_params(seed)
    for i, yi in enumerate(y):
        b = (b0 + (i * (i + 1)) // 2) % BASE
        x = (inv_a * (yi - b)) % BASE
        out.append(_ch(x))
        details.append({
            "pos": i,
            "yi": yi,
            "a_inv": inv_a,
            "b": b,
            "x": x,
            "char": _ch(x),
        })

    return "".join(out), details


# High-level interface
def encrypt(plaintext: str, seed: int, method: str) -> Tuple[str, List[dict]]:
    if method == "A":
        return encrypt_hybrid(plaintext, seed)
    elif method == "B":
        return encrypt_helical(plaintext, seed)
    else:
        raise ValueError("Método desconocido. Use 'A' o 'B'.")


def decrypt(ciphertext: str, method_hint: str | None = None) -> Tuple[str, List[dict]]:
    # Detect by header unless a specific hint was provided
    if method_hint == "A" or (method_hint is None and ciphertext.startswith("A")):
        return decrypt_hybrid(ciphertext)
    if method_hint == "B" or (method_hint is None and ciphertext.startswith("B")):
        return decrypt_helical(ciphertext)
    raise ValueError("No se pudo identificar el método. El texto debe comenzar por 'A' o 'B'.")

