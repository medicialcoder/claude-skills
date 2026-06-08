# github-trending-follow

一个给 AI agent 用的 skill：抓 **GitHub Trending 今日榜**前十真实项目，逐个用中文讲清它做什么、附上链接；看到感兴趣的，还能**对单个项目深挖了解**。

核心原则：用脚本抓真实数据 → 让模型用中文解读 → 抓不到就如实报错，**绝不编造**。

> skill 触发名是 `github-trending`，仓库叫 github-trending-follow。

## 两种能力

| 能力 | 脚本 | 数据来源 |
|---|---|---|
| 抓今日 Trending 前十，逐个一句话解读、附链接 | `fetch_trending.py` | github.com/trending 页面 HTML |
| 对某个感兴趣的项目深挖（描述、README、技术栈、活跃度、适合谁） | `fetch_repo.py` | api.github.com REST |

第二个能力是给第一个兜底的：榜单只给一句话，想真正了解某个项目时，顺着它接着问「详细讲讲第 3 个」或「深入了解 owner/repo」，skill 会去抓这个仓库的元数据和 README，再给一份有依据的中文解读。

## 三种用法

1. **手动触发榜单** —— 直接说「看今天 github trending / 今日热榜」，立刻抓一份当日榜单。
2. **顺手深挖单个项目** —— 在榜单基础上说「深入了解 owner/repo」或给一个 GitHub 链接，拿到这个项目的细节解读。
3. **定时自动追踪** —— 让它每天定点抓一份：
   - **OpenClaw**：用 `openclaw cron`，可配 `--announce` 把榜单推到微信等频道。命令见 [`openclaw/SKILL.md`](./openclaw/SKILL.md)。
   - **Claude Code**：用内置 `CronCreate` 建定时任务。
   - **其他 agent CLI**：skill 本质就是一段 SKILL.md + Python 脚本，任何环境都能用系统级 cron / 任务计划程序定点拉起 agent 来跑它。

> 注意：Claude Code 的定时只在程序开着、空闲时才触发，且 recurring 任务 7 天后过期。想「人不在也能收到」的真后台推送，用 OpenClaw 版或自配系统 cron + 推送渠道。

## 两个版本

每个版本逻辑相同，差别只在怎么定时、往哪推：

- **[`claude-code/`](./claude-code)** —— 放进 Claude Code 的 `.claude/skills/`，用内置 `CronCreate` 定时。通用，不依赖别的环境。
- **[`openclaw/`](./openclaw)** —— 放进 OpenClaw 的 `skills/`，用 `openclaw cron` 定时、`--announce` 推到微信。需要 OpenClaw 环境。

不确定用哪个就用 `claude-code/` 版。

## 安装

**Claude Code 版：**
```bash
cp -r claude-code  你的项目/.claude/skills/github-trending
```
之后说「看今天 trending」即可触发；说「每天 9 点给我 trending」会用 `CronCreate` 建任务。

**OpenClaw 版：**
```bash
cp -r openclaw  ~/.openclaw/skills/github-trending
```
定时与推送命令见 `openclaw/SKILL.md` 的「定时（cron）」一节。

## 运行环境

- Python 3，只用标准库，**无需 pip 装任何包**。
- 需要联网。github.com 在国内通常要先开 VPN/全局代理，否则脚本返回 `FETCH_FAILED`。
- **深挖功能可选配 token**：`fetch_repo.py` 走 api.github.com，未登录每小时只有 60 次（按 IP 算，共享 VPN 出口很快用光）。设环境变量 `GITHUB_TOKEN=<任意 token>` 后升到 5000 次/小时，读公开仓库不需要任何权限范围。

## 示例输出

- [`examples/trending-2026-06-08.md`](./examples/trending-2026-06-08.md) —— 今日榜单长什么样
- [`examples/repo-deepdive-2026-06-08.md`](./examples/repo-deepdive-2026-06-08.md) —— 对单个项目深挖长什么样

## 设计准则

- 只用脚本抓到的真实数据；抓取失败就停下报错，不编造榜单或项目细节。
- 解读不堆术语、不美化、不加「为后续做准备」之类套话。
- 每条都附原始链接（GitHub 仓库地址），方便顺着链接继续深挖。

## License

MIT
