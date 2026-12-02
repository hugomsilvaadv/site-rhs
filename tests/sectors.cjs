// Content contract of the lower page: Sentinel, available now, and the PAM back-office, in development, in a
// fixed order, with nothing invented or out of scope.
const assert=require('node:assert/strict');const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
// Multi-account, device and IP detection may be announced since RHS-062. Since RHS-077 the page may also name Brazil,
// Pix, CPF and LGPD (the market, a link type, a search field and the data question); the rest stays out, and so do
// return on investment and any certification or guarantee.
const forbidden=/crypto|cripto|artificial intelligence|inteligencia artificial|intelig[eê]ncia artificial|machine learning|aprendizaje autom|aprendizado de m[aá]quina|\bAI\b|\bIA\b|certified|certificad|homologat|homologad|guaranteed|garantizad|garantid|\bPGS\b|real[- ]time|tiempo real|tempo real|\bROI\b|\bGLI\b|SOC.?2|ISO.?27001/i;
// The images the page may show: captures of the Sentinel import list (tools/capture/sentinel.config.mjs, never a
// registered placeholder) and the images derived from them (tools/capture/derived.json: smaller copies and crops).
const root=path.join(__dirname,'..');
const registry=JSON.parse(fs.readFileSync(path.join(root,'tools/capture/placeholders.json'),'utf8')).files;
const derived=JSON.parse(fs.readFileSync(path.join(root,'tools/capture/derived.json'),'utf8')).files;
const sentinel=[...fs.readFileSync(path.join(root,'tools/capture/sentinel.config.mjs'),'utf8').matchAll(/name: '([a-z0-9-]+)'/g)].map(m=>'/assets/product/'+m[1]+'.webp');
const isCapture=src=>{const file=path.join(root,src);return fs.existsSync(file)&&crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')!==registry[src.slice(1)];};
const known=src=>(sentinel.includes(src)&&isCapture(src))||Object.hasOwn(derived,src.slice(1));
const family=src=>src.replace(/-\d+\.webp$/,'.webp'); // a derived size → the capture or crop it belongs to
const available=name=>isCapture('/assets/product/'+name+'.webp')||Object.keys(derived).some(k=>family('/'+k)==='/assets/product/'+name+'.webp');
const dims=src=>Object.hasOwn(derived,src.slice(1))?[String(derived[src.slice(1)].width),String(derived[src.slice(1)].height)]:(src.endsWith('-mobile.webp')?['780','1688']:['3200','2000']);
const entries=srcset=>srcset.split(',').map(s=>s.trim().split(/\s+/)).map(([url,w])=>({url,w:parseInt(w,10)}));
const FIELDS={en:['Company:','Jurisdiction(s):','Approximate volume','Modules of interest'],es:['Empresa:','Jurisdicción(es):','Volumen aproximado','Módulos de interés'],pt:['Empresa:','Mercado(s) em que opera','Volume aproximado','Módulos de interesse']};
const BACKOFFICE={en:/in development and not yet available/,es:/en desarrollo y todavía no están disponibles/,pt:/em desenvolvimento e ainda não estão disponíveis/};
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});try{
// Every published language, from the page's own hreflang links.
const probe=await b.newPage();await probe.goto('http://127.0.0.1:8000/',{waitUntil:'domcontentloaded'});
const routes=await probe.locator('link[rel="alternate"][hreflang]:not([hreflang="x-default"])').evaluateAll(ls=>ls.map(l=>[l.hreflang.slice(0,2),new URL(l.href).pathname]));await probe.close();
for(const [lang,route] of routes){
const p=await b.newPage({viewport:{width:1440,height:1100}});await p.goto('http://127.0.0.1:8000'+route,{waitUntil:'networkidle'});
const where=`(${lang})`;
assert.deepEqual(await p.locator('[data-sector]').evaluateAll(els=>els.map(e=>e.dataset.sector)),['2','3','4','5','6','7','8','9','10','11','12'],'eleven ordered lower sectors '+where);
assert.deepEqual(await p.locator('.rhs-content > section').evaluateAll(els=>els.map(e=>e.id)),['problems','platform','connections','how','security','modules','back-office','pilot','company','faq','contact'],'section ids '+where);
// Availability: the Sentinel sections say available now; the back-office section says in development, once.
assert.deepEqual(await p.locator('.rhs-content > section[data-status]').evaluateAll(els=>els.map(e=>e.id+':'+e.dataset.status)),['problems:available','platform:available','connections:available','how:available','security:available','back-office:development'],'availability of each section '+where);
assert.equal(await p.locator('#platform .rhs-section-heading .rhs-status-available').count(),1,'Sentinel marked available now '+where);
assert.equal(await p.locator('#back-office .rhs-status-development').count(),1,'back-office marked in development '+where);
assert.match(await p.locator('#back-office .rhs-sector-copy').innerText(),BACKOFFICE[lang],'the back-office says it is not yet available '+where);
assert.equal(await p.locator('#back-office img, #back-office .rhs-frame, #back-office picture').count(),0,'no product image for the back-office in development '+where);
// Six back-office areas until the owner chooses screens or a roadmap block (phase 5 of RHS-077, pending).
assert.equal(await p.locator('#back-office .rhs-control-grid li').count(),6,'six back-office areas '+where);
// Problems we solve (RHS-077): four to six cases, each with a title, a sentence and the crop that shows it.
const cases=await p.locator('#problems .rhs-case').evaluateAll(els=>els.map(e=>({title:(e.querySelector('h3')?.textContent||'').trim(),text:(e.querySelector('p')?.textContent||'').trim()})));
assert.ok(cases.length>=4&&cases.length<=6,'four to six problems '+where);
for(const c of cases)assert.ok(c.title.length>8&&c.text.length>60,'a title and an explanation for each problem '+where);
// Tour: four Sentinel areas (Connections has its own section), two or three bullets and at least two screens each.
const tabs=p.locator('#platform [role="tab"]');assert.equal(await tabs.count(),4,'four Sentinel areas '+where);
const panels=await p.locator('#platform [role="tabpanel"]').evaluateAll(els=>els.map(e=>({id:e.id,hidden:e.hidden,bullets:e.querySelectorAll('.rhs-ticks li').length,screens:e.querySelectorAll('.rhs-screens li').length})));
assert.deepEqual(panels.map(x=>x.id),['tour-transactions','tour-alerts','tour-rules','tour-customers']);
assert.deepEqual(panels.map(x=>x.hidden),[false,true,true,true],'only the first area visible at load '+where);
for(const x of panels){assert.ok(x.bullets>=2&&x.bullets<=3,x.id+' bullets');assert.ok(x.screens>=2,x.id+' screens');}
// Connections: three points and the graph; the old #tour-connections links still land on it.
assert.equal(await p.locator('#connections .rhs-ticks li').count(),3,'three Connections points '+where);
assert.equal(await p.locator('#connections #tour-connections').count(),1,'#tour-connections still lands on Connections '+where);
// How it works, access and integration, modules, getting started: at most four cards a section.
assert.equal(await p.locator('#how .rhs-flow-step').count(),6,'six steps of a withdrawal '+where);
assert.equal(await p.locator('#how .rhs-flow-optional').count(),2,'two steps depend on the settings '+where);
assert.equal(await p.locator('#how .rhs-capabilities li').count(),4,'four review capabilities '+where);
assert.equal(await p.locator('#security .rhs-security-facts h3').count(),1,'the security and data handling block has its title '+where);
assert.equal(await p.locator('#security .rhs-security-list li').count(),7,'seven security facts the demo shows (RHS-079) '+where);assert.equal(await p.locator('#security .rhs-arch li').count(),3);
// The facts strip right under the hero: four facts, no client logos or images (RHS-079).
assert.equal(await p.locator('.rhs-content > .rhs-trust:first-child li').count(),4,'four facts in the strip under the hero '+where);
assert.equal(await p.locator('.rhs-trust img, .rhs-trust picture').count(),0,'no logos in the facts strip '+where);
// Footer contact row: e-mail, WhatsApp, LinkedIn and the location; legal name and CNPJ wait for the owner.
const footer=p.locator('footer .rhs-footer-contact');
assert.deepEqual(await footer.locator('a').evaluateAll(as=>as.map(a=>new URL(a.href).protocol==='mailto:'?a.href:new URL(a.href).origin+new URL(a.href).pathname)),['mailto:sales@rhs-labs.com','https://wa.me/5531995871227','https://www.linkedin.com/company/145373465'],'footer contact links '+where);
assert.ok(/Bra[sz]il/.test(await footer.textContent()),'footer location '+where);
assert.deepEqual(await p.locator('#modules .rhs-product').evaluateAll(els=>els.map(e=>e.dataset.status)),['available','development','development','development'],'Fraud available, the other modules in development '+where);
assert.deepEqual(await p.locator('#modules .rhs-product .rhs-card-link').evaluateAll(els=>els.map(e=>e.getAttribute('href'))),['#platform','#back-office','#back-office','#back-office']);
for(const text of await p.locator('#modules .rhs-product p').allTextContents())assert.ok(text.length<190,'module copy stays concise');
assert.equal(await p.locator('#pilot .rhs-step').count(),4,'four steps to get started '+where);
// FAQ (RHS-077): six to eight questions in an accordion closed on load; the FAQPage data repeats them word for word.
const faq=await p.evaluate(()=>{const items=[...document.querySelectorAll('#faq .rhs-faq-item')].map(it=>{const q=it.querySelector('button.rhs-faq-q'),a=document.getElementById(q.getAttribute('aria-controls'));return {q:q.textContent.trim(),a:a?a.textContent.trim():null,expanded:q.getAttribute('aria-expanded'),hidden:a?a.hidden:null,labelled:a?a.getAttribute('aria-labelledby')===q.id:false};});
 const ld=[...document.querySelectorAll('script[type="application/ld+json"]')].map(s=>JSON.parse(s.textContent)).filter(d=>d['@type']==='FAQPage');return {items,ld};});
assert.ok(faq.items.length>=6&&faq.items.length<=8,'six to eight questions '+where);
assert.ok(faq.items.every(i=>i.a&&i.expanded==='false'&&i.hidden===true&&i.labelled),'each question controls its answer, closed on load '+where);
assert.equal(faq.ld.length,1,'one FAQPage '+where);
assert.equal(faq.ld[0]['@context'],'https://schema.org');
assert.deepEqual(faq.ld[0].mainEntity.map(e=>[e['@type'],e.name,e.acceptedAnswer['@type'],e.acceptedAnswer.text]),faq.items.map(i=>['Question',i.q,'Answer',i.a]),'the FAQPage data matches the visible questions and answers '+where);
// The anchors of the published site keep a target.
for(const id of ['home','platform','modules','intelligence','payments','security','company','contact','how','use-cases','privacy','problems','connections','faq'])assert.equal(await p.locator('#'+id).count(),1,'anchor #'+id+' '+where);
// Nothing invented or out of scope in the lower page, the hero copy or the metadata.
const text=await p.evaluate(()=>document.querySelector('.rhs-content').innerText+' '+document.querySelector('#home').innerText+' '+document.title+' '+document.querySelector('meta[name="description"]').content);
assert.doesNotMatch(text,forbidden,'no invented or out-of-scope claims '+where);
// Product images (RHS-077): exactly where their capture or crop exists; every one with srcset and sizes drawn only
// from the import list and its derived images, width and height of the largest size; captures framed, crops in
// a callout. Below 768 px a phone capture or a phone crop takes the place of a desktop screen.
const slots=[['problems','callout-multi-account'],['problems','callout-pix-payer'],['problems','callout-coordination'],['problems','callout-withdrawal'],['problems','callout-alert-queue'],['tour-transactions','sentinel-transactions'],['tour-alerts','sentinel-alerts'],['tour-rules','sentinel-rules'],['tour-customers','sentinel-customer'],['connections','sentinel-connections'],['how','callout-risk-policy'],['security','callout-roles']];
const imgs=await p.locator('.rhs-content img').evaluateAll(els=>els.map(e=>({src:e.getAttribute('src'),srcset:e.getAttribute('srcset')||'',sizes:e.getAttribute('sizes')||'',frame:!!e.closest('.rhs-frame'),callout:!!e.closest('.rhs-callout'),alt:e.getAttribute('alt'),size:[e.getAttribute('width'),e.getAttribute('height')],area:e.closest('[role="tabpanel"],section')?.id})));
assert.deepEqual(imgs.map(i=>[i.area,family(i.src)]),slots.filter(([,name])=>available(name)).map(([area,name])=>[area,'/assets/product/'+name+'.webp']),'a product image exactly where its capture or crop exists '+where);
for(const img of imgs){
 assert.ok(img.srcset&&img.sizes,'srcset and sizes: '+img.src);
 const list=entries(img.srcset);
 assert.ok(list.every(e=>known(e.url)&&family(e.url)===family(img.src)),'every size belongs to the same capture or crop: '+img.src);
 assert.ok(list.some(e=>e.url===img.src),'the fallback src is one of its sizes: '+img.src);
 const largest=list.reduce((a,e)=>e.w>a.w?e:a);
 assert.deepEqual(img.size,dims(largest.url),'width and height of the largest size: '+img.src);
 assert.ok(img.alt&&img.alt.length>20,'described '+img.src);
 assert.ok(family(img.src).includes('/callout-')?img.callout:img.frame,(img.callout?'crop in a callout ':'capture framed ')+img.src);
}
for(const s of await p.locator('.rhs-content picture source').evaluateAll(els=>els.map(e=>({media:e.getAttribute('media'),srcset:e.getAttribute('srcset')}))))
 {assert.equal(s.media,'(max-width: 767px)','phone images take over below 768 px');for(const e of entries(s.srcset))assert.ok(known(e.url)&&(/-mobile(-\d+)?\.webp$/.test(e.url)||/\/callout-[a-z-]+-phone-\d+\.webp$/.test(e.url)),'a phone capture or a phone crop: '+e.url);}
assert.equal(await p.locator('.rhs-content .rhs-frame:not(:has(img)), .rhs-content .rhs-wide-shot:not(:has(img))').count(),0,'no empty frame where a capture is missing '+where);
assert.equal(await p.locator('.rhs-content .rhs-frame-phone:not(:has(source)), .rhs-content .rhs-frame:has(source):not(.rhs-frame-phone), .rhs-content .rhs-frame.rhs-no-phone:has(source)').count(),0,'phone frame exactly where a phone image is shown '+where);
assert.equal(await p.locator('#platform .rhs-tour-visual > .rhs-screens').count(),4,'every tour area keeps its list of screens '+where);
const hero=await p.locator('[data-hero-images]').getAttribute('data-hero-images');
// Concept art never carries the availability word: it is not the current product.
if(hero==='concept')assert.doesNotMatch(await p.locator('[data-hero-images]').innerText(),/AVAILABLE|DISPONIBLE/i,'the concept badge claims no availability '+where);
const notice=(await p.locator('.rhs-footer [data-notice]').getAttribute('data-notice')).split(' ');
assert.equal(notice.includes('product'),imgs.length>0||hero==='product','the footer speaks of product screens only when the page shows one '+where);
assert.equal(notice.includes('concept'),hero==='concept','the footer speaks of concept art only while the hero shows it '+where);
assert.equal(await p.locator('.rhs-footer [data-notice]').count(),1,'one footer notice');
// Conversion: "Request a demo" first (header, hero, contact), "Discuss a pilot" second (hero → #pilot, pilot, contact);
// every e-mail CTA is a pre-filled e-mail with a subject and the template fields, never a form. WhatsApp (RHS-076) is in
// the phone menu, the contact card and the floating button; tests/contact.cjs checks its number and greeting.
const all=await p.locator('a[data-cta]').evaluateAll(els=>els.map(a=>({kind:a.dataset.cta,href:a.getAttribute('href'),where:a.closest('header')?'header':a.closest('#home')?'hero':a.closest('footer')?'footer':a.closest('section')?.id||'page'})));
const ctas=all.filter(c=>!c.kind.startsWith('whatsapp'));
assert.deepEqual(ctas.map(c=>c.where+':'+c.kind),['header:demo','hero:demo','pilot:pilot','contact:demo','contact:pilot'],'CTA placement '+where);
assert.deepEqual(all.filter(c=>c.kind.startsWith('whatsapp')).map(c=>c.where+':'+c.kind),['header:whatsapp-menu','contact:whatsapp','footer:whatsapp-footer','page:whatsapp-float'],'WhatsApp placement '+where);
assert.equal(await p.locator('#home .hero-buttons a.alt').getAttribute('href'),'#pilot','secondary hero CTA explains how to start');
const fields=FIELDS[lang];
for(const c of ctas){const url=new URL(c.href);assert.equal(url.protocol+url.pathname,'mailto:sales@rhs-labs.com');
 const subject=url.searchParams.get('subject'),body=url.searchParams.get('body');assert.ok(subject&&subject.length>8,'subject '+c.kind);
 for(const f of fields)assert.ok(body.includes(f),c.kind+' template has '+f);assert.ok(body.includes('\r\n'),'CRLF line breaks');}
assert.notEqual(new URL(ctas[0].href).searchParams.get('subject'),new URL(ctas[2].href).searchParams.get('subject'),'demo and pilot e-mails differ');
assert.ok(await p.locator('a[href^="mailto:sales@rhs-labs.com"]').count());
assert.equal(await p.locator('link[rel="canonical"]').getAttribute('href'),'https://rhs-labs.com'+route);
assert.equal(await p.locator('a[href*="resources"],form,input').count(),0,'no form or lead collection');
await p.close();}
console.log(`PASS: eleven sectors in ${routes.length} languages, Sentinel available (problems we solve, four tour areas, Connections, how it works, access and integration), modules by availability, PAM back-office in development without images, getting started, FAQ with matching FAQPage data, product images with srcset and phone images, no invented or out-of-scope claims, canonical`);
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
