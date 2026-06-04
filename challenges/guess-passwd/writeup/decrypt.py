import itertools


def xor(data: bytes, key: bytes) -> bytes:
    return bytes(c ^ k for c, k in zip(data, itertools.cycle(key)))


if __name__ == "__main__":
    ciphertext = bytes.fromhex(
        "57380c503c1701063272290c63631d43185e420b1f04315c43275c552b5c6e641a076612"
    )
    key = xor(b"flag{}", ciphertext[:5] + ciphertext[-1:])
    plaintext = xor(ciphertext, key)
    print(plaintext)
