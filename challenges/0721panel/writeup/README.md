# 0721panel

> rk ~~在 0721 的时候（指日期 07/21）~~ 写了个服务器面板（半成品），并在自己服务器上搭建了一个 Demo 公开给大家访问，你看看你能发现什么漏洞吗？

## 解题思路

打开网页后可以看到测试账户以及密码:

![](images/Screenshot_20250427_090128.png)

进入管理系统，并使用该测试账户登录，可以看到以下界面:

![](images/Screenshot_20250427_090416.png)

当我们尝试调用下载文件接口时可以发现权限不足:

![](images/Screenshot_20250427_090458.png)

此时我们可以转向观察用户信息是怎么获取到的。

打开 DevTools，转到 `网络 (Network)` 工具，可以看到:

![](images/Screenshot_20250427_090638.png)

其使用了 `/api/users` 接口进行用户信息的获取，但我们不难发现，他获取的字段是通过 `fields` 这个 Query 来实现控制的。

我们不妨大胆的猜测一下能加上 `password` 字段获得密码:

![](images/Screenshot_20250427_090920.png)

经测试可发现 API 返回了密码的 Hash 值。

### 登录解法 1

可以猜测密码的 Hash 值为 MD5 Hash。

使用在线工具（此处使用 [cmd5](https://cmd5.org/)）可以破解出密码:

![](images/Screenshot_20250427_091049.png)

再将获取到的用户名和密码拿去登录可发现登录成功。

### 登录解法 2

可以查看 Cookies 发现 `token` 值结构为 `{b64encode(username)}:{password_hash}`

![](images/Screenshot_20250428_120441.png)

![](images/Screenshot_20250428_120559.png)

编码 `root` Base64 得 `cm9vdA==`:

![](images/Screenshot_20250428_120956.png)

将 `token` 修改为 `cm9vdA==:[password_hash]` 刷新即可以 root 用户访问。

### 获取 flag

再使用文件下载接口下载 `/flag` 文件即可获取到 flag:

![](images/Screenshot_20250427_091217.png)
