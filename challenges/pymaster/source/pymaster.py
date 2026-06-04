import base64
import itertools
import random

EXPECTED = b"bsr236169cacdO9Zx6eaP3Dymi4onu4RJYejZ+R9kjNMAhrjpzuY+jotYtH6zjUj62rb3Oh="

def encrypt(content: bytes, key: bytes) -> bytes:
    return bytes(c ^ k for c, k in zip(content, itertools.cycle(key)))


if __name__ == "__main__":
    key = random.randbytes(16)

    content = input("type your answer: ").encode("ascii")
    encrypted = encrypt(content, key)
    encoded = base64.b64encode(encrypted)

    if encoded == EXPECTED:
        print("hooray!!!")
    else:
        print("more efforts needed!")
