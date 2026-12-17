# Prueba la web en Chrome headless: python3 src/check.py index.html
# Hace un examen entero (5 falladas + 25 acertadas) y comprueba explicaciones, mensajes, rachas y corazones.
import sys, re, html, subprocess, tempfile, pathlib

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
PROBE = r'''<script>
const r = [], ok = (c, m) => r.push((c ? 'PASS ' : 'FAIL ') + m);
ok(EXAMS.every(e => e.qs.every(q => q.x && q.x.length > 20)), '240 explicaciones cargadas');
ok($('note-text').textContent.length > 20, 'nota de portada: ' + $('note-text').textContent);
document.querySelector('.exam').click();
let loves = 0, gap = 0, maxGap = 0;
for (let i = 0; i < 30; i++) {
  const it = run.items[run.idx], q = EXAMS[it.e].qs[it.i], wantRight = i >= 5;
  [...document.querySelectorAll('.opt')].find(b => (Number(b.dataset.k) === q.a) === wantRight).click();
  if (i === 0) ok(!$('fb').hidden && $('fb-why').textContent === q.x, 'explicación al fallar: ' + q.x.slice(0, 70) + '…');
  if (i === 7) ok($('fb-love').textContent.startsWith('Tres seguidas'), 'racha de 3: ' + $('fb-love').textContent);
  if ($('fb-love').hidden) maxGap = Math.max(maxGap, ++gap); else { loves++; gap = 0; }
  $('next').click();
}
ok(maxGap <= 3, `mensajes de Gustavo: ${loves} en 30 preguntas, como mucho ${maxGap} seguidas sin mensaje`);
ok(!$('end').hidden && $('end-love').textContent.startsWith('Notable'), 'mensaje final: ' + $('end-love').textContent);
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
