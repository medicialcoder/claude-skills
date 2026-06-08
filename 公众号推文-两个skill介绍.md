# 我给 Claude 写了两个小工具：每天自动盯 GitHub 热榜，每周追放射学顶刊新文献

## 为什么做这个

我每天都想知道两件事：GitHub 上今天又冒出什么新项目，放射学顶刊《Radiology》这周上了哪几篇新文章。

手动看很费劲。GitHub Trending 要翻页、英文描述要一个个读懂；《Radiology》一月一刊，但其实每周都会零散上线几篇，官网还反爬，普通请求直接被挡。

所以我给 Claude 写了两个 skill，让它替我抓、替我读、替我存。思路很简单：脚本去抓真实数据，模型逐条用中文讲清楚，抓不到就如实报错，绝不瞎编。

两个工具都已经开源，地址放在文末。

## 工具一：github-trending

每天抓 GitHub Trending 今日榜前十的真实项目，逐个一句话讲清楚它是做什么的、解决什么问题，并附上仓库链接。

数据来自官方 trending 页面，没有官方 API，所以是直接解析页面。排名严格按官网顺序，不自己按 star 重排。

跑出来长这样（节选 6 月 8 日实测）：

> 1. mvanhorn/last30days-skill（+1,111★ today｜累计 31,188｜Python）
> 一个调研 skill，跨 Reddit、X、YouTube、HN、Web 调研任意话题，给出有据可查的综合摘要。
> https://github.com/mvanhorn/last30days-skill
>
> 9. ggml-org/llama.cpp（+158★ today｜累计 115,356｜C++）
> 纯 C/C++ 的 LLM 推理引擎，本地跑 LLaMA 系列及多种开源模型的事实标准。
> https://github.com/ggml-org/llama.cpp

每条都带链接，是有意为之。看到感兴趣的项目，可以直接顺着链接让 Claude 接着爬细节、读 README，不用自己再去搜。

用法也直白。在 Claude Code 里说一句「看今天 trending」就触发；说「每天 9 点给我」，它会建一个定时任务。

## 工具二：radiology-watch

追 RSNA《Radiology》(ISSN 0033-8419) 的最新文献，逐篇中文解读、附 DOI 链接、存档。

它不直接爬官网，而是查 Crossref 这个公开学术数据库，按期刊 ISSN 稳定拿到标题、作者、摘要、DOI 和日期，不需要任何密钥。

关键设计是去重。工具记着一份「已读 DOI」清单，每次只挑出上次以来新增的那几篇重点讲，旧的不再翻出来重推。期刊每周零散上新，这样盯起来正好。

摘要里有结论的，就用一两句把研究做了什么、主要发现说清楚；社论、影像之美这类没摘要的，只点出主题，不替它编结论。

跑出来长这样（节选 6 月 8 日实测）：

> AI-based Histologic Heterogeneity of Microvascular Obstruction at Cardiac MRI for Predicting MACEs（Vol.319(3)）
> 多中心研究用 AI 影像组学自动分割心脏 MRI 上的微血管阻塞并解码其异质性，发现严重微血管损伤的异质性是主要不良心血管事件的独立预测因子，能改善风险分层。
> https://doi.org/10.1148/radiol.252250

工具还附了一个小脚本，能把存档的 Markdown 渲染成公众号可直接粘贴的 HTML，省去手动排版。

## 两个工具共用的一条底线

不编造。

抓得到就用真实数据，抓不到就停下报错，让我开代理重试，绝不拿训练数据冒充今天的新闻或文献。解读也只照原文转述，不堆术语、不夸大、不加「为后续做准备」这类套话。

对要看资讯和文献的人来说，一个会一本正经编内容的工具，比没有还糟。

## 两个版本，按环境选

每个工具都给了两个版本，逻辑一样，差别只在怎么定时、往哪推：

一个是 Claude Code 版，放进 `.claude/skills/` 就能用，靠内置定时，不依赖别的环境，通用。

一个是 OpenClaw 版，配合 OpenClaw 的定时和频道推送，能把结果定点发到微信。需要 OpenClaw 环境。

不确定用哪个，就用 Claude Code 版。

## 一点说明

两个工具都只用 Python 标准库，不用装任何包。但都需要联网，国内通常要先开 VPN 或代理，否则抓不到数据。

定时任务有个限制要讲清楚：它只在程序开着、空闲时才触发，程序没开就不会跑；想做到人不在也能收到推送，要用 OpenClaw 版或自配推送渠道。

## 获取

代码和安装说明都在这里：

https://github.com/medicialcoder/claude-skills

两个工具都是 MIT 协议，随便拿去用、改。
