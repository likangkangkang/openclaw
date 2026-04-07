// test-puppeteer.js
const puppeteer = require('puppeteer');

(async () => {
  console.log('🚀 启动浏览器...');
  const browser = await puppeteer.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: false // 设置为 false 可以看到浏览器窗口
  });
  
  const page = await browser.newPage();
  console.log('📄 访问 example.com...');
  await page.goto('https://example.com');
  
  const title = await page.title();
  console.log('✅ 页面标题:', title);
  
  await browser.close();
  console.log('🎉 Puppeteer 工作正常！');
})();