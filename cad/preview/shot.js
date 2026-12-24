const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const [dir, out] = process.argv.slice(2);
const types = { '.js': 'text/javascript', '.json': 'application/json', '.html': 'text/html' };
const server = http.createServer((req, res) => {
  const file = path.join(dir, req.url);
  fs.readFile(file, (error, data) => {
    res.writeHead(error ? 404 : 200, { 'content-type': types[path.extname(file)] || 'text/plain' });
    res.end(error ? '' : data);
  });
}).listen(0, async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 3000, height: 1140 }, deviceScaleFactor: 2 });
  page.on('pageerror', (error) => console.log(error.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/cad/preview/index.html`);
  await page.waitForFunction('document.title === "done"', { timeout: 180000 });
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
  server.close();
});
