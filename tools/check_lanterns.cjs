const {chromium}=require('playwright'), assert=require('node:assert/strict');
const base=process.argv[2] || 'http://127.0.0.1:4173/', route=base+'projects/qinhuai-lanterns/';
(async()=>{
 const browser=await chromium.launch({channel:'msedge'});
 try {
 const errors=[];
 for (const width of [1440,1024,390]){
 const page=await browser.newPage({viewport:{width,height:width===390?844:960}, reducedMotion:'reduce', isMobile:width===390,hasTouch:width===390});
 page.setDefaultTimeout(30000);
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('response',r=>{if(r.status()>=400) errors.push(r.url())});
 const requests=[];
 page.on('request',r=>{if(r.url().startsWith(route)) requests.push(r.url())});
 const out=base.startsWith('https:')?'tools/qinhuai-qa/live':'tools/qinhuai-qa';
 const shot=async name=>{await page.waitForTimeout(950);await page.screenshot({path:out+'/'+width+'-'+name+'.jpg',quality:91});};
 const fit=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.goto(base);
 assert.equal(await page.locator('.work').count(),6);
 assert.equal(await page.locator('.work-heading .mono').innerText(),'01–06');
 await page.locator('.lantern-card').scrollIntoViewIfNeeded();
 await page.locator('.lantern-card img').evaluate(i=>i.decode());
 await fit(); await shot('home'); assert.equal(await page.locator('.lantern-card img').evaluate(i=>getComputedStyle(i).objectFit),'cover');
 assert.deepEqual(requests,[route+'cover.webp']);
 await page.click('.lantern-card');
 await page.waitForURL(route);
 await page.evaluate(()=>document.fonts.ready);
 await page.waitForTimeout(2400); await shot('en');
 assert(!requests.includes(route+'film.mp4'));
 for(let i=0;i<4;i++){
 await fit();
 await page.click(i%2?'[data-theme-toggle]':'[data-language-toggle]');
 assert.equal(await page.locator('.lanterns h1 span').first().textContent(),i<2?'秦淮灯彩':'QINHUAI LANTERNS');
 assert.equal(await page.locator('html').getAttribute('data-theme'),[0,3].includes(i)?'light':'dark');
 if(i===1) await shot('zh');
 }
 const loaded=await page.evaluate(async()=>{
   const imgs=[...document.querySelectorAll('.lanterns img')];
   const poster=new Image();poster.src=document.querySelector('video').poster;
   for(const img of [...imgs,poster]) {img.loading='eager'; await img.decode()}
   return imgs.length+1;
 });
 assert.equal(loaded,10);
 for(const t of [23,32,102]){
 await page.reload();
 await page.click('[data-time="'+t+'"]');
 await page.waitForFunction(t=>!film.paused&&film.currentTime>t+0.2&&film.currentTime<t+2&&film.readyState>=2,t);
 console.log(width,await page.evaluate(()=>[film.currentTime,film.duration,film.videoWidth]));
 await page.evaluate(()=>film.pause());
 }
 await page.locator('video').evaluate(v=>v.requestFullscreen());
 await page.waitForFunction(()=>document.fullscreenElement===film);
 await page.evaluate(()=>document.exitFullscreen());
 for(let i=0;i<6;i++){
 const a=page.locator('figure a').nth(i);
 await a.focus();await page.keyboard.press('Enter');
 await page.waitForSelector('dialog[open]');
 await page.locator('dialog img').evaluate(i=>i.decode());
 await page.keyboard.press('ArrowRight');
 assert.equal(await page.locator('dialog img').getAttribute('src'),await page.locator('figure a').nth((i+1)%6).evaluate(a=>a.href));
 await page.keyboard.press('ArrowLeft');
 await page.click('.zoom');await page.keyboard.press('Escape');
 await page.waitForFunction(()=>document.activeElement.matches('figure a'));
 assert(await a.evaluate(a=>a===document.activeElement));
 }
 await page.click('[data-language-toggle]');await page.click('[data-theme-toggle]');
 await page.click('.lanterns nav a[href="#concept"]');await page.waitForTimeout(550);await shot('concept');
 await page.click('.lanterns nav a[href="#audio"]');await page.waitForTimeout(550);await shot('audio');
 await page.locator('#edit').scrollIntoViewIfNeeded(); await shot('edit'); await page.click('.lanterns > a');
 await page.waitForURL(url=>url.hash==='#work' && ['/','/index.html'].includes(url.pathname));
 assert.equal(await page.locator('html').getAttribute('lang'),'zh-CN');
 assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');
 await page.click('.echo-room-card');await page.click('a[href="../qinhuai-lanterns/"]');await page.waitForURL(route);
 await page.close();
 }
 assert.deepEqual(errors,[]);console.log('PASS');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
