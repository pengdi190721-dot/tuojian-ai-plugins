# 用 socai 看同行近况和评论区（可选）

用于四个地方：第一次使用第五步找对标、[选题雷达](topic-radar.md)第0步看行情、[拆对标](benchmark-remix.md)时读评论区、[视频数据复盘](video-performance-review.md)时读自己视频的评论区。只管抖音和小红书；视频号它读不了。

socai 是第三方开源工具（Apache-2.0，github.com/socai-io/socai），在用户电脑上借他的 Chrome 打开真实页面来读。本技能不打包它，只在用户电脑上已经装好时调用；没装就照原来的办法（联网搜索、用户发来的链接），一样能出选题。WorkBuddy 里要选本地模式才用得上。

## 先看装没装

1. 运行 `socai version --no-check --json`。命令不存在就是没装：不自己下载、不替用户运行安装程序。用户想装，告诉他打开 socai.io 的安装页自己装（苹果电脑和 Windows 能装），装好说一句“帮我检查一下”，按[环境体检](environment-check.md)再查一次。
2. 运行 `socai status --json`。第一次看到“DAEMON_UNAVAILABLE”或“BROWSER_NOT_CONNECTED”是正常的，直接跑一个最小的只读命令，让它连上 Chrome。第一次连接时 Chrome 会弹出允许连接的提示，告诉用户点允许。
3. 返回要登录（login_required）、要验证（challenge_required）或被限流（rate_limited）时就停，照实告诉用户是哪一种，不反复重试，改用原来的办法接着出选题。

**建议用小号**：socai 默认借用户平时的 Chrome 和登录。建议他换成单独的浏览器资料，用小号登录抖音、小红书，跟主号分开。命令是 `socai config set chrome.profile managed`，切回来是 `socai config set chrome.profile existing`。这是改他电脑上的设置，要他同意后再改；登录由他本人操作。

## 常用命令

每次用之前先跑 `socai dy --help` 或 `socai xhs --help`，以本机装的版本为准。

抖音：

- 搜同类博主和作品：`socai dy search "关键词" --num 10 --pretty`
- 看一个账号最近发了什么：`socai dy author "主页链接或作者ID" --num 15 --pretty`
- 读单条视频的详情和热门评论：`socai dy get-videos --video "视频链接或ID" --num-comments 20 --pretty`

小红书：

- 搜笔记：`socai xhs search "关键词" --num-notes 10 --num-comments 8 --pretty`
- 看一个作者最近发了什么：`socai xhs author "作者ID" --num-notes 15 --pretty`

这几样不用 socai：

- 抖音视频里说了什么：它的听写走付费服务，用本技能自带的 [读视频链接](video-links.md) 在本机免费听写。
- 下载视频：不用它的下载选项。
- 视频号：它不支持，请用户发视频文件或截图。

## 用量和底线

- 一次只看要用的：对标两三个，每个最多15条；评论每条最多20条。
- 每次出选题看一轮就够，同一个账号一天不重复读。
- 只看不动：不点赞、不评论、不关注、不私信、不发布。socai 本身有发评论的功能，本技能一律不用，用户要求也不做。
- 平台页面经常变。拿到一半、空结果、超时都照实写进行情速览，不拿猜的数字补。

## 拿回来怎么用

- **行情速览**：每个对标近14天发了几条，数据最好的两三条（标题或第一句、点赞评论收藏转发），讲的什么、开头怎么起的。“为什么火”标成推断。附 socai 返回的链接和读取时间。
- **评论区**：挑出带具体问题的原话（在问什么、在抱怨什么、想看什么），这是最好的选题原料。去掉用户名，记进客户目录的选题素材里。
- 结果文件留在用户电脑的 socai 运行目录里，不搬进技能文件夹；要留存的摘要存进客户目录。

## 跟用户怎么说

不讲命令，只说“我去抖音上看了看你那几个同行最近发了什么”。第一次要他在 Chrome 里点允许、或者登录小号时，一步一步教，从“看 Chrome 右上角弹出的提示”开始。
