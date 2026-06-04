# ob 一串字母

> Obfuscation ~~（ob 一串字母）~~，我，毋惧混淆。
> 
> > 请使用 Node.js 21 及以上版本运行。
> > 运行命令: `node ob.js`

## 引入

这道题目名字纯属我不知道在想什么想到了这个（大概率是看 *Ave Mujica* 看的）:

![](image/Screenshot_20250428_084933.png)

## 解题思路

可以先执行一下，虽然说也看不出来什么:

![](image/Screenshot_20250428_085202.png)

打开 `ob.js` 文件:

![](image/Screenshot_20250428_085237.png)

可以发现源码被混淆了。

我们可以使用在线 JS 反混淆工具 *[Obfuscator.io Deobfuscator](https://obf-io.deobfuscate.io/)* 反混淆出来:

![](image/Screenshot_20250428_085747.png)

反混淆出来的源码如下:

```javascript
const f = require('node:readline/promises');
const F = z => {
    const y = atob(z);
    const x = [...y].map(I => I.charCodeAt(0));
    return {
        'salt': new Uint8Array(x.slice(0, 16)),
        'content': new Uint8Array(x.slice(16))
    };
};
const d = async (x, I, M, W = null) => {
    if (W !== null && W.length !== 16) {
        throw new RangeError("length of salt should be 16.");
    }
    const G = new TextEncoder();
    const Q = G.encode(x);
    const b = Q.length + (8 - Q.length % 8);
    const Z = new Uint32Array(Q.buffer.transfer(b));
    const L = {
        name: "PBKDF2"
    };
    const V = await crypto.subtle.importKey("raw", G.encode(I), L, false, ["deriveBits", "deriveKey"]);
    W = W ?? crypto.getRandomValues(new Uint8Array(16));
    const g = {
        "name": "PBKDF2",
        "salt": W,
        iterations: 0x927c0,
        "hash": "SHA-256"
    };
    const a = await crypto.subtle.deriveBits(g, V, 128);
    const v = new Uint32Array(a);
    const X = [];
    for (let l = 0; l < Z.length; l += 2) {
        let j = 0;
        let C = Z[l];
        let S = Z[l + 1];
        for (let K = 0; K < M; K++) {
            C += (S << 4 >>> 0 ^ S >>> 5) + S ^ j + v[j & 3];
            C = C >>> 0;
            j = j + 2654435769 >>> 0;
            S += (C << 4 >>> 0 ^ C >>> 5) + C ^ j + v[j >> 11 & 3];
            S >>> 0;
        }
        X.push(C, S);
    }
    const H = new Uint32Array(X);
    const O = new Uint8Array(H.buffer);
    const t = btoa(String.fromCharCode(...W, ...O));
    return t;
};
const u = {
    "input": process.stdin,
    output: process.stdout
};
const U = f.createInterface(u);
U.on("close", () => process.exit(0));
const m = async () => {
    const y = atob("Tm9nb3JpIG5vIGppbnNlaSwgV2F0YWt1c2hpIG5pIGt1ZGFzYWku");
    const x = F("lzQlJ5+/sTtIwHxWsrrZeSB+szUgbxvxjm3TG5Pe4ZSngrBWZMZzyB36VfKElDwHLqnINH6qhjeb3E9D21NfJg==").salt;
    const I = await U.question("input your answer: ");
    const M = await d(I, y, 32, x);
    if (M === "lzQlJ5+/sTtIwHxWsrrZeSB+szUgbxvxjm3TG5Pe4ZSngrBWZMZzyB36VfKElDwHLqnINH6qhjeb3E9D21NfJg==") {
        console.log("correct!");
    } else {
        console.log("incorrect xwx");
    }
    U.close();
};
m();
```

首先我们可以通过 `d` 函数中使用了 `crypto` 模块直接推测出 `d` 函数为加密函数，先将其重命名为 `encrypt` 函数。

随后根据最后调用的 `m` 函数，可重命名其为 `main` 函数。

我们可以先根据 `require` 函数导入的 readline 库以及相关变量进行简单的重命名处理一下:

![](image/Screenshot_20250428_090818.png)

![](image/Screenshot_20250428_090843.png)

看到 `encrypt` 函数的开头三行，可判断出 `W` 参数为 salt:

![](image/Screenshot_20250428_091011.png)

转到 `main` 函数，结合上面 `W` 参数的推断以及 `x` 变量的赋值，根据推断可判断出 `x` 变量为 salt:

![](image/Screenshot_20250428_091254.png)

我们先看到 59 行，可判断出 `I` 变量为用户输入内容。

我们再看到 60 行，`M` 为调用 `encrypt` 函数的返回结果，其中 `x` 已经推断出来是盐，`I` 为用户输入内容（即待加密内容），另外两个参数暂时无法推断出来，可以先不看，至少我们可以知道 `M` 为用户输入经过盐 `x` 加密的加密内容。

然后看到 `if` 判断，可以看到 `M` 与一个字符串进行对比，根据下面的控制台输出内容，不难推测出该字符串为用户输入了正确 flag 之后加密后的预期结果。

同时我们会发现 `if` 判断的字符串与 58 行传入 `F` 函数的字符串完全一致，再结合 `F` 函数的定义:

![](image/Screenshot_20250428_091519.png)

我们可以推测出 `F` 函数能够解析加密结果并分离出 salt 值以及 content (加密内容)。

我们可以现将以上推测的变量以及函数重命名一下，以便于分析:

![](image/Screenshot_20250428_092440.png)

我们再回到 `encrypt` 函数，根据上面的判断可以将第一个参数重命名为 `plaintext` 以便于分析。

先看到 14 - 17 行:

![](image/Screenshot_20250428_092733.png)

第 14 行 `G` 变量赋值为 `TextEncoder` 类的实例，`Q` 变量为 `plaintext` 经过 `TextEncoder` encode 的结果。（`TextEncoder.encode` 可以类比于 Python 的 `str.encode` 函数，都是根据给出的编码将字符串类型编码为 `u8` 数组）

第 16 行 `b` 赋值为 `Q` 数组对齐到 8 字节大小后的长度，第 17 行则是将 `Q` 数组对齐到 8 字节大小并转换为 `Uint32Array` (`u32` 数组)。

不了解 JavaScript 的 `ArrayBuffer` 机制的，上面所述的 `Uint8Array` 到 `Uint32Array` 的转换可类比成以下 C 代码:

```c
uint8_t   uint8_array[] = { ... };
uint32_t* uint32_array  = (uint32_t*)uint8_array;
```

综上信息可以将以上四个变量重命名一下:

![](image/Screenshot_20250428_093324.png)

再看到 18 - 30 行:

![](image/Screenshot_20250428_093445.png)

可以看到 18 - 21 行调用了 `crypto.subtle.importKey` 函数，我们可以查阅 [MDN 文档](https://developer.mozilla.org/zh-CN/docs/Web/API/SubtleCrypto/importKey) 看到:

> SubtleCrypto 接口的 importKey() 方法用于导入密钥。
> 
> ```javascript
> importKey(format, keyData, algorithm, extractable, keyUsages)
> ```
> 
> - `format`: 一个字符串，用于描述要导入的密钥的数据格式。
> - `keyData`: 一个 `ArrayBuffer`、`TypedArray`、`DataView` 或 `JSONWebKey` 对象，包含了给定格式的密钥。
> - `algorithm`: 一个对象，定义了要导入的密钥的类型和特定于算法的额外参数。
> - `extractable`: 一个布尔值，表示是否可能使用 `SubtleCrypto.exportKey()` 或 `SubtleCrypto.wrapKey()` 方法来导出密钥。
> - `keyUsages`: 一个数组，表示生成出来的密钥可被用于做什么。

再根据 21 行的调用，可以推断出 `encrypt` 函数 `I` 参数为密码。

然后看到 22 行，此处针对 salt 为 `null` 的情况下生成一个随机盐值，而在存在盐值情况下使用给定盐值。

再看到 23 - 29 行调用了 `crypto.subtle.deriveBits` 函数，查阅 [MDN 文档](https://developer.mozilla.org/zh-CN/docs/Web/API/SubtleCrypto/deriveBits) 看到:

> SubtleCrypto 接口的 deriveBits() 方法用于从一个基本密钥派生比特序列（数组）。
> 
> ```javascript
> deriveBits(algorithm, baseKey, length)
> ```
> 
> - `algorithm`: 一个对象，用于定义使用的派生算法。
> - `baseKey`: 一个 CryptoKey，表示派生算法的输入。
> - `length`: 一个数字，表示要派生的比特位数。

再根据 23 - 29 行代码，可以推断出此处使用传入函数的密码，通过 `PBKDF2` 派生函数（迭代次数为 `0x927c0` (600000)）派生出了 128 位（32 字节）的密钥。

最后看到 30 行将输出的密钥（为 `Uint8Array` 类型）转换为 `Uint32Array`。

根据以上信息可以重命名各变量名称:

![](image/Screenshot_20250428_100211.png)

同时我们可以将 `main` 函数中的 `y` 变量重命名为 `password`:

![](image/Screenshot_20250428_101721.png)

再看到 31 - 44 行:

![](image/Screenshot_20250428_095433.png)

我们此处可以先将 39 行的 `2654435769` 转换为 Hex:

![](image/Screenshot_20250428_095625.png)

再根据 `<< 4`、`>> 5`、`& 3` 以及在两个 value 操作中间 `j` 值增加 `0x9e3779b9` 等特征不难推断出此处为 *XTEA* 加密，可以重命名一下变量名:

![](image/Screenshot_20250428_102818.png)

看到 45 - 48 行:

![](image/Screenshot_20250428_100424.png)

先看到 45 行，`encrypted` (加密结果) 转换为 `Uint32Array` 并赋值到 `H`。

此处转换与前面的 `Uint8Array` 转 `Uint32Array` 转换不太一样，可以等效为以下 C 代码:

```c
number_t  number_array[N] = { ... };
uint32_t* uint32_array[N];

for (size_t i = 0; i < N; i++) {
    uint32_array[i] = (uint32_t)number_array[i];
}
```

（注：此处的 `number_t` 类型代指 JavaScript 中的 `Number` 类型）

然后看到 46 行，将 `H` 转换为 `Uint8Array` 并赋值到 `O`。（此处与前面的 `Uint8Array` 转换为 `Uint32Array` 原理相同）

随后 47 行则将 `salt` 和 `O` 拼接起来并转换为 Base64 字符串，赋值到 `t`。

最后 48 行返回 Base64 字符串 `t`。

我们可以将以上变量进行重命名:

![](image/Screenshot_20250428_102106.png)

至此我们的反混淆分析工作已经大功告成了！

反混淆后的完整代码:

```javascript
const readline = require('node:readline/promises');
const parseCiphertext = z => {
    const decoded = atob(z);
    const bytes = [...decoded].map(I => I.charCodeAt(0));
    return {
        'salt': new Uint8Array(bytes.slice(0, 16)),
        'content': new Uint8Array(bytes.slice(16))
    };
};
const encrypt = async (plaintext, password, num_round, salt = null) => {
    if (salt !== null && salt.length !== 16) {
        throw new RangeError("length of salt should be 16.");
    }
    const encoder = new TextEncoder();
    const encodedPlaintext = encoder.encode(plaintext);
    const alignedSize = encodedPlaintext.length + (8 - encodedPlaintext.length % 8);
    const plaintextBlocks = new Uint32Array(encodedPlaintext.buffer.transfer(alignedSize));
    const importKeyAlgo = {
        name: "PBKDF2"
    };
    const key = await crypto.subtle.importKey("raw", encoder.encode(password), importKeyAlgo, false, ["deriveBits", "deriveKey"]);
    salt = salt ?? crypto.getRandomValues(new Uint8Array(16));
    const deriveBitsAlgo = {
        "name": "PBKDF2",
        "salt": salt,
        iterations: 0x927c0,
        "hash": "SHA-256"
    };
    const derivedKey = await crypto.subtle.deriveBits(deriveBitsAlgo, key, 128);
    const keyBlocks = new Uint32Array(derivedKey);
    const encrypted = [];
    for (let l = 0; l < plaintextBlocks.length; l += 2) {
        let sum = 0;
        let v0 = plaintextBlocks[l];
        let v1 = plaintextBlocks[l + 1];
        for (let i = 0; i < num_round; i++) {
            v0 += (v1 << 4 >>> 0 ^ v1 >>> 5) + v1 ^ sum + keyBlocks[sum & 3];
            v0 = v0 >>> 0;
            sum = sum + 0x9e3779b9 >>> 0;
            v1 += (v0 << 4 >>> 0 ^ v0 >>> 5) + v0 ^ sum + keyBlocks[sum >> 11 & 3];
            v1 >>> 0;
        }
        encrypted.push(v0, v1);
    }
    const encryptedBlocks = new Uint32Array(encrypted);
    const encryptedBytes = new Uint8Array(encryptedBlocks.buffer);
    const result = btoa(String.fromCharCode(...salt, ...encryptedBytes));
    return result;
};
const rlParams = {
    "input": process.stdin,
    output: process.stdout
};
const rl = readline.createInterface(rlParams);
rl.on("close", () => process.exit(0));
const main = async () => {
    const password = atob("Tm9nb3JpIG5vIGppbnNlaSwgV2F0YWt1c2hpIG5pIGt1ZGFzYWku");
    const salt = parseCiphertext("lzQlJ5+/sTtIwHxWsrrZeSB+szUgbxvxjm3TG5Pe4ZSngrBWZMZzyB36VfKElDwHLqnINH6qhjeb3E9D21NfJg==").salt;
    const answer = await rl.question("input your answer: ");
    const encrypted = await encrypt(answer, password, 32, salt);
    if (encrypted === "lzQlJ5+/sTtIwHxWsrrZeSB+szUgbxvxjm3TG5Pe4ZSngrBWZMZzyB36VfKElDwHLqnINH6qhjeb3E9D21NfJg==") {
        console.log("correct!");
    } else {
        console.log("incorrect xwx");
    }
    rl.close();
};
main();
```

我们可以直接将修改 `encrypt` 函数的 *XTEA* 加密部分修改为解密过程，于是我们可以得到 `decrypt` 函数。

我们可以找到 [现成的 XTEA JS 实现](https://github.com/simplito/xtea-js/blob/master/xtea.js) 并写出以下脚本:

```javascript
const decrypt = async (ciphertext, password, num_round) => {
    // 解析 ciphertext 并分离出 salt 及 content (encrypted)
    const decoded = atob(ciphertext);
    const bytes = [...decoded].map(I => I.charCodeAt(0));
    const salt = new Uint8Array(bytes.slice(0, 16));
    const encrypted = new Uint8Array(bytes.slice(16));
    const encryptedBlocks = new Uint32Array(encrypted.buffer);

    // 派生密钥
    const encoder = new TextEncoder();
    const keyMaterial = await crypto.subtle.importKey(
        "raw",
        encoder.encode(password),
        { name: "PBKDF2" },
        false,
        ["deriveBits", "deriveKey"]
    );
    const derivedKey = await crypto.subtle.deriveBits(
        {
            "name": "PBKDF2",
            "salt": salt,
            iterations: 600000,
            "hash": "SHA-256"
        },
        keyMaterial,
        128
    );
    const key = new Uint32Array(derivedKey);

    // XTEA 解密
    const decrypted = [];
    const delta = 0x9E3779B9;

    for (let i = 0; i < encryptedBlocks.length; i += 2) {
        let sum = (delta * num_round) >>> 0;

        let v0 = encryptedBlocks[i];
        let v1 = encryptedBlocks[i + 1];

        for (let j = 0; j < num_round; j++) {
            v1 -= (((v0 << 4) >>> 0 ^ (v0 >>> 5)) + v0) ^ (sum + key[(sum >> 11) & 3]);
            v1 = v1 >>> 0;
            sum = (sum - delta) >>> 0;
            v0 -= (((v1 << 4) >>> 0 ^ (v1 >>> 5)) + v1) ^ (sum + key[sum & 3]);
            v0 = v0 >>> 0;
        }

        decrypted.push(v0, v1);
    }

    // 将解密出来的 Block (Uint32Array) 转换为 Uint8Array
    const decryptedBlocks = new Uint32Array(decrypted);
    const decryptedBytes = new Uint8Array(decryptedBlocks.buffer);
    const decoder = new TextDecoder();
    const plaintext = decoder.decode(decryptedBytes);

    return plaintext;
};

const main = async () => {
    const ciphertext = "lzQlJ5+/sTtIwHxWsrrZeSB+szUgbxvxjm3TG5Pe4ZSngrBWZMZzyB36VfKElDwHLqnINH6qhjeb3E9D21NfJg==";
    const password = atob("Tm9nb3JpIG5vIGppbnNlaSwgV2F0YWt1c2hpIG5pIGt1ZGFzYWku");

    const decrypted = await decrypt(ciphertext, password, 32);
    console.log(decrypted);
}

main();
```

运行脚本:

![](image/Screenshot_20250428_104704.png)

可获得 flag 为 `flag{y0U_cAn_5haRE_xT3A_t1M3_w1t7_0bL1vIon1s}`。
