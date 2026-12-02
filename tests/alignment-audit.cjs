const{chromium}=require('playwright');const fs=require('node:fs');const assert=require('node:assert/strict');
const out=__dirname+'/../docs/web-studio/alignment-evidence/';
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});const results=[];
try{for(const width of [320,375,390,430,768,1024,1280,1440,1920])for(const lang of ['en','es','pt']){
 const p=await b.newPage({viewport:{width,height:1100},reducedMotion:'reduce'});const errors=[],failed=[],http=[];p.on('pageerror',e=>errors.push(e.message));p.on('requestfailed',r=>failed.push(r.url()));p.on('response',r=>{if(r.status()>=400)http.push({url:r.url(),status:r.status()})});
 await p.goto('http://127.0.0.1:8000/'+(lang==='en'?'':lang+'/'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
 // Lazy images load as they near the viewport: scroll through the page so every image is checked.
 await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=innerHeight/2){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}scrollTo(0,0)});
 // Tour images load when their area opens: open each area, as a visitor would, so every image is checked.
 await p.evaluate(async()=>{for(const tab of document.querySelectorAll('#platform [role="tab"]')){tab.click();const img=document.getElementById(tab.getAttribute('aria-controls')).querySelector('img');if(img){img.scrollIntoView({block:'center'});await img.decode().catch(()=>{});}}document.querySelector('#platform [role="tab"]').click();scrollTo(0,0);});await p.waitForLoadState('networkidle');
 const info=await p.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,lang:document.documentElement.lang,images:[...document.images].filter(i=>i.checkVisibility()).every(i=>i.complete&&i.naturalWidth>0),hiddenShown:[...document.querySelectorAll('.rhs-no-phone')].filter(e=>innerWidth<768&&e.checkVisibility()).length,anchors:[...document.querySelectorAll('a[href^="#"]')].map(a=>a.hash).filter(h=>!document.getElementById(h.slice(1))),canonical:document.querySelector('link[rel="canonical"]').href,excluded:/SOC.?2|ISO.?27001|guaranteed|garantizad|garantid|certified|certificad|homologat|homologad|crypto|cripto|\bPGS\b|\bGLI\b|\bROI\b/i.test(document.querySelector('.rhs-content').innerText),outside:[...document.querySelectorAll('.rhs-content h2,.rhs-content p,.rhs-content .btn,.rhs-content article,.rhs-content svg')].filter(el=>{const r=el.getBoundingClientRect();return r.width>0&&(r.left<-.5||r.right>innerWidth+.5)}).map(el=>el.className.baseVal||el.className)}));
 assert.equal(info.scroll,info.width,`overflow ${width}/${lang}`);assert.equal(info.lang,{pt:'pt-BR'}[lang]||lang);assert.ok(info.images,`every visible image loads ${width}/${lang}`);assert.equal(info.hiddenShown,0,`no desktop-only image shown on phones ${width}/${lang}`);assert.deepEqual(info.anchors,[]);assert.deepEqual(info.outside,[]);assert.equal(info.excluded,false);assert.equal(info.canonical,'https://rhs-labs.com/'+(lang==='en'?'':lang+'/'));assert.deepEqual(errors,[]);assert.deepEqual(failed,[]);assert.deepEqual(http,[]);
 if([390,1440].includes(width)){
  await p.screenshot({path:out+`${lang}-full-${width}.png`,fullPage:true});
  for(const id of ['platform','how','security','modules','back-office','pilot','company','contact'])await p.locator('#'+id).screenshot({path:out+`${lang}-${id}-${width}.png`});
 }
 results.push({...info,errors,failed,http});await p.close();
}fs.writeFileSync(out+'responsive.json',JSON.stringify(results,null,2));console.log('PASS: 27 EN/ES/PT × width combinations, resources (lazy images included), console, anchors, bounds, excluded claims and canonical');
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
