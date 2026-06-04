# zig-zag

> Zig 语言作为 C 语言的替代品，rk 出于好奇心学习了一下。
> 
> > “Zig 太能干了，设计的可太妙了！”
> > “挖！Zig 还能这么玩！！”
> 
> rk 如此感叹道并写出了一个应用，内心深处偷偷暗喜着：
> 
> > “这么写你们肯定找不到吧 >w<”
> 
> 你能找到 rk 藏在里面的 flag 吗？

## 引入

其实这道题是在自己给新项目写 Zig 代码的时候用到了 `inline for`，~~灵机一动~~想到了用这个 `inline for` 的循环展开功能做一道逆向动态调试题。

## 解题思路

（因为本人不怎么会用 *IDA*，平时都是使用的 *Binary Ninja* 和 *Ghidra* 进行逆向的，所以本题使用 *Binary Ninja* 进行演示）

首先在 Symbols 里面搜索 `main` 能看到以下函数:

![](images/Screenshot_20250429_073729.png)

我们先打开 `main.main` 函数查看:

![](images/Screenshot_20250429_080158.png)

为了分析方便，我们可以先将传进来的 `arg1` 参数重命名为 `env`（至少我们是用不到这个参数的，分析可以知道它是由 `start.posixCallMainAndExit` 函数启动时传进来的一个值）。

可以看到 `010de0cc` 处调用了 `main.createTable` 函数，看名字不难推测出来是创建了一个表。

双击跟随到 `main.createTable` 函数可以发现 Binary Ninja 报告这是一个很大的函数，需要强行执行分析:

![](images/Screenshot_20250429_073901.png)

就算我们执行强行分析，我们也无法很好地理解函数内部的过程，因此我们此处需要使用动态调试获得创建出来的表。

看到 `main.main` 函数调用 `main.createTable` 函数时传入的 buffer `var_2a0`:

![](images/Screenshot_20250429_074437.png)

buffer 范围为 `entry-0x2a0 ~ entry-0x1a0`，即大小为 `0x100` (`256`)。

此处我们使用 `Tab` 键将反编译等级切换至 `Disassembly` (反汇编) 查看函数调用具体过程:

![](images/Screenshot_20250429_075043.png)

可以看到在 `010de0c0` 处将 `var_2a0` 的地址赋值到 `rdi` 寄存器上，然后在 `010de0cc` 处调用了 `main.createTable` 函数。

我们可以将断点打在这两个指令的下一个指令处 `010de0c7` 以及 `010de0d1` 以观察 `var_2a0` 的地址以及 `table` 的内存内容。

此处将利用 `gdb` + `pwndbg` 进行调试演示:

![](images/Screenshot_20250429_075441.png)

在打好断点后输入 `r` (`run`) 指令运行程序:

![](images/Screenshot_20250429_075540.png)

可以看到第一个断点我们可以获得 `rdi` 寄存器的值，也就是 `var_2a0` 的地址为 `0x7fffffffd9f8`（注意这个值每次运行都不一样的，不要直接拿来用）。

然后我们输入 `c` (`continue`) 执行继续执行到下一个断点，然后使用 `dump mem <file> <start> <end>` 指令将 `var_2a0` 的值 dump 出来:

![](images/Screenshot_20250429_080009.png)

此时我们无需分析 `main.createTable` 函数就成功获取到 table 了:

![](images/Screenshot_20250429_080048.png)

回到 `main.main` 函数上，我们可以根据函数的调用猜测出大部分变量的含义并重命名:

![](images/Screenshot_20250429_080804.png)

然后看到中间的 `io.fixed_buffer_stream.fixedBufferStream__anon_31002` 函数调用:

![](images/Screenshot_20250429_081119.png)

我们可以通过查询 Zig 标准库文档了解到:

![](images/Screenshot_20250429_081334.png)

他的作用是将一个 Byte Buffer 转换为 `io.Writer`、`io.Reader` 或 `io.SeekableStream` 类型。（可类比于 Python 的 `io.BytesIO`）

可以推断出来这边的 `s` 变量是一个 Buffer，Buffer 大小为 `0x40` (`64`)。

翻到下面，不难发现有个 `io.Reader.streamUntilDelimiter` 函数的调用，传入了 `stdin` 的 Reader 以及 `fbs` 的 Writer:

![](images/Screenshot_20250429_080948.png)

我们可以通过查询 Zig 标准库文档:

![](images/Screenshot_20250429_081722.png)

