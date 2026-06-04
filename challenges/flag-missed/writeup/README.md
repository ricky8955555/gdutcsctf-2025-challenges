# flag-missed

> > “啊？你说你找不到你的 flag 了？”
> > “……”
> > “我真不知道啊～”
> > “……”
> > “真不是我干的 QwQ”

## 引入

此题目灵感来源于 [libmbr.so](https://libmbr.so/)。

## 解题思路

访问网页后通过审查元素可看到提示:

![](images/Screenshot_20250428_121334.png)

> 既然你看到了这个标签，那我勉为其难地提示一下吧w: 跟 HTTP 协议的特性有关哦~

既然是 HTTP 特性相关，我们可以利用 `curl -vvv` 或者 `nc` 直接发包看看能不能抓到什么东西。

使用 `curl -vvv` 请求:

![](images/Screenshot_20250428_121746.png)

使用 `nc` 发送 HTTP 请求包:

![](images/Screenshot_20250428_121609.png)

可以看到最后出现了 flag。

至于为什么会看不到 flag，首先看到 Flag 上面的 `Server-Timing` 字段，我们会发现头部也有个 `Server-Timing`，他是在 Header 的 `Trailer` 字段里。

不妨搜索一下 HTTP 的 `Trailer` Header 是什么，我们可以看到 [MDN 文档](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Reference/Headers/Trailer)

> Trailer 是一个响应首部，允许发送方在分块发送的消息后面添加额外的元信息，这些元信息可能是随着消息主体的发送动态生成的，比如消息的完整性校验，消息的数字签名，或者消息经过处理之后的最终状态等。

可以看到 Trailer 是指示响应尾部可能会出现的额外元信息。

至于为什么浏览器看不到，我们可以翻到底下的兼容性列表：

![](images/Screenshot_20250428_122347.png)

可以看到基本上不支持或者支持非常有限。

但这个 HTTP 特性并非一无是处，它在 gRPC (一个基于 HTTP 的 RPC 协议) 中非常重要，具体作用可以自行查阅网络上各种资料得知，此处不作赘述。
