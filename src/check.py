# Prueba la web en Chrome headless: python3 src/check.py index.html
# Hace un examen entero (5 falladas + 25 acertadas) y comprueba explicaciones, mensajes, rachas y corazones.
import sys, re, html, subprocess, tempfile, pathlib

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
PROBE = r'''<script>
const r = [], ok = (c, m) => r.push((c ? 'PASS ' : 'FAIL ') + m);
ok(EXAMS.every(e => e.qs.every(q => q.x && q.x.length > 20)), '240 explicaciones cargadas');
ok($('note-text').textContent.length > 20, 'nota de portada: ' + $('note-text').textContent);
document.querySelector('.exam').click();
let loves = 0, mid = 0, gap = 0, maxGap = 0, intact = true, sample = '';
for (let i = 0; i < 30; i++) {
  const it = run.items[run.idx], q = EXAMS[it.e].qs[it.i], wantRight = i >= 5;
  [...document.querySelectorAll('.opt')].find(b => (Number(b.dataset.k) === q.a) === wantRight).click();
  const why = $('fb-why'), span = why.querySelector('.love-inline');
  const plain = (span ? why.textContent.replace(span.textContent, ' ') : why.textContent).replace(/\s+/g, ' ').trim();
  if ($('fb').hidden || plain !== q.x.replace(/\s+/g, ' ')) intact = false;
  if (i === 7) ok(span && span.textContent.startsWith('Tres seguidas'), 'racha de 3: ' + why.textContent);
  if (!span) maxGap = Math.max(maxGap, ++gap);
  else { loves++; gap = 0; if (span.previousSibling.textContent.trim() && span.nextSibling.textContent.trim()) { mid++; sample ||= why.textContent; } }
  $('next').click();
}
ok(intact, 'la explicación sale completa en las 30, con o sin mensaje dentro');
ok(maxGap <= 3, `mensajes de Gustavo: ${loves} en 30 preguntas, como mucho ${maxGap} seguidas sin mensaje`);
ok(mid >= loves - 1, `mensajes metidos en mitad de la explicación: ${mid} de ${loves}`);
r.push('     ejemplo → ' + sample);
ok(!$('end').hidden && $('end-detail').querySelector('.love-inline'), 'resultado con mensaje dentro: ' + $('end-detail').textContent);
ok(document.querySelectorAll('.burst').length === 6, 'lluvias de corazones: ' + document.querySelectorAll('.burst').length + ' (rachas 3, 5, 10, 15, 20 y final)');
ok(JSON.parse(localStorage.getItem('isc-falladas')).length === 5 && JSON.parse(localStorage.getItem('isc-mejor'))[0] > 8, 'falladas y mejor nota guardadas en el navegador');
ok([...$('wrong-list').querySelectorAll('.why')].filter(p => p.textContent).length === 5, 'explicaciones en la lista de falladas');
const p = document.createElement('pre'); p.id = 'RESULT'; p.textContent = r.join('\n'); document.body.append(p);
</script>'''

page = pathlib.Path(sys.argv[1]).read_text()
with tempfile.TemporaryDirectory() as d:
    probe = pathlib.Path(d, 'probe.html')
    probe.write_text(page.replace('</body>', PROBE + '</body>'))
    out = subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={d}/prof', '--dump-dom', probe.as_uri()],
                         capture_output=True, text=True, timeout=90).stdout
m = re.search(r'<pre id="RESULT">(.*?)</pre>', out, re.S)
res = html.unescape(m.group(1)) if m else 'FAIL la página no terminó la prueba (¿error de JavaScript?)'
print(res)
sys.exit('FAIL' in res)
