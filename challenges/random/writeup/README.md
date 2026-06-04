# random

> 什么？我的 flag 竟然是随机的？

## 解题思路

使用 *DIE* 可以检测到这是一个 `x86_64-linux-gnu` 的可执行二进制:

![](images/Screenshot_20250429_071128.png)

使用 IDA 反编译可以看到:

![](images/Screenshot_20250429_071356.png)

`v8` 为用户输入的字符串并去除了末尾的 `\r\n`，并且要求输入长度为 `39`。

不难分析出，此处使用了 `0x7a7df1a9` 传入 `srand()` 函数作为随机数生成器的种子，通过 `rand()` 生成随机数与用户输入的每一位字符进行异或，并与 `expected` 字符串对应位进行比较。

（注意随机数生成器在不同的平台下实现不一样，所以需要前面使用 *DIE* 进行检测）

根据 XOR 的可逆性以及固定种子后随机数的稳定性可以写出解题代码:

```c
#include <stdio.h>
#include <stdlib.h>

static const char expected[] = {0xea, 0x5e, 0x17, 0x6f, 0x5f, 0x5c, 
                                0xfe, 0x20, 0x6e, 0x43, 0x22, 0x59,
                                0x89, 0x72, 0xec, 0x7c, 0xbb, 0xe8,
                                0x8c, 0x43, 0xa0, 0x3d, 0x90, 0xc8,
                                0x20, 0x2b, 0xe5, 0x61, 0x36, 0xd7,
                                0xfe, 0x76, 0xfb, 0x56, 0x6c, 0xc1,
                                0x58, 0xfd, 0x1b};

int main() {
    size_t i;

    srand(0x7a7df1a9);
    for (i = 0; i < 39; i++) {
        printf("%c", expected[i] ^ rand());
    }
    puts("");

    return 0;
}
```

以 `x86_64-linux-gnu` 为 target 编译并运行:

![](images/Screenshot_20250429_072356.png)

可得到 flag 为 `flag{y0U_k70w_s3Ed_m@k3_r@ndOM_s7Ab1e!}`。

而如果编译 target 为 Windows 则会产生不正确的结果:

![](images/Screenshot_20250429_072706.png)
