const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const assert=require('node:assert/strict'),fs=require('node:fs');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true,args:['--autoplay-policy=user-gesture-required']});
 const c=await b.newContext({reducedMotion:'no-preference',viewport:{width:1440,height:1000}}),p=await c.newPage();
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 for(const route of ['','projects/magic-academy/','projects/shadow-factory/','projects/music/']){
  await p.goto('http://127.0.0.1:4174/'+route);await p.evaluate(()=>document.fonts.ready);
  assert.equal(await p.evaluate(()=>document.fonts.check('700 40px Inter')),true);
  for(const theme of ['light','dark']){
   if(await p.evaluate(()=>document.documentElement.dataset.theme)!==theme)await p.locator('[data-theme-toggle]').click();
   for(const width of [1440,390]){await p.setViewportSize({width,height:1000});assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));}
  }
  for(const reveal of await p.locator('[data-reveal]').all()){if(await reveal.isVisible()){await reveal.scrollIntoViewIfNeeded();await p.waitForFunction(el=>!el.classList.contains('reveal-pending'),await reveal.elementHandle());}}
 }
 const fresh=await b.newContext();const music=await fresh.newPage();await music.goto('http://127.0.0.1:4174/projects/music/');
 await music.waitForFunction(()=>document.querySelector('audio').src.startsWith('blob:'));await music.waitForTimeout(300);
 assert.equal(await music.locator('audio').evaluate(a=>a.paused),true);
 await music.locator('#play').click();await music.waitForFunction(()=>!document.querySelector('audio').paused);
 await music.waitForFunction(()=>document.querySelector('audio').ended,{},{timeout:10000});
 assert.equal(await music.locator('audio').evaluate(a=>a.paused&&!a.loop),true);
 await music.locator('#play').click();await music.waitForFunction(()=>!document.querySelector('audio').paused);
 await music.evaluate(()=>window.dispatchEvent(new PageTransitionEvent('pagehide')));
 assert.equal(await music.locator('audio').evaluate(a=>a.paused&&a.currentTime===0),true);
 const failure=await b.newContext();const missing=await failure.newPage();await missing.route('**/*.mp3',r=>r.fulfill({status:404,body:'missing'}));
 await missing.goto('http://127.0.0.1:4174/projects/music/');await missing.locator('#play').click();await missing.waitForFunction(()=>document.querySelector('#audio-status').textContent.includes('could not'));
 await missing.unroute('**/*.mp3');await missing.locator('#play').click();await missing.waitForFunction(()=>!document.querySelector('audio').paused);
 assert.deepEqual(errors,[]);
 fs.writeFileSync('tools/enhancement-results.json',JSON.stringify({normalMotionReveal:true,bothThemesAllPages:true,desktopAndMobile:true,fontLoaded:true,blockedAutoplayFallback:true,playsOnce:true,pagehideStopsAndResets:true,missingAudioErrorAndRetry:true,errors},null,2));
 await b.close();console.log('PASS: normal motion, both themes, autoplay fallback, one-shot playback, departure stop and audio recovery.');
})().catch(e=>{console.error(e);process.exit(1)});
