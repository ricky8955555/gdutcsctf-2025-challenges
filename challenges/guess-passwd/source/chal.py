import itertools

def encrypt(content: bytes, key: bytes) -> bytes:
    return bytes(c ^ k for c, k in zip(content, itertools.cycle(key)))


if __name__ == "__main__":
    flag = input("type your flag: ").encode("ascii")

    if not flag.startswith(b"flag{") or not flag.endswith(b"}"):
        raise ValueError("invalid format.")

    key = input("type your key: ").encode("ascii")
    ciphertext = encrypt(flag, key).hex()
    print(f"{len(flag)=}, {len(key)=}, {ciphertext=}")


# len(flag)=36, len(key)=6, ciphertext='57380c503c1701063272290c63631d43185e420b1f04315c43275c552b5c6e641a076612'
