---
name: github-trending
description: 抓取 github.com/trending 今日榜单前十真实项目，逐个用中文解读其作用，并存档到本地。支持按用户设定的时间定时生成。触发词：github trending、今日趋势、GitHub 热榜、trending 榜单、看看今天 github 火什么、设定定时 trending。
---

# GitHub Trending 每日追踪

抓取 **github.com/trending 今日榜（daily）** 真实前十项目，做中文解读并存档。
数据来自官方 trending 页面 HTML（无官方 API），**需联网，国内通常要开 VPN/全局代理**。

## 四种用法

### A. 立即生成今日 trending（默认）
当用户说"看今天 trending / github 热榜 / 今日趋势"时：

1. **抓取数据**——运行脚本（需联网，**必须允许网络访问，不要在无网沙箱里跑**）：
   ```bash
   PYTHONIOENCODING=utf-8 python ".claude/skills/github-trending/fetch_trending.py" --top 10
   ```
   - 失败且提示 `FETCH_FAILED` → 告诉用户开 VPN 后重试，不要编造数据。
   - 可选参数：`--top N` 改数量；`--since weekly|monthly` 改周期；`--lang python` 按语言过滤。

2. **逐个解读**——脚本输出 JSON（含 repo、url、语言、累计 star、今日 star、英文 desc）。
   对每个项目，**基于 desc 用一句中文说清"它是做什么的、解决什么问题"**。
   - desc 为空或太含糊时，可对该项目单独用 WebSearch 查一句话补充，不要瞎猜。
   - 不要美化、不要堆术语、不要加"为后续做准备"这类套话（参照用户日报准则）。

3. **存档**——写入 `github-trending/YYYY-MM/YYYY-MM-DD.md`（日期用本地时区 `date +%F`）。
   若当天文件已存在则覆盖。格式见下方模板。

4. **会话内展示**——给用户一份精简榜单，**每个项目必须附上其 GitHub 链接（用 JSON 里的 `url` 字段）**，方便后续追问时直接从链接爬取项目细节。格式：名次 + 项目名(链接) + 今日star + 一句话解读。

### B. 深入了解某个感兴趣的项目
榜单只给一句话。当用户接着说"详细讲讲第 3 个 / 深入了解 owner/repo / 这个项目细节"时：

1. **抓详情**——owner/repo 或完整 GitHub 链接都行：
   ```bash
   PYTHONIOENCODING=utf-8 python ".claude/skills/github-trending/fetch_repo.py" owner/repo
   ```
   - 走 api.github.com，比 trending 页稳。输出 JSON：描述、主页、语言、star/fork、open issues、topics、license、创建/最近 push 时间、最新 release、README 正文（截断）。
   - `FETCH_FAILED` 多半是限流：未登录每小时仅 60 次（共享 VPN 出口很快用光）。设环境变量 `GITHUB_TOKEN=<任意 token>` 升到 5000 次/小时再重试。`NOT_FOUND` → 仓库名写错或为私有。

2. **写解读**——基于抓到的 description + README + 元数据，用中文说清：
   - 它解决什么问题、核心功能是什么；
   - 怎么用（安装/依赖/快速上手，README 里有就讲，没有别编）；
   - 技术栈与定位（语言、是否有 release、license）；
   - 活跃度与成熟度（star 量级、最近 push 距今多久、是否 archived、open issues 多少）；
   - 适合谁、什么场景值得用。
   全部基于抓到的内容，README 没写的不要脑补；仍嫌不够可对该项目单独 WebSearch 补一句。

3. 解读末尾附上 `url`（和 `homepage` 若有），方便继续追问。

### C. 设定定时
当用户说"每天 X 点给我 trending / 定时追踪"时，用 CronCreate 建任务：
- cron 表达式用**本地时间**，分钟尽量避开 0/30（如 9:00 → `3 9 * * *`）。
- 任务 prompt 固定为：`运行 github-trending skill：抓取今日 GitHub Trending 前十，中文解读并存档到 github-trending/。`
- recurring=true, durable=true（让它跨会话存活）。
- **必须如实告知用户两条限制**：
  1. 定时任务**只在 Claude Code 会话开着且空闲时**才会触发——Claude 没开就不会跑。
  2. recurring 任务 **7 天后自动过期**，需要时重新设定。
- 如果用户要"人不在也能收到"（真·后台推送到微信/邮件），当前 skill 不含该能力；告诉他这需要额外配置推送渠道（如 Server酱/SMTP），可另行扩展，别假装能推送。

### D. 查历史
用户问"上次/某天 trending"时，直接读 `github-trending/` 下对应日期的 md 文件。

## 存档模板

```markdown
# GitHub Trending · YYYY-MM-DD（今日榜 daily）

> 来源：https://github.com/trending ｜ 共 N 项

## 1. owner/repo  ·  今日 +X,XXX star（累计 XX,XXX）· 语言
<一句中文解读：它是做什么的>
https://github.com/owner/repo

## 2. ...
```

## 注意
- 排名严格按页面顺序（即官方 trending 排序），不要自己按 star 重排。
- 只写脚本抓到的真实数据；抓取失败就停下报错，绝不编造榜单。
