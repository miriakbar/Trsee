/**
 * Capture Trsee prototype screenshots for docs/trsee-product-journey.html
 * Run from repo root: node scripts/product-journey/capture.mjs
 * Requires: npm install in scripts/product-journey, http servers on 8081 (web) and 8082 (phone)
 */
import puppeteer from 'puppeteer';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '../..');
const OUT = path.join(ROOT, 'docs/product-journey/images');
const WEB = 'http://127.0.0.1:8081/';
const PHONE = 'http://127.0.0.1:8082/';

fs.mkdirSync(OUT, { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function shot(page, name) {
  const p = path.join(OUT, name);
  await page.screenshot({ path: p, type: 'png' });
  console.log('wrote', name);
}

async function captureWeb(browser) {
  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 2 });

  await page.goto(WEB, { waitUntil: 'networkidle0', timeout: 60000 });
  await shot(page, 'web-01-sign-in.png');

  await page.evaluate(() => {
    try {
      localStorage.setItem('trsee-web-tour', '1');
    } catch (_) {}
  });

  await page.click('#siGo');
  await page.waitForSelector('#signin.off', { timeout: 10000 });
  await sleep(800);
  await shot(page, 'web-02-overview.png');

  await page.click('#orchardAiToggle');
  await sleep(400);
  await shot(page, 'web-03-orchard-ai-open.png');
  await page.click('#orchardAiMin');
  await sleep(300);

  await page.click('#nav [data-p="map"]');
  await page.waitForSelector('#p-map.on');
  await sleep(1200);
  await shot(page, 'web-04-map.png');

  await page.focus('#q');
  await page.keyboard.type('B03-R04-T012', { delay: 20 });
  await page.keyboard.press('Enter');
  await page.waitForSelector('#p-map.tp', { timeout: 8000 });
  await sleep(600);
  await shot(page, 'web-05-map-tree-panel.png');

  const photoBtn = await page.$('#tPhoto');
  if (photoBtn) await photoBtn.click();
  await page.waitForSelector('#viewer.on', { timeout: 5000 }).catch(() => {});
  await sleep(400);
  await shot(page, 'web-06-tree-photo-viewer.png');
  await page.click('#vClose');

  await page.click('#nav [data-p="blocks"]');
  await page.waitForSelector('#p-blocks.on');
  await sleep(400);
  await shot(page, 'web-07-blocks.png');

  await page.click('#blockGrid [data-b]');
  await page.waitForSelector('#p-block.on');
  await sleep(500);
  await shot(page, 'web-08-block-detail.png');

  await page.click('#nav [data-p="scans"]');
  await page.waitForSelector('#p-scans.on');
  await sleep(400);
  await shot(page, 'web-09-scans.png');

  await page.click('#scanTbl [data-s="0"]');
  await sleep(600);
  await shot(page, 'web-10-scan-drawer.png');
  await page.click('#dX');

  await page.click('#nav [data-p="reports"]');
  await page.waitForSelector('#p-reports.on');
  await sleep(500);
  await shot(page, 'web-11-reports.png');

  await page.click('#meBtn');
  await page.waitForSelector('#p-settings.on');
  await sleep(400);
  await shot(page, 'web-12-settings.png');

  await page.close();
}

async function capturePhone(browser) {
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true });

  await page.goto(PHONE, { waitUntil: 'networkidle0', timeout: 60000 });
  await shot(page, 'phone-01-sign-in.png');

  await page.evaluate(() => {
    try {
      localStorage.setItem('trsee-tour', '1');
    } catch (_) {}
  });

  await page.click('#toOtp');
  await sleep(2800);
  await shot(page, 'phone-02-home.png');

  await page.click('nav.tabs [data-tab="map"]');
  await sleep(1200);
  await shot(page, 'phone-03-map.png');

  const mapCv = await page.$('#mapc');
  const box = await mapCv.boundingBox();
  if (box) {
    await page.mouse.click(box.x + box.width * 0.52, box.y + box.height * 0.48);
    await sleep(500);
    const again = await page.$('#treeSheet.on, .sheet.on');
    if (!again) await page.mouse.click(box.x + box.width * 0.48, box.y + box.height * 0.44);
  }
  await sleep(500);
  await shot(page, 'phone-04-tree-sheet.png');
  await page.keyboard.press('Escape');
  await sleep(200);
  let scrim = await page.$('#scrim.on');
  if (scrim) await scrim.click();
  await sleep(200);

  await page.click('nav.tabs [data-tab="scan"]');
  await page.waitForSelector('#v-scan.on #sStart', { timeout: 15000 });
  await sleep(400);
  await shot(page, 'phone-05-scan-ready.png');

  await page.click('#sStart');
  await sleep(900);
  await shot(page, 'phone-06-scan-running.png');

  await page.click('#sEnd');
  await sleep(600);
  await page.click('#eYes');
  await sleep(1200);
  await shot(page, 'phone-07-scan-complete.png');

  await page.close();
}

const browser = await puppeteer.launch({
  headless: true,
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage'],
});

try {
  await captureWeb(browser);
  await capturePhone(browser);
} finally {
  await browser.close();
}

console.log('Done. Images in', OUT);