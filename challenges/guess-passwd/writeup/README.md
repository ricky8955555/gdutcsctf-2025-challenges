# guess-passwd

> rk 写了个加密脚本，并使用这个脚本加密了一串字符，把脚本输出贴到了脚本里，你能猜到 rk 加密了什么东西吗？

## 题目代码

```python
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
```

## 解题思路

首先看到 `encrypt` 函数，不难看出是 XOR 加密。

再看到 flag 长度是 `36`，密钥的长度是 `6`。

根据 XOR 的可逆性，我们可以通过已知明文和对应密文进行 XOR 运算得出密钥。

头部 5 字节的 `flag{` 刚好可以爆出密钥的前五位，由于 XOR 密钥是 **循环使用** 的，而 **刚好** 加密最后一位 `}` 的时候使用对应密钥的最后一位（根据前面 flag 长度和密钥长度判断）。至此我们已经可以将完整的密钥爆破出来了。

可以编写以下脚本解密得结果:

```python
import itertools


def xor(data: bytes, key: bytes) -> bytes:
    return bytes(c ^ k for c, k in zip(data, itertools.cycle(key)))


if __name__ == "__main__":
    ciphertext = bytes.fromhex(
        "57380c503c1701063272290c63631d43185e420b1f04315c"
        "43275c552b5c6e641a076612"
    )
    key = xor(ciphertext[:5] + ciphertext[-1:], b"flag{}")
    plaintext = xor(ciphertext, key)
    print(plaintext)
```

运行脚本可得出 flag: `flag{x0R_EncR7pt_1s_r3v3rs1bl3_0w0!}`
