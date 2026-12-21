#!/usr/bin/env python3
"""
エックスサーバーへアップロードする一式を作ります。

  python3 tools/build-xserver.py

出力先：dist-xserver/
  index.html   … フォームの送信先を form.php に設定したもの
  assets/      … CSS・JS・画像
  form.php     … フォームを受け取ってメールを送るプログラム
  .htaccess    … http を https へ転送する設定
  robots.txt   … 検索エンジン向けの巡回設定
  sitemap.xml  … 検索エンジンへページの所在を知らせるファイル

この中身を、エックスサーバーの public_html に丸ごと置いてください。
"""
import datetime
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist-xserver'

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()

# index.html … フォームの送信先を form.php に向ける
html = (ROOT / 'index.html').read_text(encoding='utf-8')
before = html
html = html.replace('action="#" method="post"', 'action="form.php" method="post"')
if html == before:
    raise SystemExit('index.html の form の action を書き換えられませんでした。構造が変わっていないか確認してください。')

# 確認用の noindex は本番では外す
html = re.sub(r'<!-- =+\s*\n\s*▼▼▼[^\n]*\n(?:[^\n]*\n)*?\s*=+ -->\n', '', html)
html = html.replace('<meta name="robots" content="noindex, nofollow">\n', '')
html = html.replace('<!-- ▲▲▲ 本番公開前に、上の1行を削除 ▲▲▲ -->\n', '')

(OUT / 'index.html').write_text(html, encoding='utf-8')
shutil.copytree(ROOT / 'assets', OUT / 'assets')
shutil.copy(ROOT / 'server' / 'form.php', OUT / 'form.php')
shutil.copy(ROOT / 'server' / '.htaccess', OUT / '.htaccess')
shutil.copy(ROOT / 'server' / 'robots.txt', OUT / 'robots.txt')

# sitemap.xml は更新日を入れるので、ここで組み立てる
today = datetime.date.today().isoformat()
(OUT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    '  <url>\n'
    '    <loc>https://tsumugi-lp.net/</loc>\n'
    f'    <lastmod>{today}</lastmod>\n'
    '    <changefreq>monthly</changefreq>\n'
    '    <priority>1.0</priority>\n'
    '  </url>\n'
    '</urlset>\n',
    encoding='utf-8',
)

total = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file())
count = sum(1 for f in OUT.rglob('*') if f.is_file())
print(f'生成しました: {OUT}')
print(f'  {count} ファイル / 合計 {total / 1024:.0f} KB')
print('  noindex を削除し、フォームの送信先を form.php に設定しました。')
print(f'  robots.txt と sitemap.xml（更新日 {today}）を出力しました。')
