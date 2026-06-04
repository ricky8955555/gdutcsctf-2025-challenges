# pymaster

> **「ようこそ、Python の世界へ。」**
> **「欢迎来到 Python 的世界。」**
> 
> 没有 Python 做不到的，只有你想不到的。
> 欢迎来探索 Python 的奇妙世界，成为 Python 大师。

## 引入

本题目灵感来自于 GeekGame 2024 的同名题目 [pymaster](https://github.com/PKU-GeekGame/geekgame-4th/tree/master/official_writeup/binary-pymaster)。

## 解题思路

拿到二进制文件之后可以先执行一下，虽然说本题并不会有太大的帮助。

根据题目名字可推测出该二进制文件由 Python 脚本打包而来，可使用 `pyinstxtractor` 进行解包处理:

![](images/Screenshot_20250427_081354.png)

但要注意一下运行 `pyinstxtractor` 的 Python 版本，如上图所示使用的 Python 3.11 进行解包，则提示了:

```log
[!] Please run this script in Python 3.9 to prevent extraction errors during unmarshalling
```

这对后面解题有特别大的影响，不使用正确的 Python 版本是无法自动解包出 PYZ 档案。

更换到 Python 3.9 运行 `pyinstxtractor` 便没有提示警告并输出了 PYZ 档案文件数量，说明 PYZ 档案已经被正常解包了:

![](images/Screenshot_20250427_081743.png)

> 关于如何管理并使用多个 Python 版本，可使用 `uv` 这个工具，具体使用方法此处不多赘述，请参考其官网: https://docs.astral.sh/uv/ 。

解包了二进制文件之后，可以拿到 `pymaster.pyc` 文件:

![](images/Screenshot_20250427_082148.png)

直接用 `pycdc` 进行反编译可以看到源代码:

![](images/Screenshot_20250427_082238.png)

但可以发现反编译出来的代码 `encrypt` 函数存在问题，此时可以使用在线工具 [PyLingual](https://www.pylingual.io/)，基本上绝大多数高版本它都能正常反编译:

![](images/Screenshot_20250427_082726.png)

可以看到此处 `encrypt` 函数为:

```python
def encrypt(content: bytes, key: bytes) -> bytes:
    return bytes((c ^ k for c, k in zip(content, itertools.cycle(key))))
```

是个常规的异或加密。

再看到 `if __name__ == "__main__"` 里面的，不难发现有这么一行:

```python
key = random.randbytes(16)
```

难道说 Key 是随机的吗？仔细想一下也是不可能的，Key 随机的话也不可能有稳定的加密结果。

那此时目光应该转向这个 `random` 库是不是有问题了。

转到解包出来文件夹下面的 `PYZ.pyz_extracted`（这个文件夹是否被自动解包出来跟前面是否使用正确的 Python 版本有着密切关系），找到文件夹里面的 `random.pyc`，同样扔给 `PyLingual` 反编译看:

![](images/Screenshot_20250427_084203.png)

不难找到 `Random` 的 `seed` 值是 `'d0Ukn0Wwh7My3ncryPtKeys0st@ble?'`。

结合前面拿到的 Base64: `bsr236169cacdO9Zx6eaP3Dymi4onu4RJYejZ+R9kjNMAhrjpzuY+jotYtH6zjUj62rb3Oh=`，然后再把这个 seed 值拿出来编写脚本:

```python
import base64
import itertools
from random import Random


def decrypt(content: bytes, key: bytes) -> bytes:
    return bytes((c ^ k for c, k in zip(content, itertools.cycle(key))))


if __name__ == "__main__":
    ciphertext = base64.b64decode("bsr236169cacdO9Zx6eaP3Dymi4onu4RJYejZ+R9kjNMAhrjpzuY+jotYtH6zjUj62rb3Oh=")
    random = Random("d0Ukn0Wwh7My3ncryPtKeys0st@ble?")
    key = random.randbytes(16)
    plaintext = decrypt(ciphertext, key)
    print(plaintext)
```

运行一下:

![](images/Screenshot_20250427_085707.png)

诶？怎么回事呢？怎么是乱码？

这时候不要慌张，回想一下前面的 `random` 库被篡改，思考一下是不是 `base64` 库也有换表的情况呢？

同样按照前面反编译 `random` 库的方法，反编译 `base64` 库:

不难发现有这两行:

![](images/Screenshot_20250427_085003.png)

再结合 `b64encode` 函数:

![](images/Screenshot_20250427_085057.png)

可以推断出的确进行了换表处理。

此时可修改脚本:

```python
import base64
import itertools
from random import Random


STD_BASE64CHARS = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
CUSTOM_BASE64CHARS = b"flagy0UF1ndsom3thiN9u5e7OLHErCXvTYMzB8JR6QxIcADWVkGpqwZ4P2SKjb+/"


def decrypt(content: bytes, key: bytes) -> bytes:
    return bytes((c ^ k for c, k in zip(content, itertools.cycle(key))))


if __name__ == "__main__":
    ciphertext_b64_raw = b"bsr236169cacdO9Zx6eaP3Dymi4onu4RJYejZ+R9kjNMAhrjpzuY+jotYtH6zjUj62rb3Oh="
    ciphertext_b64_std = ciphertext_b64_raw.translate(
        bytes.maketrans(CUSTOM_BASE64CHARS, STD_BASE64CHARS)
    )
    ciphertext = base64.b64decode(ciphertext_b64_std)
    random = Random("d0Ukn0Wwh7My3ncryPtKeys0st@ble?")
    key = random.randbytes(16)
    plaintext = decrypt(ciphertext, key)
    print(plaintext)
```

运行一下:

![](images/Screenshot_20250427_085757.png)

成功解出 flag: `flag{y0U_R_r3a1ly_m@5t3ring_p7tH0n_a7d_n0t_r1kr01Led}`
