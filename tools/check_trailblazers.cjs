const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs=require('node:fs'),assert=require('node:assert/strict'),{spawn}=require('node:child_process');
const strip=s=>s.replace(/<section class="section" id="trailblazers">[\s\S]*?(?=<section class="section" id="experience">)/,'').replace('<link rel="stylesheet" href="../../css/trailblazers.css">','');
assert.equal(strip(fs.readFileSync('tools/trailblazers-before.html','utf8')),strip(fs.readFileSync('site/projects/music/index.html','utf8')),'Other sections must be unchanged');
(async()=>{
 const server=spawn('C:/Python314/python.exe',['-m','http.server','4180','--bind','127.0.0.1'],{windowsHide:true,stdio:'ignore'});
 let browser;
 try {
  for(let i=0;i<30;i++){try{await new Promise((resolve,reject)=>require('node:http').get('http://127.0.0.1:4180/site/projects/music/',res=>{res.resume();res.on('end',resolve);}).on('error',reject));break;}catch{await new Promise(r=>setTimeout(r,100));}}
  browser=await chromium.launch({channel:'msedge',headless:true});
  const page=await browser.newPage(),errors=[],results=[];
  page.on('pageerror',e=>errors.push(e.message));
  fs.mkdirSync('tools/trailblazers-qa',{recursive:true});
  await page.goto('http://127.0.0.1:4180/site/projects/music/',{waitUntil:'domcontentloaded'});
  await page.evaluate(async()=>{await document.fonts.ready;const imgs=[...document.querySelectorAll('#trailblazers img')];imgs.forEach(i=>i.loading='eager');await Promise.all(imgs.map(i=>i.decode()));});
  for(const width of [1440,1920,900,768,390]){
   await page.setViewportSize({width,height:1000});
   for(const el of await page.locator('#trailblazers [data-reveal]').all()) {await el.scrollIntoViewIfNeeded();await page.waitForFunction(e=>!e.classList.contains('reveal-pending'),await el.elementHandle());}
   await page.waitForTimeout(1100);
   const r=await page.locator('#trailblazers').evaluate(s=>{
    const box=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height};};
    return {section:box(s),title:box(s.querySelector('h2')),overflow:document.documentElement.scrollWidth>innerWidth,rows:[...s.querySelectorAll('.label-editorial-row')].map(row=>({columns:getComputedStyle(row).gridTemplateColumns.split(' ').length,children:[...row.children].map(box)})),images:[...s.querySelectorAll('img')].map(i=>({box:box(i),w:i.naturalWidth,h:i.naturalHeight})),divider:getComputedStyle(s.querySelector('.label-editorial-catalogue')).borderTopWidth,background:getComputedStyle(s.querySelector('.label-editorial-artwork .figure-link')).backgroundColor};
   });
   assert.equal(r.overflow,false);assert.ok(Math.abs(r.title.x+r.title.w/2-r.section.x-r.section.w/2)<1);
   assert.equal(r.divider,'1px');assert.equal(r.background,'rgba(0, 0, 0, 0)');
   for(const row of r.rows)assert.equal(row.columns,width>767?2:1);
   for(const img of r.images)assert.ok(Math.abs(img.box.w/img.box.h-img.w/img.h)<.01);
   if(width>=1440){assert.ok(Math.abs(r.rows[0].children[0].w/r.rows[0].children[1].w-2/3)<.01);assert.ok(r.rows[1].children[1].w/r.section.w>.35&&r.rows[1].children[1].w/r.section.w<=.4);}
   await page.locator('#trailblazers').screenshot({path:`tools/trailblazers-qa/${width}.png`,style:'.skip:not(:focus){visibility:hidden}'});
   results.push({width,...r});
  }
  for(const a of await page.locator('#trailblazers [data-lightbox]').all()){await a.click();assert.equal(await page.locator('dialog').evaluate(d=>d.open),true);await page.keyboard.press('Escape');}
  await page.setViewportSize({width:1440,height:1000});
  await page.locator('[data-theme-toggle]').click();
  await page.locator('[data-language-toggle]').click();
  await page.locator('#trailblazers').screenshot({path:'tools/trailblazers-qa/dark-zh.png'});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  assert.deepEqual(errors,[]);
  fs.writeFileSync('tools/trailblazers-qa/results.json',JSON.stringify({results,errors,otherSectionsUnchanged:true,lightboxesPassed:true},null,2));
  console.log('PASS: desktop/tablet/mobile layout, proportions, reveal, lightboxes, dark/Chinese overflow, other sections unchanged');
 }finally{if(browser)await browser.close();server.kill();}
})().catch(e=>{console.error(e);process.exitCode=1});
