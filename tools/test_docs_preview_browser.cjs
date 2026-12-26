// Optional browser smoke: needs Playwright and a headless Chromium installation.
// Uses generated fixtures, loopback only, and blocks every external request.
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {spawn} = require('node:child_process');
const root = fs.mkdtempSync(path.join(os.tmpdir(),'docs-preview-browser-'));
const children = [];
const urls = {};
async function serve(mode) {
  const child=spawn(process.env.PYTHON || 'python3', [path.join(__dirname,'../skills/docs-preview/scripts/serve-preview.py'),'--local-only','--mode',mode,path.join(root,'a.md'),path.join(root,'b.md'),...(mode === 'versions' ? [path.join(root,'c.md')] : [path.join(root,'guide')])]);
  children.push(child);
  return new Promise((resolve,reject)=>{
    const deadline=setTimeout(()=>reject(new Error('Server startup deadline exceeded')),10000);
    let output='';
    child.on('error',reject);
    child.on('exit',code=>reject(new Error('Server exited: '+code)));
    child.stdout.on('data',chunk=>{output+=chunk;const match=output.match(/Local: (\S+)/);if(match){clearTimeout(deadline);urls[mode]=match[1];resolve();}});
  });
}
fs.writeFileSync(path.join(root,'a.md'), '# Hello World\n\n| A | B |\n|---|---|\n| one | two |\n\n- [x] Done\n- [ ] Next\n\n```python\nprint("hello")\n```\n\n[Other](b.md#second)\n\n![Local](local.svg)\n\n![Remote](https://example.invalid/no.png)\n<img src="https://example.invalid/raw.png" onerror="window.evil=1">\n<script>window.evil=2</script><map name="danger"><area href="https://example.invalid/map"></map>\n\n[Remote link](https://example.invalid/)\n\n'+'Paragraph\n\n'.repeat(100));
fs.writeFileSync(path.join(root,'b.md'), '# Second\n\nBack [home](a.md#hello-world)\n\n'+'Longer paragraph\n\n'.repeat(150));
fs.writeFileSync(path.join(root,'local.svg'), '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><rect width="100" height="100" fill="red"/></svg>');
fs.writeFileSync(path.join(root,'c.md'), '# Third\n\n'+'Third version paragraph\n\n'.repeat(60));
fs.mkdirSync(path.join(root,'guide','deep'), {recursive:true});
fs.writeFileSync(path.join(root,'guide','deep','README.md'), '# Nested');
fs.appendFileSync(path.join(root,'a.md'), '\n[Guide](guide/deep/README.md)\n');
let browser;

(async()=>{
 await serve('files'); await serve('versions');
 browser=await chromium.launch({executablePath:process.env.CHROME_BIN || undefined,headless:true,args:['--disable-gpu']});
 const page=await browser.newPage({viewport:{width:1440,height:1000}});
 const errors=[], external=[];page.on('pageerror',e=>errors.push(e.message));
 await page.route('**/*',route=>{if(!route.request().url().startsWith('http://127.0.0.1:')){external.push(route.request().url());return route.abort();}return route.continue();});
 const url=mode=>urls[mode];
 await page.goto(url('files'));
 await page.locator('.markdown-body h1').waitFor();
 assert.equal(await page.locator('table tbody tr').count(),1);
 assert.equal(await page.locator('.markdown-body input[type=checkbox]:checked').count(),1);
 assert.ok(await page.locator('.hljs-built_in').count()>0);
 assert.ok(await page.locator('.markdown-body img').evaluate(img=>img.complete&&img.naturalWidth>0));
 assert.equal(await page.evaluate(()=>window.evil),undefined);
 assert.equal(await page.locator('.markdown-body area,.markdown-body map').count(),0);
 const guide = page.locator('nav summary').filter({hasText:'guide'});
 const nested = page.locator('nav button').filter({hasText:'README.md'});
 assert.equal(await nested.isVisible(),false);
 await page.locator('.markdown-body a').filter({hasText:'Other'}).click();
 await page.waitForFunction(()=>document.querySelector('.markdown-body h1')?.textContent==='Second');
 assert.equal(await page.locator('nav button[aria-current=true]').innerText(),'b.md');
 await page.locator('.markdown-body a').filter({hasText:'home'}).click();
 await page.waitForFunction(()=>document.querySelector('.markdown-body h1')?.textContent==='Hello World');
 await page.getByRole('button',{name:'Dark mode',exact:true}).click();
 assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');

 await page.setViewportSize({width:390,height:844});
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 assert.equal(await page.evaluate(()=>document.body.scrollHeight<=innerHeight),true);
 await page.getByRole('link',{name:'Guide',exact:true}).click();
 await page.locator('nav button[aria-current=true]').filter({hasText:'README.md'}).waitFor();
 await guide.click();
 assert.equal(await nested.isVisible(),false);
 await guide.click();
 await nested.click();
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await page.locator('nav button').filter({hasText:'a.md'}).click();
 await page.locator('[data-anchor=hello-world]').waitFor();
 fs.appendFileSync(path.join(root,'a.md'),'\n## Reloaded\n');
 await page.reload(); await page.locator('[data-anchor=reloaded]').waitFor();
 await page.setViewportSize({width:1440,height:1000});
 await page.goto(url('versions'));
 await page.waitForFunction(()=>document.querySelectorAll('.markdown-body h1').length===3);
 assert.equal(await page.locator('.panel').count(),3);
 assert.deepEqual(await page.locator('.version-label').allTextContents(),['a.md','b.md','c.md']);
 assert.equal(await page.locator('.scroll').count(),0);
 const desktop = await page.locator('.panel').evaluateAll(els=>els.map(el=>({x:el.getBoundingClientRect().x,y:el.getBoundingClientRect().y,overflow:getComputedStyle(el).overflowY})));
 assert.ok(desktop[0].x < desktop[1].x && desktop[1].x < desktop[2].x);
 assert.ok(desktop.every(item=>item.y===desktop[0].y && item.overflow==='visible'));
 await page.mouse.move(200,600); await page.mouse.wheel(0,600);
 await page.waitForFunction(()=>window.scrollY>100);
 const tops=await page.locator('.panel').evaluateAll(els=>els.map(el=>el.getBoundingClientRect().top));
 assert.ok(tops.every(top=>top===tops[0] && top<0));
 await page.evaluate(()=>window.scrollTo(0,0));
 await page.locator('.panel').first().getByText('Other',{exact:true}).click();
 assert.deepEqual(await page.locator('.markdown-body h1').allTextContents(),['Hello World','Second','Third']);
 await page.setViewportSize({width:390,height:844});
 await page.evaluate(()=>window.scrollTo(0,0));
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 const mobile=await page.locator('.panel').evaluateAll(els=>els.map(el=>({top:el.getBoundingClientRect().top,bottom:el.getBoundingClientRect().bottom,width:el.getBoundingClientRect().width})));
 assert.ok(mobile[1].top>=mobile[0].bottom && mobile[2].top>=mobile[1].bottom);
 assert.ok(mobile.every(item=>item.width===390));
 await page.locator('.version-label').nth(2).scrollIntoViewIfNeeded();
 assert.ok(await page.evaluate(()=>window.scrollY>1000));
 assert.equal(await page.locator('.version-label').nth(2).isVisible(),true);

 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS: GFM, highlighting, local images, sanitized HTML, internal navigation, light/dark, 390px, refresh, all-version columns, whole-page scrolling, labeled mobile stacking, zero external requests');
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(async()=>{
 if(browser) await browser.close();
 for(const child of children) child.kill();
 fs.rmSync(root,{recursive:true,force:true});
});
