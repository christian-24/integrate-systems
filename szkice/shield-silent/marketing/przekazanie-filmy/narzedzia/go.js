// Render klatek: NODE_PATH=/home/agent/narzedzia/mcp/node_modules node go.js [od] [do] [krok]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const dir = __dirname, out = dir + '/' + (process.env.OUT || 'out');
  fs.mkdirSync(out, { recursive: true });
  const meta = JSON.parse(fs.readFileSync(dir + '/shots.json'));
  const br = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  pg.on('console', (m) => console.log('page:', m.text()));
  pg.on('pageerror', (e) => console.log('ERR', e.message));
  await pg.goto('file://' + dir + '/' + (process.env.PAGE || 'render.html'));
  const info = await pg.evaluate((m) => window.init(m), meta);
  const a = +(process.argv[2] || 0), b = +(process.argv[3] || info.frames), st = +(process.argv[4] || 1);
  console.log('klatek', info.frames, 'czas', info.END.toFixed(2));
  const t0 = Date.now();
  for (let i = a; i < b; i += st) {
    await pg.evaluate((i) => window.render(i), i);
    await pg.screenshot({ path: out + '/' + String(i).padStart(5, '0') + '.jpg', type: 'jpeg', quality: +(process.env.Q || 93) });
    if (i % 60 === 0) console.log(i, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  await br.close();
})();
