# Колдонуу: python add.py YYYY-MM-DD new.json  -> daily.js жаңыртылат
# new.json: 5 объект {ky, ru, options:[{ky,ru}x3], correctIndex, expKy, expRu, clause}
import sys, json, re, pathlib
here = pathlib.Path(__file__).parent
p = here/'daily.js'; PRE = 'const DAILY = '
days = json.loads(p.read_text(encoding='utf-8')[len(PRE):].rstrip().rstrip(';')) if p.exists() else []
date, new = sys.argv[1], json.loads(pathlib.Path(sys.argv[2]).read_text(encoding='utf-8'))
norm = lambda t: re.sub(r'\W', '', t.lower())
seen = {norm(q['ky']) for d in days for q in d['questions']}
seen |= {norm(t) for t in re.findall(r'\bky: "((?:[^"\\]|\\.)*)",\s*ru:', (here/'index.html').read_text(encoding='utf-8'))}
assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', date), 'дата'
assert date not in [d['date'] for d in days], 'бул күн бар'
assert len(new) == 5, '5 суроо керек'
for q in new:
    assert all(q.get(k) for k in ('ky','ru','expKy','expRu','clause')), 'бош талаа'
    assert len(q['options']) == 3 and all(o['ky'] and o['ru'] for o in q['options']), '3 вариант'
    for t in [q['ky'], q['expKy']] + [o['ky'] for o in q['options']]:
        assert not re.search(r'\((?![^)]*\d)[^)]*\)', t), 'кыргызча текстте кашаа ичинде орусча сөз болбосун: ' + t
    assert q['correctIndex'] in (0,1,2), 'correctIndex'
    assert norm(q['ky']) not in seen, 'кайталанган суроо: ' + q['ky']
    seen.add(norm(q['ky']))
days.append({'date': date, 'questions': new})
p.write_text(PRE + json.dumps(days, ensure_ascii=False, indent=1) + ';\n', encoding='utf-8')
print('кошулду', date, 'жалпы күн:', len(days))
