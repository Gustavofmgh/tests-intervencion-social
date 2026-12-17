import sys, json, re
S = sys.argv[1]
data = json.load(open(f'{S}/data.json'))
for n, ex in enumerate(data, 1):
    xs = json.load(open(f'{S}/expl/expl{n}.json'))
    assert len(xs) == 30, n
    for q, x in zip(ex['qs'], xs):
        assert x.strip() and not re.search(r'\b[abc]\)|(primera|segunda|tercera) opción', x), (n, x)
        q['x'] = x.strip()
html = open(f'{S}/template.html').read().replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
html = html.replace('<style>\n', '<style>\n[hidden]{display:none!important}\nbody{margin:0}\n', 1)
head, body = html.split('<main>', 1)
open(sys.argv[2], 'w').write('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
    + head + '</head>\n<body>\n<main>' + body + '</body>\n</html>\n')
print('ok', sum(len(e['qs']) for e in data))
