const puppeteer = require('puppeteer');

(async () => {
  console.log('🚀 启动浏览器...');
  const browser = await puppeteer.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: false
  });
  
  const page = await browser.newPage();
  console.log('📄 访问百度...');
  await page.goto('https://www.baidu.com');
  
  const title = await page.title();
  console.log('✅ 页面标题:', title);
  
  // 停留 10 秒让你看清楚
  await new Promise(resolve => setTimeout(resolve, 10000));
  
  await browser.close();
  console.log('🎉 完成！');
})();
