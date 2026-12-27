#!/usr/bin/env python3
"""
index.html の「よくあるご質問」から、FAQPage の構造化データを作り直します。

  python3 tools/sync-faq.py

本文の問答を増やしたり、並べ替えたり、文言を直したりしたあとに必ず実行してください。
本文と構造化データが食い違うと、検索側でその構造化データは無効になります。
手で両方を直すとほぼ必ずずれるので、本文だけ直してこれを通す運用にしています。
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
path = ROOT / 'index.html'
s = path.read_text(encoding='utf-8')

items = re.findall(
    r'<details class="p-faq__item js-fade">\s*'
    r'<summary class="p-faq__q">(.*?)</summary>\s*'
    r'<div class="p-faq__a"><p>(.*?)</p></div>\s*'
    r'</details>',
    s, re.S)
if not items:
    raise SystemExit('本文から問答を取り出せませんでした。FAQの書き方が変わっていないか確認してください。')


def plain(t):
    t = re.sub(r'<[^>]+>', '', t)          # 太字などのタグを外す
    t = re.sub(r'\s*\n\s*', '', t.strip())  # 整形用の改行とインデントを詰める
    return html.unescape(t)


qa = [(plain(q), plain(a)) for q, a in items]

data = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    'mainEntity': [
        {'@type': 'Question', 'name': q,
         'acceptedAnswer': {'@type': 'Answer', 'text': a}}
        for q, a in qa
    ],
}

blocks = [m for m in re.finditer(r'<script type="application/ld\+json">\n(.*?)\n</script>', s, re.S)
          if '"FAQPage"' in m.group(1)]
if len(blocks) != 1:
    raise SystemExit(f'FAQPage の構造化データが {len(blocks)} 個見つかりました。1個である必要があります。')

m = blocks[0]
s = (s[:m.start()]
     + '<script type="application/ld+json">\n'
     + json.dumps(data, ensure_ascii=False, indent=2)
     + '\n</script>'
     + s[m.end():])
path.write_text(s, encoding='utf-8')

print(f'FAQPage を本文から作り直しました（{len(qa)}問）')
for i, (q, _) in enumerate(qa, 1):
    print(f'  {i:2d}. {q}')
