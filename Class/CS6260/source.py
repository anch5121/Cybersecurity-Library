#!/usr/bin/env python3
"""Recover a DSA private key when the signing nonce has at most 16 bits.

Usage: python3 source.py [input.json]
Output: report.txt, with k on line 1 and x on line 2.
"""

import hashlib
import json
import sys
from pathlib import Path

MAX_NONCE = (1 << 16) - 1


def recover_key(data):
    """Recover (k, x) from the flat JSON format used in the assignment."""
    p = int(data["p"])
    q = int(data["q"])
    g = int(data["g"])
    y = int(data["y"])
    r = int(data["r"])
    s = int(data["s"])

    if "h" in data:
        digest = data["h"]
        if isinstance(digest, str):
            h = int(digest, 16)
        else:
            h = int(digest)
    else:
        h = int.from_bytes(
            hashlib.sha1(data["m"].encode("utf-8")).digest(), "big"
        )

    if not (p > 2 and q > MAX_NONCE and 1 <= r < q and 1 <= s < q):
        raise ValueError("Invalid DSA parameters or signature")

    # From s = k^(-1) * (h + x*r) mod q:
    # x = (s*k - h) * r^(-1) mod q.
    r_inverse = pow(r, -1, q)

    # Reuse g^k mod p from the previous iteration: one modular
    # multiplication per nonce instead of repeated exponentiation.
    g_to_k = 1
    for k in range(1, MAX_NONCE + 1):
        g_to_k = (g_to_k * g) % p

        if g_to_k % q == r:
            x = ((s * k - h) * r_inverse) % q

            # Verify against the public key before accepting the nonce.
            if pow(g, x, p) == y:
                return k, x

    raise ValueError("No valid nonce found in the range 1 to 65535")


def main():
    if len(sys.argv) > 2:
        raise SystemExit("Usage: python3 source.py [input.json]")

    if len(sys.argv) == 2:
        input_path = Path(sys.argv[1])
    else:
        input_path = Path("input.json")

    with input_path.open("r", encoding="utf-8") as input_file:
        data = json.load(input_file)

    k, x = recover_key(data)
    Path("report.txt").write_text(f"{k}\n{x}\n", encoding="ascii")
    print("Recovered key; wrote report.txt")


if __name__ == "__main__":
    main()
