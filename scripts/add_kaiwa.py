"""会話の場面の語をまとめて src/words.ts に足し、scripts/sheets.tsv にシート番号を書き、ChatGPT に渡す文を作る。

使い方: python3 scripts/add_kaiwa.py データ.py はじめのシート番号 ChatGPTに渡す文.txt
  データ.py には次の 2 つを書く（例: scripts/batches/k169.py）
    ROWS = [(品詞 w/a/n, 単語, 意味, 絵文字, せりふ, せりふの意味, 場面), …]
    REDO = {単語: (前回の問題, 新しい場面 or None, 新しいせりふ or None), …}   作り直す語（words.ts にある語）
  作り直す語を先に、そのあと ROWS の順に、6 語ずつシートにする。
  重なった単語や、せりふに単語が入っていない行があると、何も書かずに止まる。
"""
import re, runpy, sys

d = runpy.run_path(sys.argv[1]); ROWS, REDO = d['ROWS'], d.get('REDO', {})
k0, out_path = int(sys.argv[2]), sys.argv[3]
POS = {'w': '動詞', 'a': '形容詞', 'n': '名詞'}
q = lambda t: '"' + t.replace('"', '\\"') + '"' if "'" in t else "'" + t + "'"
p = 'src/words.ts'; s = open(p).read()
have = set(re.findall(r"  (?:scene\()?[wan]\('([a-z]+)'", s))
new = [r[1] for r in ROWS]
assert len(set(new)) == len(new), [w for w in new if new.count(w) > 1]
assert not have & set(new), have & set(new)
assert all(w in have for w in REDO), [w for w in REDO if w not in have]
for r in ROWS:
    assert r[0] in POS and len(r) == 7, r[:2]
    assert r[1][:-1].lower() in r[4].lower(), ('せりふに単語が無い', r[1], r[4])
assert (len(ROWS) + len(REDO)) % 6 == 0, len(ROWS) + len(REDO)

def parse(w):
    m = re.search(r"  (?:scene\()?([wan])\('%s', (.*?)\)\)?,\n" % w, s)
    vals = [a or b for a, b in re.findall(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"", m.group(2))]
    return m, m.group(1), vals

items = []  # (品詞, 単語, 意味, せりふ, 場面, 前回の問題)
for w, (why, new_scene, new_line) in REDO.items():
    m, f, v = parse(w)
    line, scn = new_line or v[2], new_scene or v[4]
    if new_scene or new_line:
        row = '  scene(' + f + '(' + ', '.join(q(t) for t in [w, v[0], v[1], line, v[3], scn]) + ')),\n'
        s = s.replace(m.group(0), row)
    items.append((f, w, v[0], line, scn, why))
for r in ROWS:
    items.append((r[0], r[1], r[2], r[4], r[6], None))

rows = ''.join('  scene(' + r[0] + '(' + ', '.join(q(t) for t in r[1:]) + ')),\n' for r in ROWS)
k1 = k0 + len(items) // 6 - 1
i = s.rindex(']')
s = s[:i] + f'  // ── 会話の場面: シート {k0}〜{k1} ──\n' + rows + s[i:]
open(p, 'w').write(s)

head = open('scripts/kaiwa_head.txt').read().replace('{N}', str(len(items))).replace('{K}', str(k0))
out, tsv = [head], ''
for j in range(len(items) // 6):
    k = k0 + j; six = items[j * 6:j * 6 + 6]
    out.append(f'■ シート {k}(ファイル名: sheet-{k})')
    for n, (f, w, mean, line, scn, why) in enumerate(six):
        out.append(f"{n + 1}({['左上', '中上', '右上', '左下', '中下', '右下'][n]}){w}|{POS[f]}|{mean}\n   せりふ: {line}\n   場面: {scn}"
                   + (f'\n   前回の問題: {why}' if why else ''))
    out.append('')
    tsv += f"{k}\t{' '.join(it[1] for it in six)}\n"
open('scripts/sheets.tsv', 'a').write(tsv)
open(out_path, 'w').write('\n'.join(out).replace('（', '(').replace('）', ')'))
print(f'シート {k0}〜{k1}、{len(items)} 語（作り直し {len(REDO)}）')
