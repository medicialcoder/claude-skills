#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch github.com/trending (daily) and print the top-N repos as JSON.
No official API exists for Trending, so we scrape the HTML page.
Requires network access (in mainland China, a VPN/proxy is usually needed).

Usage (note: on this host use `python`, the `python3` alias is broken):
    python fetch_trending.py            # global, today, top 10
    python fetch_trending.py --top 15
    python fetch_trending.py --lang python
    python fetch_trending.py --since weekly   # daily(default) | weekly | monthly
"""
import sys, re, html, json, argparse, urllib.request, time

def build_url(lang, since):
    base = "https://github.com/trending"
    if lang:
        base += "/" + urllib.request.quote(lang.lower())
    if since and since != "daily":
        base += "?since=" + since
    return base

def fetch(url, tries=3):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept-Language": "en-US,en;q=0.9",
    }
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa
            last = e
            time.sleep(2)
    raise SystemExit(
        "FETCH_FAILED: 无法访问 github.com/trending。\n"
        "原因可能是网络不通（国内需开启 VPN/全局代理后重试）。\n"
        "底层错误: %s" % last
    )

def parse(raw, top):
    repos = []
    for part in raw.split('<article class="Box-row">')[1:]:
        block = part.split('</article>')[0]
        m = re.search(r'<h2[^>]*>\s*<a[^>]*href="/([^"]+)"', block)
        if not m:
            continue
        full = m.group(1).strip().strip("/")
        if full.startswith(("apps/", "sponsors/", "marketplace/")) or full.count("/") != 1:
            continue
        dm = re.search(r'<p class="col-9[^"]*"[^>]*>(.*?)</p>', block, re.S)
        desc = html.unescape(re.sub(r'<[^>]+>', '', dm.group(1))).strip() if dm else ""
        desc = re.sub(r'\s+', ' ', desc)
        lm = re.search(r'itemprop="programmingLanguage">([^<]+)<', block)
        lang = lm.group(1).strip() if lm else "-"
        sm = re.search(r'/stargazers"[\s\S]*?>\s*([\d,]+)\s*<', block)
        stars = sm.group(1) if sm else "-"
        tm = re.search(r'([\d,]+)\s+stars?\s+today', block)
        today = tm.group(1) if tm else "-"
        repos.append({
            "rank": len(repos) + 1,
            "repo": full,
            "url": "https://github.com/" + full,
            "lang": lang,
            "stars_total": stars,
            "stars_today": today,
            "desc": desc,
        })
        if len(repos) >= top:
            break
    return repos

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--lang", default="")
    ap.add_argument("--since", default="daily", choices=["daily", "weekly", "monthly"])
    args = ap.parse_args()

    url = build_url(args.lang, args.since)
    raw = fetch(url)
    repos = parse(raw, args.top)
    if not repos:
        raise SystemExit("PARSE_EMPTY: 抓到了页面但没解析出项目，GitHub 可能改版了，请反馈。")
    print(json.dumps({"source": url, "count": len(repos), "repos": repos},
                     ensure_ascii=False, indent=2))

if __name__ == "__main__":
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
