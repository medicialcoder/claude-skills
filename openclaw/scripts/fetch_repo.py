#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch rich detail for ONE GitHub repo via the public REST API (no key needed),
so the model can write an informed Chinese deep-dive instead of guessing.

Pairs with fetch_trending.py: the trending list gives you owner/repo + a link;
when you want to actually understand one project, pass it here.

We hit api.github.com (reachable even when github.com HTML is flaky). Each call
makes up to 3 requests (metadata + README + latest release).

Rate limit: unauthenticated is only 60 requests/hour PER IP — on a shared VPN
exit node that runs out fast and you get `HTTP 403 rate limit exceeded`. Set a
GITHUB_TOKEN (or GH_TOKEN) env var with any classic/fine-grained token and the
limit jumps to 5000/hour. No scope is needed for reading public repos.

Usage:
    python fetch_repo.py owner/repo
    python fetch_repo.py https://github.com/owner/repo
    python fetch_repo.py owner/repo --readme-chars 8000
    GITHUB_TOKEN=ghp_xxx python fetch_repo.py owner/repo   # avoid rate limits
"""
import os, sys, re, json, argparse, urllib.request, urllib.error, time

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""


def gh_get(path, accept="application/vnd.github+json", tries=3):
    """Return (text, status). status 404 -> (None, 404). Hard-fail otherwise."""
    url = API + path
    headers = {
        "User-Agent": "github-trending-follow/1.0",
        "Accept": accept,
    }
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace"), r.status
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, 404
            last = e
            time.sleep(2)
        except Exception as e:  # noqa
            last = e
            time.sleep(2)
    raise SystemExit(
        "FETCH_FAILED: 无法访问 api.github.com。\n"
        "原因可能是网络不通（国内通常需开 VPN/代理后重试），或触发了限流。\n"
        "未登录每小时仅 60 次（按 IP，共享 VPN 出口很快用光）；\n"
        "设 GITHUB_TOKEN 环境变量后升到 5000 次/小时。\n"
        "底层错误: %s" % last
    )


def normalize(arg):
    """Accept owner/repo or any github.com/owner/repo URL; return 'owner/repo'."""
    arg = arg.strip()
    m = re.search(r"github\.com/([^/\s]+/[^/\s#?]+)", arg)
    full = m.group(1) if m else arg
    full = full.strip("/")
    if full.endswith(".git"):
        full = full[:-4]
    if full.count("/") != 1 or not all(full.split("/")):
        raise SystemExit("BAD_ARG: 需要 owner/repo 或 GitHub 链接，收到: %s" % arg)
    return full


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", help="owner/repo 或 https://github.com/owner/repo")
    ap.add_argument("--readme-chars", type=int, default=6000,
                    help="README 截断长度，默认 6000 字符")
    args = ap.parse_args()
    full = normalize(args.repo)

    raw, status = gh_get("/repos/" + full)
    if status == 404 or raw is None:
        raise SystemExit("NOT_FOUND: 仓库不存在或为私有: %s" % full)
    meta = json.loads(raw)

    # README as raw markdown text.
    readme_text = ""
    rd, _ = gh_get("/repos/%s/readme" % full, accept="application/vnd.github.raw")
    if rd:
        readme_text = rd
        if len(readme_text) > args.readme_chars:
            readme_text = readme_text[:args.readme_chars].rstrip() + "\n…（README 已截断）"

    # Latest release, if any.
    rel = None
    rraw, rst = gh_get("/repos/%s/releases/latest" % full)
    if rraw and rst != 404:
        rj = json.loads(rraw)
        rel = {
            "tag": rj.get("tag_name"),
            "name": rj.get("name"),
            "published": rj.get("published_at"),
        }

    out = {
        "repo": meta.get("full_name"),
        "url": meta.get("html_url"),
        "description": meta.get("description") or "",
        "homepage": meta.get("homepage") or "",
        "language": meta.get("language") or "-",
        "stars": meta.get("stargazers_count"),
        "forks": meta.get("forks_count"),
        "open_issues": meta.get("open_issues_count"),
        "topics": meta.get("topics", []),
        "license": (meta.get("license") or {}).get("spdx_id") or "-",
        "created_at": meta.get("created_at"),
        "pushed_at": meta.get("pushed_at"),
        "archived": meta.get("archived", False),
        "latest_release": rel,
        "readme": readme_text,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
