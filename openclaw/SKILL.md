---
name: github-trending
description: 抓取 github.com/trending 今日榜单前十真实项目，逐个用中文解读其作用并附上链接，存档到本地，可由 cron 每日定时推送。触发词：github trending、今日趋势、GitHub 热榜、trending 榜单、看看今天 github 火什么。
homepage: https://github.com/trending
allowed-tools: ["bash", "exec", "read", "write"]
metadata:
  openclaw:
    emoji: "🔥"
---

# GitHub Trending 每日追踪

抓取 **github.com/trending 今日榜（daily）** 真实前十项目，做中文解读、附链接、存档。
数据来自官方 trending 页面 HTML（无官方 API）。**需联网，国内须先开 VPN/全局代理**，
否则脚本会返回 `FETCH_FAILED`——此时如实报错，**绝不编造榜单**。

## 生成今日 trending

1. **抓取**——用 exec 运行（本机用 `python`，不要用坏掉的 `python3` 别名）：
   ```bash
   python "{baseDir}/scripts/fetch_trending.py" --top 10
   ```
   可选参数：`--top N` 改数量；`--since weekly|monthly` 改周期；`--lang python` 按语言过滤。
   若输出含 `FETCH_FAILED` → 提醒用户开代理后重试，停止，不要瞎编。

2. **解读**——脚本输出 JSON（含 `repo`/`url`/`lang`/`stars_total`/`stars_today`/`desc`）。
   对每个项目，**基于 `desc` 用一句中文说清"它做什么、解决什么问题"**。
   desc 为空或含糊时可对该项目单独 WebSearch 补一句，不要瞎猜。
   不堆术语、不美化、不加"为后续做准备"之类套话。

3. **必附链接**——每个项目都要带上 JSON 里的 `url`，方便用户追问时直接从链接爬取细节。

4. **存档**——写入 `{baseDir}/archive/YYYY-MM-DD.md`（日期用主机本地时区）。当天已存在则覆盖。

5. **输出/推送**——给一份精简榜单：名次 + 项目名 + 链接 + 今日star + 一句话解读。
   若本次是 cron 触发且带 `--announce`，这份榜单就是要发到频道（如微信）的正文。

## 输出格式模板

```
🔥 GitHub Trending · YYYY-MM-DD（今日榜）

1. owner/repo  (+X,XXX★ today｜累计 XX,XXX｜语言)
   <一句中文解读>
   https://github.com/owner/repo

2. ...
```

## 深入了解某个项目

榜单只给一句话。当用户说"详细讲讲第 3 个 / 深入了解 owner/repo / 这项目细节"时，进一步抓单个仓库：

1. **抓详情**——owner/repo 或完整 GitHub 链接都行：
   ```bash
   python "{baseDir}/scripts/fetch_repo.py" owner/repo
   ```
   - 走 api.github.com，比 trending 页稳。输出 JSON：描述、主页、语言、star/fork、open issues、topics、license、创建/最近 push 时间、最新 release、README 正文（截断）。
   - `FETCH_FAILED` 多半是限流：未登录每小时仅 60 次（共享代理出口很快用光）。设环境变量 `GITHUB_TOKEN=<任意 token>` 升到 5000 次/小时再重试。`NOT_FOUND` → 仓库名错或私有。

2. **写解读**——基于抓到的 description + README + 元数据，用中文说清：解决什么问题、核心功能、怎么用（README 有就讲，没有别编）、技术栈与定位、活跃度（star 量级 / 最近 push 距今多久 / 是否 archived / open issues）、适合谁。README 没写的不要脑补，仍嫌不够可对该项目单独 WebSearch 补一句。

3. 末尾附 `url`（和 `homepage` 若有），方便继续追问。

## 定时（cron）
本 skill 配合 OpenClaw 内置 cron 使用，示例（每天 09:03 抓取并发到频道）：
```bash
openclaw cron add --name "GitHub Trending" --cron "3 9 * * *" --tz "Asia/Shanghai" \
  --session isolated --announce \
  --message "用 github-trending skill 抓取今日 GitHub Trending 前十，中文解读并附链接，输出榜单。"
```
注意：cron 在 Gateway 进程里触发，与本机代理共享网络——**触发时刻代理须在线**，否则抓取失败。

## 注意
- 排名严格按页面顺序（官方 trending 排序），不要自行按 star 重排。
- 只用脚本抓到的真实数据。
