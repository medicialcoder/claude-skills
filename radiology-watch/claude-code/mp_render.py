#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把文献存档 Markdown 渲染成「公众号可直接粘贴」的 HTML（纯 stdlib）。

用法:
    python mp_render.py 输入.md 输出.html

公众号粘贴流程：浏览器打开输出的 .html → 全选(Ctrl+A) → 复制(Ctrl+C)
→ 公众号后台图文编辑器里粘贴(Ctrl+V)。标题/加粗/链接/分段会带格式过去。

只处理我们存档用到的 Markdown 子集：# / ## / ### 标题、`N.` 编号条目、
**加粗**、独立成行的 URL、普通段落。样式走内联，移动端阅读友好。
"""
import sys, os, re, html


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # 行内出现的 URL 也转链接
    s = re.sub(r"(?<!\")(https?://[^\s<]+)",
               r'<a href="\1" style="color:#576b95;word-break:break-all;">\1</a>', s)
    return s


def render(md):
    body = []
    for raw in md.splitlines():
        line = raw.strip()
        if not line:
            continue
        # 纯 URL 行 → 链接
        if re.fullmatch(r"https?://\S+", line):
            body.append(
                '<p style="margin:4px 0 18px;font-size:14px;">'
                '<a href="%s" style="color:#576b95;word-break:break-all;">%s</a></p>'
                % (line, line))
            continue
        if line.startswith("# "):
            body.append('<h1 style="font-size:21px;font-weight:700;line-height:1.5;'
                        'margin:8px 0 18px;color:#222;">%s</h1>' % inline(line[2:]))
        elif line.startswith("## "):
            body.append('<h2 style="font-size:18px;font-weight:700;line-height:1.5;'
                        'margin:26px 0 12px;padding-left:9px;border-left:4px solid #576b95;'
                        'color:#222;">%s</h2>' % inline(line[3:]))
        elif line.startswith("### "):
            body.append('<p style="font-size:16px;font-weight:700;line-height:1.7;'
                        'margin:18px 0 4px;color:#222;">%s</p>' % inline(line[4:]))
        elif re.match(r"^\d+\.\s", line):
            # 编号条目当作小标题（加粗）
            body.append('<p style="font-size:16px;font-weight:700;line-height:1.7;'
                        'margin:18px 0 4px;color:#222;">%s</p>' % inline(line))
        else:
            body.append('<p style="font-size:16px;line-height:1.75;margin:4px 0;'
                        'color:#3f3f3f;">%s</p>' % inline(line))
    return "\n".join(body)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("用法: python mp_render.py 输入.md 输出.html")
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, "r", encoding="utf-8") as f:
        md = f.read()
    inner = render(md)
    page = (
        '<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"></head>'
        '<body style="margin:0;background:#f5f5f5;">'
        '<section style="max-width:677px;margin:0 auto;padding:20px 16px;'
        'background:#fff;font-family:-apple-system,\'PingFang SC\',\'Microsoft YaHei\',sans-serif;">'
        + inner +
        '<p style="margin-top:28px;font-size:13px;color:#b2b2b2;text-align:center;">'
        '数据来源：RSNA Radiology / Crossref</p>'
        '</section></body></html>'
    )
    with open(dst, "w", encoding="utf-8") as f:
        f.write(page)
    print("已生成:", dst)


if __name__ == "__main__":
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
