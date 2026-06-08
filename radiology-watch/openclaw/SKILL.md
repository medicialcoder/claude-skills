---
name: radiology-watch
description: 追踪 RSNA《Radiology》期刊最新文献，中文解读附 DOI 链接、存档，并用已读 DOI 去重——只推上次以来的新文献。期刊一月一刊但每周上几篇，配合 cron 每周一推微信。触发词：radiology 文献、放射学期刊更新、Radiology 推送、看 radiology 最新文章。
homepage: https://pubs.rsna.org/journal/radiology
allowed-tools: ["bash", "exec", "read", "write"]
metadata:
  openclaw:
    emoji: "🩻"
---

# Radiology 期刊文献追踪推送

追踪 RSNA《**Radiology**》(ISSN 0033-8419) 最新文献，中文解读、附 DOI 链接、存档。
**数据来自 Crossref API**（按 ISSN 查），不是直接爬 pubs.rsna.org（官网反爬，普通请求 403）。
《Radiology》一月一刊，但**每周陆续上几篇**——本 skill 用「已读 DOI 去重」，**每次只推上次以来的新文献**。

## 生成本周推送

1. **抓新文献**——用 exec 运行（本机用 `python`，不要用坏掉的 `python3` 别名）：
   ```bash
   python "{baseDir}/scripts/fetch_radiology.py" --rows 25 --new-only --seen-file "{baseDir}/seen.json"
   ```
   - `--new-only`：只输出 `seen.json` 里没有的新文献；`new_count` 为本次新增数。
   - 若输出 `FETCH_FAILED` → 提醒开代理后重试，停止，**绝不编造文献**。
   - 触发时网络须在线（cron 在 Gateway 进程里跑，与本机代理共享网络）。

2. **判断有无新文献**：
   - `new_count = 0`（items 为空）→ 正文只发一句：「本周 Radiology 无新增文献。」**不要翻旧账重推上周的。**
   - 有新文献 → 进入第 3 步。

3. **逐篇中文解读**——每篇基于 `title` + `abstract`，**一两句中文说清：做了什么、主要发现/结论**。
   `abstract` 为空（社论、影像之美、通信类常见）时只按标题点主题，**不编结论**；不堆术语、不美化、不加套话。

4. **必附链接**——每篇带上 JSON 的 `url`（形如 `https://doi.org/10.1148/...`），方便顺链接读全文。

5. **存档**——写入 `{baseDir}/archive/YYYY-MM-DD.md`（主机本地时区）。当天已存在则覆盖。

6. **输出/推送**——精简列表：序号 + 标题 + Vol/Iss + 一句解读 + DOI 链接。
   cron 带 `--announce` 时，这份列表就是发到微信的正文。

7. **标记已读**——推送/存档确认后，跑一次把本批 DOI 记入 seen.json，确保下周不重复：
   ```bash
   python "{baseDir}/scripts/fetch_radiology.py" --rows 25 --mark-seen --seen-file "{baseDir}/seen.json" >/dev/null
   ```

## 输出格式模板

```
🩻 Radiology 文献更新 · YYYY-MM-DD（本周新增 M 篇）

1. <标题>  · Vol.319(3)
   <一句中文解读>
   https://doi.org/10.1148/...

2. ...
```

## 定时（cron）
配合 OpenClaw 内置 cron，每周一 09:07 抓新文献并推微信：
```bash
openclaw cron add --name "Radiology Weekly" --cron "7 9 * * 1" --tz "Asia/Shanghai" \
  --session isolated --announce --channel last --best-effort-deliver \
  --message "用 radiology-watch skill 抓取 Radiology 上次以来的新文献(--new-only)，中文解读附 DOI 链接、存档，输出推送正文；无新增就只说一句无新增；完成后 --mark-seen 标记已读。发回到上次微信对话（文件传输助手或主对话）。"
```

## 注意
- 顺序按 Crossref `created` 降序（最近收录在前），不要自行重排。
- 只用脚本抓到的真实数据；摘要里的结论照实转述，别夸大临床意义。
- `seen.json` 是去重的关键，已从 Claude Code 版迁移种入首批 15 篇，**不要手动删**。
