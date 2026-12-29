"""会話の場面の語の「せりふ」だけを変える（絵はそのまま）。

使い方: python3 scripts/kaiwa_fix.py 直し.py
  直し.py には NEW = {'単語': ('新しいせりふ（英語）', '新しいせりふの意味（日本語）'), ...} を書く。
  せりふには、その語（最後の 1 文字をのぞいた形）が入っていること。
"""
import re, runpy, sys

NEW = runpy.run_path(sys.argv[1])['NEW']
p = 'src/words.ts'
s = open(p).read()
q = lambda t: '"' + t.replace('"', '\\"') + '"' if "'" in t else "'" + t + "'"
for w, (en, ja) in NEW.items():
    m = re.search(r"  scene\(([wan])\('%s', (.*?)\)\),\n" % w, s)
    assert m, f'{w} が見つからない'
    v = [a or b for a, b in re.findall(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"", m.group(2))]
    v = [x.replace('\\"', '"').replace("\\'", "'") for x in v]
    assert len(v) == 6 and v[5].startswith('/img/'), f'{w}: 絵がまだない'
    assert w[:-1] in en.lower(), f'{w}: せりふに語が入っていない'
    v[2], v[3] = en, ja
    s = s.replace(m.group(0), '  scene(' + m.group(1) + '(' + ', '.join(q(t) for t in [w] + v) + ')),\n')
open(p, 'w').write(s)
print(len(NEW), '語のせりふを変えた')
