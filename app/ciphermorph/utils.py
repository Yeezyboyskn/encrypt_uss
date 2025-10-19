import base64
import logging
import os
import time
from datetime import datetime

from . import ALPHABET


def ensure_log_config():
    log_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "..", "ciphermorph.log")
    log_path = os.path.abspath(log_path)
    if not logging.getLogger().handlers:
        logging.basicConfig(
            filename=log_path,
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
        )
    return log_path


def base62_encode_int(n: int, length: int | None = None) -> str:
    if n < 0:
        raise ValueError("n must be >= 0")
    if n == 0:
        s = ALPHABET[0]
    else:
        s = ""
        b = len(ALPHABET)
        while n > 0:
            n, r = divmod(n, b)
            s = ALPHABET[r] + s
    if length is not None:
        if len(s) > length:
            raise ValueError("value too large for requested base62 length")
        s = s.rjust(length, ALPHABET[0])
    return s


def base62_decode_int(s: str) -> int:
    b = len(ALPHABET)
    n = 0
    for ch in s:
        n = n * b + ALPHABET.index(ch)
    return n


def normalize_seed(manual_seed: int | None, use_time_seed: bool) -> int:
    if use_time_seed:
        # Use milliseconds to make each run unique
        now = int(time.time() * 1000)
        return now & 0x7FFFFFFF
    if manual_seed is None:
        return 0
    return int(manual_seed) & 0x7FFFFFFF


def timestamp_human(seed: int) -> str:
    try:
        # Try to interpret as ms timestamp (best-effort when using time seed)
        sec = seed // 1000
        return datetime.fromtimestamp(sec).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return "n/a"


def write_icon_from_base64(b64_data: str, out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(base64.b64decode(b64_data))

