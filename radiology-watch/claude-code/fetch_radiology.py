#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch the latest articles of RSNA *Radiology* and print them as JSON.

We do NOT scrape pubs.rsna.org directly — it sits behind anti-bot protection
and returns HTTP 403 to plain requests. Instead we query the Crossref REST API
by the journal's ISSN, which exposes every article (title / authors / abstract /
DOI / dates) reliably and without a key.

Crossref is sorted by `created` (date the record was added to Crossref) so the
newest-published articles surface first — this catches the few papers Radiology
drips out each week, even before they are assigned to a printed issue.

Dedup: a seen-DOI file lets the tool flag which articles are NEW since the last
push. Run normally to see new items; pass --mark-seen to record the current
batch as seen after you've pushed it.

Usage:
    python fetch_radiology.py                 # latest 20, flag new ones
    python fetch_radiology.py --rows 30       # fetch more
    python fetch_radiology.py --new-only      # output only unseen articles
    python fetch_radiology.py --mark-seen     # record this batch as seen
    python fetch_radiology.py --issn 1527-1315  # another journal
"""
import sys, re, json, html, argparse, urllib.request, urllib.parse, time, os

# Radiology: print ISSN 0033-8419, online 1527-1315. Either works on Crossref.
DEFAULT_ISSN = "0033-8419"
DEFAULT_SEEN = os.path.join("radiology-watch", "seen.json")


def fetch(url, tries=3):
    headers = {
        # A contact mailto puts us in Crossref's "polite" pool (faster, stabler).
        "User-Agent": "RadiologyWatch/1.0 (mailto:radiology-watch@example.com)",
    }
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa
            last = e
            time.sleep(2)
    raise SystemExit(
        "FETCH_FAILED: 无法访问 Crossref API。\n"
        "原因可能是网络不通（国内通常需开 VPN/代理后重试）。\n"
        "底层错误: %s" % last
    )


def strip_tags(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)        # drop JATS/HTML tags
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    # Crossref abstracts often start with the literal word "Abstract".
    return re.sub(r"^Abstract\s+", "", s)


def authors(item, limit=4):
    names = []
    for a in item.get("author", []) or []:
        fam = a.get("family", "")
        giv = a.get("given", "")
        nm = (giv + " " + fam).strip() or a.get("name", "")
        if nm:
            names.append(nm)
    if not names:
        return "-"
    if len(names) > limit:
        return ", ".join(names[:limit]) + " et al."
    return ", ".join(names)


def pub_date(item):
    for key in ("published", "published-print", "published-online", "created"):
        dp = item.get(key, {}).get("date-parts", [[]])
        if dp and dp[0] and dp[0][0]:
            return "-".join(str(x) for x in dp[0])
    return "-"


def parse(raw, rows):
    data = json.loads(raw)
    out = []
    for it in data.get("message", {}).get("items", []):
        title = (it.get("title") or [""])[0]
        title = strip_tags(title)
        if not title:
            continue
        doi = it.get("DOI", "")
        abs = strip_tags(it.get("abstract", ""))
        if len(abs) > 800:
            abs = abs[:800].rstrip() + "…"
        out.append({
            "title": title,
            "authors": authors(it),
            "doi": doi,
            "url": "https://doi.org/" + doi if doi else it.get("URL", ""),
            "published": pub_date(it),
            "volume": it.get("volume", "-"),
            "issue": it.get("issue", "-"),
            "type": it.get("type", "-"),
            "abstract": abs,
        })
        if len(out) >= rows:
            break
    return out


def load_seen(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def save_seen(path, dois):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sorted(dois), f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=20)
    ap.add_argument("--issn", default=DEFAULT_ISSN)
    ap.add_argument("--seen-file", default=DEFAULT_SEEN)
    ap.add_argument("--new-only", action="store_true",
                    help="只输出 seen 文件里没有的新文献")
    ap.add_argument("--mark-seen", action="store_true",
                    help="把本次抓到的 DOI 写入 seen 文件（推送完成后再调用）")
    args = ap.parse_args()

    params = urllib.parse.urlencode({
        "sort": "created",
        "order": "desc",
        "rows": max(args.rows, 1),
        "select": "DOI,title,author,published,published-print,published-online,"
                  "created,volume,issue,type,abstract,URL",
    })
    url = "https://api.crossref.org/journals/%s/works?%s" % (args.issn, params)

    items = parse(fetch(url), args.rows)
    if not items:
        raise SystemExit("PARSE_EMPTY: Crossref 没返回文献，请检查 ISSN 或反馈。")

    seen = load_seen(args.seen_file)
    for it in items:
        it["is_new"] = it["doi"] not in seen

    if args.new_only:
        items = [it for it in items if it["is_new"]]

    if args.mark_seen:
        seen |= {it["doi"] for it in items if it["doi"]}
        save_seen(args.seen_file, seen)

    print(json.dumps({
        "source": url,
        "journal": "Radiology (RSNA)",
        "issn": args.issn,
        "count": len(items),
        "new_count": sum(1 for it in items if it["is_new"]),
        "items": items,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
