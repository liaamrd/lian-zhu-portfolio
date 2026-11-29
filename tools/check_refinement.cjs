const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const assert=require('node:assert/strict'),fs=require('node:fs');
const base='http://127.0.0.1:4175/';
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const page=await browser.newPage({viewport:{width:1440,height:1000},reducedMotion:'no-preference'});
 const errors=[],failures=[],layouts=[];page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.url().startsWith(base)&&r.status()>=400)failures.push(r.url());});
 fs.mkdirSync('tools/refinement-qa',{recursive:true});
 await page.setViewportSize({width:1440,height:2200});
 await page.goto(require('node:url').pathToFileURL(require('node:path').resolve('Shadow_Factory_Portfolio_Preview.html')).href);
 await page.evaluate(async()=>{for(const i of document.images)i.loading='eager';await Promise.all([...document.images].filter(i=>i.hasAttribute('src')).map(i=>i.decode().catch(()=>{})));});
 for(const id of ['asset','process','lighting']){await page.locator('#'+id).scrollIntoViewIfNeeded();await page.waitForTimeout(700);await page.locator('#'+id).screenshot({path:`tools/refinement-qa/prototype-${id}-1440.png`});}
 if(process.argv.includes('--references-only')){await browser.close();return;}
 await page.setViewportSize({width:1440,height:1000});
 await page.goto(base+'site/projects/shadow-factory/');await page.evaluate(()=>document.fonts.ready);
 for(const width of [1440,1920,768,390]){
  await page.setViewportSize({width,height:1000});
  for(const id of ['asset','process','lighting']){
   const section=page.locator('#'+id);
   for(const item of await section.locator('[data-reveal]').all())if(await item.isVisible()){
    await item.scrollIntoViewIfNeeded();await page.waitForFunction(el=>!el.classList.contains('reveal-pending'),await item.elementHandle());
   }
   await page.waitForTimeout(850);
   await section.screenshot({style:'.skip:not(:focus){visibility:hidden}',path:`tools/refinement-qa/after-${id}-${width}.png`});
   const heading=await section.locator('h2').boundingBox(),header=await section.locator('header').boundingBox();
   assert.ok(heading.y>=header.y-1&&heading.y+heading.height<=header.y+header.height+1);
  }
  const metrics=await page.evaluate(()=>{
   const widths=s=>[...document.querySelector(s).children].map(e=>e.getBoundingClientRect().width);
   return {overflow:document.documentElement.scrollWidth>innerWidth,hoist:widths('.shadow-hoist-grid'),stages:getComputedStyle(document.querySelector('.shadow-stage-grid')).gridTemplateColumns.split(' ').length,lights:getComputedStyle(document.querySelector('.shadow-lighting-grid')).gridTemplateColumns.split(' ').length,clay:document.querySelector('.shadow-clay-summary').getBoundingClientRect().width,section:document.querySelector('#process').getBoundingClientRect().width,lightHeights:[...document.querySelectorAll('.shadow-lighting-grid .figure-link')].map(e=>e.getBoundingClientRect().height)};
  });
  assert.equal(metrics.overflow,false);assert.equal(metrics.stages,width>=1101?3:width>=768?2:1);assert.equal(metrics.lights,metrics.stages);assert.equal(metrics.clay,metrics.section);
  if(width>=1101)assert.ok(Math.abs(metrics.hoist[0]/metrics.hoist[1]-5/7)<.005);
  assert.ok(Math.max(...metrics.lightHeights)-Math.min(...metrics.lightHeights)<1);
  for(const button of ['[data-language-toggle]','[data-theme-toggle]']){
   await page.locator(button).click();assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await page.locator(button).click();
  }
  layouts.push({width,...metrics});
 }
 assert.deepEqual(await page.locator('.shadow-stage-grid img').evaluateAll(imgs=>imgs.map(i=>i.getAttribute('src').split('/').pop())),['shadow-embedded-step0.webp','shadow-embedded-step1.webp','shadow-embedded-step2.webp']);
 await page.locator('.shadow-research summary').click();assert.equal(await page.locator('.shadow-research').evaluate(d=>d.open),true);
 await page.locator('.shadow-research figure').scrollIntoViewIfNeeded();await page.waitForFunction(()=>!document.querySelector('.shadow-research figure').classList.contains('reveal-pending'));
 await page.waitForTimeout(850);await page.locator('.shadow-research').screenshot({style:'.skip:not(:focus){visibility:hidden}',path:'tools/refinement-qa/reference-board-mobile.png'});
 for(const a of await page.locator('#asset [data-lightbox],#process [data-lightbox],#lighting [data-lightbox]').all()){
  await a.click();assert.equal(await page.locator('dialog').evaluate(d=>d.open),true);await page.locator('dialog img').evaluate(i=>i.decode());await page.keyboard.press('Escape');assert.equal(await a.evaluate(el=>el===document.activeElement),true);
 }
 assert.deepEqual(await page.locator('img[src]').evaluateAll(imgs=>imgs.filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)),[]);
 // The independent render-pass switcher remains intact.
 await page.locator('#render [data-select="2"]').click();assert.equal(await page.locator('#render [data-panel]:visible').count(),1);
 await page.goto(base+'site/projects/music/');
 const official=page.locator('a[href="https://futurisingmusic.com/"]');assert.equal(await official.count(),3);
 for(const a of await official.all()){assert.equal(await a.getAttribute('target'),'_blank');assert.equal(await a.getAttribute('rel'),'noopener noreferrer');}
 assert.equal(await page.locator('a[href="https://www.beatport.com/artist/liam-red/1323080"]').count(),2);
 const partner=page.locator('.partners article').filter({hasText:'Futurising Music'});
 assert.deepEqual(await partner.locator('a').evaluateAll(as=>as.map(a=>a.href)),['https://futurisingmusic.com/','https://futurisingmusic.com/']);
 await page.locator('[data-filter="Futurising Music"]').click();assert.equal(await page.locator('.release:visible').count(),1);
 assert.equal(await page.locator('.release:visible>a').first().getAttribute('href'),'https://music.apple.com/us/album/solar-system-single/6780568031');
 const popupPromise=page.waitForEvent('popup');await partner.locator('h3 a').click();const popup=await popupPromise;
 let externalStatus;try{await popup.waitForLoadState('domcontentloaded',{timeout:30000});externalStatus={url:popup.url(),title:await popup.title()};}catch(e){externalStatus={url:popup.url(),loadError:e.message.split('\n')[0]};}
 await popup.close();assert.deepEqual(errors,[]);assert.deepEqual(failures,[]);
 fs.writeFileSync('tools/refinement-qa/results.json',JSON.stringify({layouts,errors,failures,officialLinkCount:3,personalBeatportLinks:2,externalStatus,prototypeCompared:true,lightboxAndReveal:true},null,2));
 await browser.close();console.log(JSON.stringify({result:'PASS',layouts:layouts.length,externalStatus}));
})().catch(e=>{console.error(e);process.exit(1)});