并根据函数名 `streamUntilDelimiter` 了解到该函数可以通过 Reader 读取至 delimiter (分隔符) 之前的内容，并将结果通过 Writer 写入。

通过反编译器分析出来的结果，不难发现此处分隔符为 `0xa`，对应字符为 `\n`:

![](images/Screenshot_20250429_082122.png)

我们可以分析出来上述代码是从 `stdin` 读取一行内容，并通过 `FixedBufferStream` 的 `Writer` 写入到 Buffer 里。

看到下面的 `io.fixed_buffer_stream.FixedBufferStream([]u8).getWritten` 和 `mem.trimRight__anon_31046` 函数调用:

![](images/Screenshot_20250429_083546.png)

可以看到 `io.fixed_buffer_stream.FixedBufferStream([]u8).getWritten` 返回了两个值作为传入到了 `mem.trimRight__anon_31046` 函数，并结合传入的 `__anon_31041`:

![](images/Screenshot_20250429_082352.png)

`0xd` 对应字符 `\r`:

![](images/Screenshot_20250429_082420.png)

可以推断出来此处通过 `io.fixed_buffer_stream.FixedBufferStream([]u8).getWritten` 获取了用户输入字符串在 Buffer 里面的部分，并通过 `mem.trimRight__anon_31046` 中可能存在的 `\r` 进行了 Trim 处理。

至于为什么上面两个函数的调用都传回了两个返回值，我们可以先看到下面调用的 `main.bufEncrypt` 函数:

![](images/Screenshot_20250429_082624.png)

我们可以先看到开头的部分:

![](images/Screenshot_20250429_083928.png)

再根据 `main.main` 的调用部分:

![](images/Screenshot_20250429_083048.png)

不难推断出 `arg4` 为 `arg3` 的长度。

我们再回到 `main.main` 函数，`arg3` 和 `arg4` 刚好是 `mem.trimRight__anon_31046` 调用返回的两个值，至此我们可以确认函数返回的两个值分别是 Buffer 的地址以及 Buffer 的长度。

于是我们可以根据上面的分析重命名一下变量名以便分析:

![](images/Screenshot_20250429_084336.png)

![](images/Screenshot_20250429_084407.png)

不难发现 `main.bufEncrypt` 最后一个参数刚好是 `buf_1` 变量的大小 `0x40`。

同时可以根据 `main.main` 调用 `main.bufEncrypt` 函数传入的参数重命名一下参数名以及变量名:

![](images/Screenshot_20250429_085002.png)

忽略掉中间的 panic 调用，我们可以提炼出以下核心代码:

```
for (int64_t i = 0; i u< content_len; i += 1)
    char* ch
    ch.b = content[i]

    uint64_t table_ch = zx.q(*(table + ch))

    int64_t table_ch_1
    table_ch_1.b = *(table + table_ch)
    *(buf + i) = table_ch_1.b
```

再次精简，加密过程便等价于以下 C 代码:

```c
for (size_t i = 0; i < len; i++) {
    buf[i] = table[table[content[i]]];
}
```

可以发现加密过程非常简单。

回到 `main.main` 函数:

![](images/Screenshot_20250429_085229.png)

可以发现剩余的逻辑是通过 `mem.eql__anon_7366` 函数的调用对比加密的字符串与预期字符串的比较了。

我们可以看到传入 `mem.eql__anon_7366` 函数的第二个参数地址对应的内容:

![](images/Screenshot_20250429_085357.png)

不难看出这是加密后的 flag。

结合上面的分析以及 dump 出来的 Table，我们先验证一下 Table 的可逆性（也就是 Table 里面的 256 个字符是否唯一不重复出现的）:

![](images/Screenshot_20250429_085546.png)

我们可以利用 Python 的 `set` 去重发现 Table 具有可逆性。

于是我们可以编写出 Python 脚本进行解密:

```python
with open("table.bin", "rb") as fp:
    table = fp.read()

encrypted = bytes.fromhex(
    "51cbe26e61e2523ccbd7a78887075f08300b80882f2d5f08301b6c5fd67d5f0f"
    "3c6c1b5f06b8605f1b6c06b86ec6606e5fc6365f2fcd3a20"
)
rev_table = {c: i for i, c in enumerate(table)}
decrypted = bytes(rev_table[rev_table[c]] for c in encrypted)
print(decrypted)
```

运行脚本可得到 flag:

![](images/Screenshot_20250429_085938.png)

flag 为 `flag{aN@ly21n9_c0mp1Ex_c0d3_i5_h@3d_bU7_d3bUgI7g_Is_Ez!}`。
