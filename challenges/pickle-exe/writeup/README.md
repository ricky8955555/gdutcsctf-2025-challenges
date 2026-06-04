# pickle-exe

> > “诶，你说在 Web 题目里面有这么多 pickle 反序列化漏洞题，而且 pickle 也能够调用函数，那你说我是不是可以直接用 pickle 写出一个程序呢？”
> 
> rk 如此说着便写出来了一个 pickle 程序，看看你能不能找到 flag？

## 引入

这道题还真是我 ~~灵机一动~~ 在 Web 领域中的漏洞汲取灵感，用 Pickle 编写了一套程序。（其实也有跟自己之前做过一道 pickle jail 题了解过 pickle 的工作原理有关）

因为可能大家不太熟悉 Pickle 的工作原理，下面我会讲一下。

## Pickle 工作原理

在 Pickle 加载字节码的时候，跟一般的二进制应用比较相似，它也有一个 Stack (栈)。另外 Pickle 还有一个不太一样的东西叫 Memo，你可以当作他是一个 `dict[int, Any]`，他可以将栈上的东西赋予一个整数值以方便调取使用。

Pickle 的 opcode 可以在 [pickle 源代码](https://github.com/python/cpython/blob/3.11/Lib/pickle.py) 中看到。

我们这里拿几个关键的 opcode 举例解释一下:

（由于这边我们只需要用到 *Protocol 0* 的字节码，下面的解释只以在 *Protocol 0* 中的行为解释）

1. `INT`

    ```python
    INT = b'I'  # push integer or bool; decimal string argument
    ```

    创建一个整数型，并将该整数型 Push 到栈顶。

    `INT` 字节码后面跟随着整数型数字的字符串形式，并以 `\n` 换行结尾。如数字 `114514` 便是 `I114514\n`。

2. `POP`

    ```python
    POP = b'0'  # discard topmost stack item
    ```

    将栈顶的值 Pop 出来并丢弃。

3. `PUT`

    ```python
    PUT = b'p'  # store stack top in memo; index is string arg
    ```

    将栈顶的值保存到 Memo 的指定键中。

    跟 `INT` 的参数一样，`PUT` 字节码后面跟随着键值的字符串形式，并以 `\n` 换行结尾。如将栈顶的值以 `114514` 为键存储到 Memo 上便是 `p114514\n`。

    （注意 `PUT` 操作不会对栈顶的值 Pop）

4. `GET`

    ```python
    GET = b'g'  # push item from memo on stack; index is string arg
    ```

    将 Memo 指定键对应的值 Push 到栈顶。

    跟 `PUT` 的参数一样，`GET` 字节码后面跟随着键值的字符串形式，并以 `\n` 换行结尾。如将 Memo 中 `114514` 键对应的值 Push 到栈顶便是 `g114514\n`。

    （注意 `GET` 操作不会删除 Memo 中的值）

5. `MARK`

    ```python
    MARK = b'('  # push special markobject on stack
    ```

    添加标记到栈顶。

6. `TUPLE`

    ```python
    TUPLE = b't'  # build tuple from topmost stack items
    ```

    将当前栈中最顶上的 Mark 标记到栈顶位置的元素 Pop 出来放置到 Tuple 元组中，并将 Mark 标记丢弃，将元组 Push 到栈顶。

    比如:

    ```pickle
    (
    I114514
    I1919810
    t
    ```

    就会向栈顶 Push 一个 `(114514, 1919810)` 元组。

7. `REDUCE`

    ```python
    REDUCE = b'R'  # apply callable to argtuple, both on stack
    ```

    将栈顶 Pop 出来作为函数调用的参数 `args`（参数为 `tuple` 类型），再将栈顶 Pop 出来作为函数 `func`，并调用 `func(*args)`，将返回值 Push 到栈顶。


剩下的字节码可以通过阅读 `pickle` 库的源代码进行分析得知，此处不做过多分析。

## 解题思路

拿到二进制文件之后，执行出来跟一般的程序没有多大区别:

![](images/Screenshot_20250429_011332.png)

根据题目所提到的 *pickle* 可以推断出为 Python 脚本打包后的二进制文件，我们可以使用 `pyinstxtractor` 进行解包:

![](images/Screenshot_20250429_011512.png)

通过使用 `pycdc` 可反编译出 `chal.pyc` 的内容

![](images/Screenshot_20250429_011621.png)

反编译出来的 Python 代码不难分析: Pickle 加载了一段 Base64 解码出来的 Pickle 字节码。

我们这里可以使用 `pickletools` 的 `dis` 函数很方便地反编译 Pickle 字节码:

![](images/Screenshot_20250429_040407.png)

我们可以看到最后面的 `highest protocol among opcodes`:

![](images/Screenshot_20250429_041419.png)

可以发现 Protocol 版本为 0，这意味着:

> Protocol version 0 is the original “human-readable” protocol
> (ref. https://docs.python.org/3/library/pickle.html)

这边 human-readable 说明了我们可以确保 Protocol 0 字节码中的所有字符都是 printable 的，这也方便我们对 Pickle 字节码进行手动 Patch。

为了加深大家对 Pickle 字节码的理解，我此处将针对 33B - 127B 的字节码进行解释:

```
   33: c    GLOBAL     '__builtin__ getattr'
   54: p    PUT        1
   57: (        MARK
   58: c            GLOBAL     'random Random'
   73: V            UNICODE    'seed'
   79: p            PUT        2
   82: t            TUPLE      (MARK at 57)
   83: R        REDUCE
   84: p        PUT        3
   87: (        MARK
   88: c            GLOBAL     'random Random'
  103: p            PUT        4
  106: (            MARK
  107: t                TUPLE      (MARK at 106)
  108: R            REDUCE
  109: p            PUT        5
  112: I            INT        218105633
  123: t            TUPLE      (MARK at 87)
  124: p        PUT        6
  127: R        REDUCE
```

首先 33B 获取了 `__builtin__.getattr` 函数，在 54B 将该函数放置到 Memo 的 `1` 位置。

随后 57B 创建了个 Mark 标记，58B 获取了 `random.Random` 类，73B 创建了 `"seed"` 字符串到栈顶，并将 `"seed"` 字符串放置到 Memo 的 `2` 位置，将前面产生的 `Random` 类和 `seed` 字符串放到 Tuple 元组里。（此时产生了元组 `(random.Random, "seed")`）

然后在 83B 进行 `REDUCE` 操作，此时栈顶为 `(random.Random, "seed")`，Pop 出来作为参数 Tuple，随后栈顶为 `__builtin__.getattr` 函数，Pop 出来作为被调用函数。此时 `REDUCE` 调用为 `__builtin__.getattr(random.Random, "seed")`，将调用返回值（即 `random.Random.seed` 函数）Push 到栈顶，并在 84B 将返回值放置到了 Memo 的 `3` 位置。

随后 87B 创建了个 Mark 标记:

1. 88B 获取了 `random.Random` 类，103B 将 `random.Random` 类放置到 Memo 的 `4` 位置，106B 创建了个 Mark 标记，随后 107B 立即被 `TUPLE` 操作码消耗掉产生一个空元组。在 108B 进行 `REDUCE` 操作，此时调用为 `random.Random()`，将调用返回值（即 `random.Random` 实例）Push 到栈顶，并在 109B 将返回值放置到了 Memo 的 `5` 位置。

2. 112B 创建了整数型 `218105633` (~~`hex(218105633)='0x0d000721'`~~) 到栈顶。

在 123B 进行 `TUPLE` 操作，此时栈顶到最顶部的 Mark 标记有两个值: 

1. `random.Random` 实例（此处命名为 `random_inst`）

2. 整数型 `218105633`

故产生元组 `(random_inst, 218105633)` 到栈顶，并在 124B 将元组放置到 Memo 在 `6` 位置。

在 127B 进行 `REDUCE` 操作，此时栈顶为 `(random_inst, 218105633)`，Pop 出来作为参数 Tuple，随后栈顶为 `random.Random.seed` 函数，Pop 出来作为被调用函数。此时 `REDUCE` 调用为 `random.Random.seed(random_inst, 218105633)`，等价于 `random_inst.seed(218105633)`。

相信到这里，你已经对 Pickle 了解不少了，剩下的步骤我不过多解释了，反编译预期结果可以参考给出来的源代码 `compile.py`。

此处我将介绍一种最为简单的 Patch 方法进行解题。

我们可以看到 324B 开始的部分:

![](images/Screenshot_20250429_044907.png)

看到 `flag{` 以及 `__add__` 函数不难猜测这边是生成并拼接预测 flag 的过程。

再看到 143B 开始的部分:

![](images/Screenshot_20250429_044625.png)

根据前面直接运行和分析的结果，不难猜测出来这里调用为 `print("is correct:", __builtin__.unicode.__eq__(input, expected_flag))`。

根据上面的猜测，我们可以将 `__builtin__.unicode.__eq__` 直接 patch 成 `print` 函数即可输出目标结果。

可以看到 162B 处将 143B 获取到的 `__builtin__.print` 函数放到了 Memo 的 `10` 位置。

再看到 184B - 230B，回忆一下前面 `__builtin__.getattr` 函数放到了 Memo 的 `1` 位置，也就是说 184B 获取了 `__builtin__.getattr` 函数，不难分析出 230B 调用为 `__builtin__.getattr(__builtin__.unicode, "__eq__")`。

我们只需要在 230B 后面将获取到的 `__builtin__.unicode.__eq__` 函数 Pop 掉，然后把 Memo `10` 位置的 `__builtin__.print` 函数 Push 到栈顶就能实现函数的 Patch。

也就是我们需要在 230B 后面构造出以下操作:

```
POP
GET 10
```

根据前面对 Pickle 工作原理的解释，我们可以构造出来字节码 `b"0g10\n"`。

我们可以用以下代码产生新的字节码:

```python
patched_bytecode = bytecode[:231] + b"0g10\n" + bytecode[231:]
```

另外别忘了 `chal.pyc` 里面还有个 `dummy_function` 要补充上定义（不然 `pickle.loads` 会因为缺少这个函数失败）:

```python
def dummy_function(*args):
    pass
```

于是我们可以无需过多地分析 Pickle 字节码执行过程，仅通过添加 5B 内容也能获得 flag:

![](images/Screenshot_20250429_050247.png)

flag 为 `flag{p1cKl3_i5_s0o0o_p0w3rrrfU111_22584bab1d01285c}`。
