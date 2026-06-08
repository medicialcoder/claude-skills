---
name: radiology-watch
description: 自动追踪 RSNA《Radiology》期刊最新文献，逐篇中文解读并存档；用既读 DOI 去重，只推"上次以来的新文章"。期刊一月一刊但每周会上几篇，适合周期性盯。触发词：radiology 文献、放射学期刊更新、Radiology 推送、看 radiology 最新文章、定时盯 radiology。
---

# Radiology 期刊文献追踪推送

追踪 RSNA《**Radiology**》(ISSN 0033-8419) 的最新文献，做中文解读并存档。
《Radiology》一月一刊，但**每周会陆续上线几篇**新文章——本 skill 用「已读 DOI 去重」
帮你只看**上次以来新增的那几篇**。

**数据来自 Crossref API，不是直接爬 pubs.rsna.org。** RSNA 官网有反爬，普通请求被 403；
Crossref 按 ISSN 稳定返回标题/作者/摘要/DOI/日期，无需 key。需联网（国内通常要开 VPN/代理）。

## 三种用法

### A. 立即看最新文献（默认）
当用户说"看 radiology 最新 / 放射学期刊更新了吗 / 这周有什么新文章"时：

1. **抓取**——运行脚本（**必须允许网络访问，不要在无网沙箱里跑**）：
   ```bash
   PYTHONIOENCODING=utf-8 python ".claude/skills/radiology-watch/fetch_radiology.py" --rows 20
   ```
   - 失败提示 `FETCH_FAILED` → 让用户开 VPN 后重试，**不要编造文献**。
   - 输出 JSON：每篇含 `title / authors / doi / url / published / volume / issue / type / abstract / is_new`。
   - `new_count` = 本次相比上次有几篇新文章（`is_new=true` 的）。

2. **逐篇中文解读**——**重点解读 `is_new=true` 的新文章**（旧的可一句带过或省略）。
   每篇基于 `title` + `abstract` 用**一两句中文说清：研究做了什么、主要发现/结论**。
   - `abstract` 为空（多见于社论 editorial、影像之美 image 类）时，只按标题点出主题，**不要瞎编结论**；
     必要时对该篇单独 WebSearch 补一句，别猜。
   - 遵循用户日报准则：不美化、不堆术语、不加"为后续做准备"类套话。

3. **存档**——写入 `radiology-watch/YYYY-MM/YYYY-MM-DD.md`（日期用本地 `date +%F`）。
   当天已存在则覆盖。格式见下方模板。

4. **标记已读**——确认推送/存档无误后，运行一次以记录本批 DOI（下次才能正确算"新"）：
   ```bash
   PYTHONIOENCODING=utf-8 python ".claude/skills/radiology-watch/fetch_radiology.py" --rows 20 --mark-seen >/dev/null
   ```
   已读清单存在 `radiology-watch/seen.json`，**首次运行时所有文章都算新**（属正常）。

5. **会话内展示**——给用户精简列表，**每篇必须附 DOI 链接**（JSON 的 `url`，形如 `https://doi.org/10.1148/...`），
   方便后续追问时直接顺链接读全文。格式：序号 + 标题 + 作者 + 一句解读 + 链接，新文章标 `🆕`（仅此处可用，存档正文不堆 emoji）。

只想看"新增的几篇"时加 `--new-only`，输出会只剩 `is_new=true` 的文章。

### B. 设定定时盯
当用户说"每周/每天定时盯 radiology"时，用 CronCreate 建任务：
- 期刊每周上新，**每周一次足够**（如周一 9 点 → `7 9 * * 1`）；想勤一点可隔天。分钟避开 0/30。
- 任务 prompt 固定为：`运行 radiology-watch skill：抓取 Radiology 最新文献，对新文章中文解读、存档到 radiology-watch/，并 --mark-seen 标记已读。`
- recurring=true, durable=true。
- **如实告知两条限制**：
  1. 定时任务**只在 Claude Code 会话开着且空闲时**才触发——没开就不跑。
  2. recurring 任务 **7 天后自动过期**，需要时重设。
- 用户若要"人不在也能收到"（真后台推到微信/邮件），本 skill 不含该能力，需另配推送渠道（Server酱/SMTP），别假装能推。

### C. 查历史 / 换期刊
- 问"上次/某天的 radiology"→ 直接读 `radiology-watch/` 下对应日期 md。
- 想盯别的 RSNA 期刊（如 RadioGraphics）→ 给脚本传 `--issn <该刊ISSN>`。

## 存档模板

```markdown
# Radiology 文献追踪 · YYYY-MM-DD

> 来源：Crossref（RSNA Radiology, ISSN 0033-8419）｜ 本次 N 篇，新增 M 篇

## 新增文献
### 1. <标题>
作者：<authors>｜ Vol.319 Iss.3 ｜ 类型：journal-article
<一两句中文解读：做了什么、主要发现>
https://doi.org/10.1148/...

### 2. ...

## 其余（非新增，已在过往推送中）
- <标题>  https://doi.org/...
```

## 注意
- 顺序按 Crossref `created` 降序（最近收录在前），即最新上线的排前面，**不要自己重排**。
- 只写脚本抓到的真实数据；抓取失败就停下报错，**绝不编造文献或结论**。
- 摘要里的结论照实转述，别加自己的判断或夸大临床意义。
