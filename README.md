# claude-skills

两个自用的信息追踪 skill，给 [Claude Code](https://docs.claude.com/claude-code) 和 [OpenClaw](https://github.com/openclaw) 用。
都是同一套思路：**用脚本抓真实数据 → 让模型逐条用中文解读 → 存档**，抓不到就如实报错，绝不编造。

| skill | 干什么 | 数据来源 |
|---|---|---|
| [`github-trending`](./github-trending) | 抓 GitHub Trending 今日榜前十，逐个一句话讲清它做什么、附链接 | 官方 trending 页面 HTML |
| [`radiology-watch`](./radiology-watch) | 追 RSNA《Radiology》新文献，按已读 DOI 去重，只看上次以来新增的几篇 | Crossref API（按 ISSN 查） |

每个 skill 都给了两个版本，逻辑相同，差别只在「怎么定时、往哪推」：

- **`claude-code/`** —— 放进 Claude Code 的 `.claude/skills/`，用内置 `CronCreate` 定时。通用，不依赖别的环境。
- **`openclaw/`** —— 放进 OpenClaw 的 `skills/`，用 `openclaw cron` 定时、`--announce` 把结果推到微信等频道。需要 OpenClaw 环境。

不确定用哪个就用 `claude-code/` 版。

## 安装（Claude Code 版）

把对应目录拷进项目或用户级 skills 目录即可：

```bash
# 项目级（只在当前项目生效）
cp -r github-trending/claude-code  你的项目/.claude/skills/github-trending
cp -r radiology-watch/claude-code  你的项目/.claude/skills/radiology-watch
```

之后在 Claude Code 里直接说「看今天 github trending」或「radiology 有什么新文章」就会触发。
想定时就说「每天 9 点给我 trending」，它会用 `CronCreate` 建任务。

> 定时任务**只在 Claude Code 会话开着且空闲时**才触发，且 recurring 任务 7 天后过期，需要时重设。
> 想做到「人不在也能收到」的真后台推送，用 `openclaw/` 版，或自配 Server酱 / SMTP 渠道。

## 安装（OpenClaw 版）

把 `openclaw/` 目录拷进 OpenClaw 的 skills 目录，名字保持 `github-trending` / `radiology-watch`：

```bash
cp -r github-trending/openclaw  ~/.openclaw/skills/github-trending
cp -r radiology-watch/openclaw  ~/.openclaw/skills/radiology-watch
```

定时与推送命令见各 skill 的 `SKILL.md` 里「定时（cron）」一节。

## 运行环境

- Python 3，只用标准库，**无需 pip 装任何包**。
- 需要联网。两个数据源（github.com、Crossref）在国内通常要先开 VPN/代理，否则脚本返回 `FETCH_FAILED`。
- `radiology-watch/openclaw/seen.json` 是去重用的已读清单，仓库里给的是空的 `[]`，首次运行时所有文章都算新，属正常。

## 示例输出

各 skill 的 `examples/` 下放了一份真实跑出来的存档，直接打开看效果。

## 设计准则

- 只用脚本抓到的真实数据；抓取失败就停下报错，不编造榜单或文献。
- 解读不堆术语、不美化、不加「为后续做准备」之类套话。
- 每条都附原始链接（GitHub 仓库地址 / DOI），方便顺着链接读细节。

## License

MIT
