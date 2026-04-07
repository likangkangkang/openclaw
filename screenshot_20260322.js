const puppeteer = require('puppeteer');

(async () => {
  const browser = await puppeteer.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--headless=new']
  });

  const shots = [
    { file: 'cover_20260322.html', out: '/tmp/serve/cover_20260322.jpg', w: 900, h: 500 },
    { file: 'content_20260322_1.html', out: '/tmp/serve/content_20260322_1.jpg', w: 900, h: 400 },
    { file: 'content_20260322_2.html', out: '/tmp/serve/content_20260322_2.jpg', w: 900, h: 400 },
  ];

  for (const s of shots) {
    const page = await browser.newPage();
    await page.setViewport({ width: s.w, height: s.h });
    await page.goto('http://localhost:18765/' + s.file, { waitUntil: 'networkidle0' });
    await page.screenshot({ path: s.out, type: 'jpeg', quality: 92 });
    await page.close();
    console.log('done:', s.out);
  }

  await browser.close();
})();
