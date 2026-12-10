// Checks pages of the local preview (run serve.sh first) at desktop and phone width:
//   node .claude/skills/portfolio-v2/scripts/check.mjs [route …] [--dark] [--out=DIR]
// route: "" or "home", "about", "beyond-ux/graphic-design", … (default: home)
// Reports page errors, failed loads, sideways scroll and the distinct text sizes in use (must be 7 or fewer),
// opens every Beyond UX project, scrolls the page so lazy images load, and saves full-page screenshots
// (desktop and phone) to DIR (default: the system temp folder). Look at them.
import { createRequire } from 'module';
import os from 'os';
import path from 'path';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');

const argv = process.argv.slice(2);
const dark = argv.includes('--dark');
const outArg = argv.find(a => a.startsWith('--out='));
const out = outArg ? outArg.slice(6) : os.tmpdir();
const routes = argv.filter(a => !a.startsWith('--')).map(r => (r === 'home' ? '' : r));
if (!routes.length) routes.push('');
const BASE = 'http://localhost:8766/portfolio-v2/';

const b = await chromium.launch();
let problems = 0;
for (const [label, opts] of [['desktop', { viewport: { width: 1440, height: 900 } }], ['phone', { ...devices['iPhone 13'] }]]) {
  const ctx = await b.newContext({ ...opts, colorScheme: dark ? 'dark' : 'light' });
  const p = await ctx.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push('error: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
  for (const r of routes) {
    errs.length = 0;
    await p.goto(BASE + (r ? '#' + r : ''), { waitUntil: 'load' });
    await p.waitForTimeout(1200);
    await p.evaluate(() => document.querySelectorAll('.proj.closed .proj-toggle').forEach(t => t.click()));
    const H = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < H; y += 700) { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(80); }
    await p.waitForTimeout(800);
    const info = await p.evaluate(() => {
      const sizes = new Set(); const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = walk.nextNode())) {
        const el = n.parentElement; if (!n.nodeValue.trim() || !el || el.closest('pre, script, style, canvas, svg, [hidden], dialog:not([open])')) continue;
        const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        const r = el.getBoundingClientRect(); if (!r.width && !r.height) continue;
        const fs = Math.round(parseFloat(cs.fontSize)); if (fs > 0) sizes.add(fs); // 0 = visually hidden text
      }
      const broken = [...document.querySelectorAll('#app img')].filter(i => i.complete && !i.naturalWidth).map(i => i.getAttribute('src'));
      return { sizes: [...sizes].sort((a, b) => a - b), sideways: document.documentElement.scrollWidth - innerWidth, broken };
    });
    const name = `${label}-${(r || 'home').replace(/\//g, '_')}${dark ? '-dark' : ''}.png`;
    await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, name), fullPage: true });
    const issues = [...errs];
    if (info.sideways > 0) issues.push(`scrolls sideways by ${info.sideways}px`);
    if (info.sizes.length > 7) issues.push(`${info.sizes.length} text sizes (max 7): ${info.sizes.join(', ')}`);
    info.broken.forEach(s => issues.push('image did not load: ' + s));
    problems += issues.length;
    console.log(`${issues.length ? '✗' : '✓'} ${label} ${r || 'home'}  sizes ${info.sizes.join('/')}  → ${path.join(out, name)}`);
    issues.forEach(i => console.log('    ' + i));
  }
  await ctx.close();
}
await b.close();
console.log(problems ? `${problems} problem(s)` : 'all clear');
process.exit(problems ? 1 : 0);
