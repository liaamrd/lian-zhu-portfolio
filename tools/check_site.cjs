/* Browser QA uses the host's bundled Playwright; it is not a website dependency. */
const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const context=await browser.newContext({reducedMotion:'reduce'});
 const page=await context.newPage(); const errors=[],failed=[],results=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('response',r=>{if(r.status()>=400)failed.push(r.url()+' '+r.status());});
 const routes=['','projects/shadow-factory/','projects/magic-academy/','projects/music/'];
 for(const route of routes){
  await page.goto('http://127.0.0.1:4174/'+route);await page.evaluate(()=>document.fonts.ready);
  assert.equal(await page.evaluate(()=>document.documentElement.dataset.theme),route.includes('shadow')?'dark':'light');
  for(const width of [1920,1440,1280,768,390]){
   await page.setViewportSize({width,height:960});
   for(const language of ['en','zh']){
    const current=await page.evaluate(()=>document.documentElement.lang);
    if((language==='zh')!==current.startsWith('zh'))await page.locator('[data-language-toggle]').click();
    const overflow=await page.evaluate(()=>({scroll:document.documentElement.scrollWidth,inner:innerWidth,els:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1&&getComputedStyle(e).display!=='none').slice(0,8).map(e=>e.tagName+'.'+e.className)}));
    assert.ok(overflow.scroll<=width+1,JSON.stringify({route,width,language,overflow}));
    results.push({route:route||'home',width,language,overflow:false});
   }
  }
  await page.locator('[data-language-toggle]').click();
  await page.setViewportSize({width:1440,height:1000});
  await page.evaluate(async()=>{for(const im of document.querySelectorAll('img[src]')){im.loading='eager';}await Promise.all([...document.images].filter(i=>i.hasAttribute('src')).map(i=>i.decode().catch(()=>{})));});
  assert.deepEqual(await page.locator('img[src]').evaluateAll(ims=>ims.filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src)),[]);
  assert.deepEqual(await page.evaluate(()=>{let seen=new Set;return [...document.querySelectorAll('[id]')].filter(e=>{let duplicate=seen.has(e.id);seen.add(e.id);return duplicate}).map(e=>e.id)}),[]);
  await page.screenshot({path:'tools/qa-'+(route.split('/')[1]||'home')+'-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});await page.screenshot({path:'tools/qa-'+(route.split('/')[1]||'home')+'-mobile.png',fullPage:true});
  if(route){
   const first=page.locator('[data-lightbox]').first();await first.click();assert.equal(await page.locator('dialog').evaluate(d=>d.open),true);
   await page.keyboard.press('Tab');assert.equal(await page.evaluate(()=>!!document.activeElement.closest('dialog')),true);
   await page.keyboard.press('Escape');assert.equal(await page.locator('dialog').evaluate(d=>d.open),false);assert.equal(await first.evaluate(el=>el===document.activeElement),true);
  }
  for(const switcher of await page.locator('[data-switcher]').all()){
   const buttons=switcher.locator('[data-select]');for(let i=0;i<await buttons.count();i++){await buttons.nth(i).click();assert.equal(await switcher.locator('[data-panel]:visible').count(),1);assert.equal(await buttons.nth(i).getAttribute('aria-pressed'),'true');}
  }
 }
 await page.locator('[data-filter="DRAGON X"]').click();assert.equal(await page.locator('.release:visible').count(),2);
 await page.locator('[data-filter="Futurising Music"]').click();assert.equal(await page.locator('.release:visible').count(),1);
 await page.locator('[data-filter="all"]').click();assert.equal(await page.locator('.release:visible').count(),6);
 assert.equal(await page.locator('audio').evaluate(a=>a.volume),.18);assert.equal(await page.locator('audio').evaluate(a=>a.loop),false);
 await page.locator('audio').evaluate(a=>a.pause());await page.locator('#play').click();await page.waitForFunction(()=>!document.querySelector('audio').paused);
 await page.locator('#play').click();assert.equal(await page.locator('audio').evaluate(a=>a.paused),true);
 await page.locator('#volume').fill('43');assert.equal(await page.locator('audio').evaluate(a=>a.volume),.43);
 await page.locator('#waveform').focus();await page.keyboard.press('End');assert.ok(await page.locator('audio').evaluate(a=>Math.abs(a.currentTime-a.duration)<.1));
 await page.keyboard.press('Home');assert.equal(await page.locator('audio').evaluate(a=>a.currentTime),0);
 await page.locator('#waveform').click({position:{x:90,y:40}});assert.ok(await page.locator('audio').evaluate(a=>a.currentTime>0));
 await page.locator('[data-language-toggle]').click();await page.locator('[data-theme-toggle]').click();
 await page.goto('http://127.0.0.1:4174/projects/magic-academy/');assert.equal(await page.evaluate(()=>document.documentElement.lang),'zh-CN');assert.equal(await page.evaluate(()=>document.documentElement.dataset.theme),'dark');
 await page.locator('[data-menu]').click();assert.equal(await page.locator('#navigation').isVisible(),true);await page.keyboard.press('Escape');assert.equal(await page.locator('#navigation').isVisible(),false);
 await page.setViewportSize({width:1440,height:1000});await page.screenshot({path:'tools/qa-magic-dark-zh.png',fullPage:true});
 const noJS=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});const plain=await noJS.newPage();
 for(const route of routes){await plain.goto('http://127.0.0.1:4174/'+route);assert.ok(await plain.locator('h1').isVisible());assert.ok(await plain.locator('#navigation').isVisible());assert.ok(await plain.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));}
 assert.ok(await plain.locator('audio[controls]').isVisible());
 const stored=await context.storageState();
 fs.writeFileSync('tools/qa-results.json',JSON.stringify({layouts:results,errors,failed,functional:'gallery, focus, escape, render and lighting switches, filters, playback, volume, seek, defaults, cross-page preferences, mobile navigation, no-JS content passed'},null,2));
 await browser.close();assert.deepEqual(errors,[]);assert.deepEqual(failed,[]);console.log('PASS: 40 bilingual viewport combinations; all functional checks; zero browser errors / failed resources.');
})().catch(e=>{console.error(e);process.exit(1)});

